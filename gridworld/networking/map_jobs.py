# Queue map checks so client handlers do not need to wait for them

import argparse
from pathlib import Path
import queue
import threading

from gridworld.world import World
from gridworld.maze import generate_maze


PROJECT_FOLDER = Path(__file__).resolve().parent.parent.parent
MAPS_FOLDER = PROJECT_FOLDER / "data" / "maps"


class MapJobWorker:
    # One worker takes jobs from a queue and puts completed results in another

    def __init__(self, maps_folder=MAPS_FOLDER, max_pending_jobs=20):
        if type(max_pending_jobs) is not int:
            raise ValueError("The queue size must be an integer.")

        if max_pending_jobs < 1:
            raise ValueError("The queue size must be positive.")

        self.maps_folder = Path(maps_folder).resolve()
        self.jobs = queue.Queue(maxsize=max_pending_jobs)
        self.results = queue.Queue()
        self.next_job_id = 1
        self.lock = threading.Lock()
        self.thread = None
        self.stopping = False

    def start(self):
        # Start this worker once before submitting jobs
        with self.lock:

            if self.thread is not None:
                raise RuntimeError("This worker has already been started.")

            self.thread = threading.Thread(
                target=self.run,
                name="Gridworld map worker",
                daemon=True,
            )
            self.thread.start()

    def submit_check(self, client_id, map_name):
        # Add a map request without waiting for the map check to finish
        return self.submit_map_file(client_id, map_name, "check_map")

    def submit_selection(self, client_id, map_name):
        # Validate a file before the server decides whether to select its board
        return self.submit_map_file(client_id, map_name, "select_map")

    def submit_map_file(self, client_id, map_name, operation):
        # Validate the filename before adding its request to the queue
        if not isinstance(map_name, str):
            raise ValueError("The map name must be text.")

        if map_name.strip() == "":
            raise ValueError("The map name cannot be empty.")

        details = {
            "operation": operation,
            "map_name": map_name,
        }

        return self.submit_job(client_id, details)

    def submit_generation(self, client_id, rows, columns, seed=None, treasure_count=3):
        # The worker checks generator settings and returns a failed result if needed
        details = {
            "operation": "generate_map",
            "rows": rows,
            "columns": columns,
            "seed": seed,
            "treasure_count": treasure_count,
        }

        return self.submit_job(client_id, details)

    def submit_job(self, client_id, details):
        # Create a job ID and store one complete request in the queue
        if type(client_id) is not int:
            raise ValueError("The client ID must be an integer.")

        if client_id < 1:
            raise ValueError("The client ID must be positive.")

        # Keep ID allocation and queue submission together when clients submit at once
        with self.lock:

            if self.thread is None:
                raise RuntimeError("Start the worker before submitting jobs.")

            if self.stopping:
                raise RuntimeError("The worker is stopping.")

            job_id = self.next_job_id
            job = {
                "job_id": job_id,
                "client_id": client_id,
            }
            job.update(details)

            # Queue.Full lets the server report that the map service is busy
            self.jobs.put_nowait(job)
            self.next_job_id += 1

        return job_id

    def run(self):
        # AI was used for help See AI-USAGE.md for details

        # Keep the worker running until it receives a stop instruction
        while True:

            # Get the next job from the queue and wait if it is empty
            job = self.jobs.get()

            try:

                # Stop the worker if the job is None
                if job is None:
                    return  # None marks the end of the queue

                # Process the job such as validating or generating a map
                result = self.process_job(job)

                # Store the result in the results queue for the server
                self.results.put(result)
            # Mark the job as done even if an error occurs
            finally:
                self.jobs.task_done()

    def process_job(self, job):
        # Every result includes the requester so the server can deliver it correctly
        result = {
            "type": "map_job_result",
            "job_id": job["job_id"],
            "client_id": job["client_id"],
            "operation": job["operation"],
        }

        if "map_name" in job:
            result["map_name"] = job["map_name"]

        try:
            world_data = self.run_job(job)
        except Exception as error:
            # A failed job must not stop the worker from checking the next map
            result["ok"] = False
            result["message"] = str(error)
        else:
            result["ok"] = True
            result["message"] = "Map check passed."

            if job["operation"] == "generate_map":
                result["message"] = "Maze generated."

            result["world"] = world_data

        return result

    def run_job(self, job):
        # Choose the work to perform without changing an active match
        operation = job["operation"]

        if operation == "generate_map":
            rows = job["rows"]
            columns = job["columns"]
            seed = job["seed"]
            treasure_count = job["treasure_count"]

            return generate_maze(
                rows=rows,
                columns=columns,
                seed=seed,
                treasure_count=treasure_count,
            )

        if operation in ("check_map", "select_map"):
            map_name = job["map_name"]
            return self.check_map(map_name)

        raise ValueError("Unknown map job operation.")

    def list_maps(self):
        # Return only JSON files that stay inside the configured maps folder
        names = []

        for path in self.maps_folder.iterdir():

            if not path.is_file():
                continue

            file_extension = path.suffix.lower()

            if file_extension != ".json":
                continue

            resolved_path = path.resolve()

            if resolved_path.parent != self.maps_folder:
                continue

            names.append(path.name)

        return sorted(names)

    def check_map(self, map_name):
        # Accept a map filename instead of an arbitrary server file path
        if "/" in map_name:
            raise ValueError("Choose a map filename without folders.")

        if "\\" in map_name:
            raise ValueError("Choose a map filename without folders.")

        file_extension = Path(map_name).suffix.lower()

        if file_extension != ".json":
            raise ValueError("Choose a JSON map file.")

        map_path = self.maps_folder / map_name
        map_path = map_path.resolve()

        if map_path.parent != self.maps_folder:
            raise ValueError("The map must be inside the maps folder.")

        # Each job gets its own World so checking cannot change an active match
        world = World()
        world.load_map(map_path)
        return world.get_data()

    def get_result(self, timeout=None):
        # Queue.Empty is raised if no result arrives within the supplied timeout
        return self.results.get(timeout=timeout)

    def stop(self):
        # Reject new jobs and put the stop marker after all accepted jobs
        with self.lock:

            if self.thread is None:
                return

            if not self.stopping:
                self.stopping = True
                self.jobs.put(None)

        # Waiting outside the lock allows other callers to check the worker state
        self.thread.join()


def main(argv=None):
    # Try the queue locally before connecting it to the multiplayer server
    parser = argparse.ArgumentParser(description="Run queued Gridworld map checks")
    parser.add_argument("maps", nargs="*", default=["default.json"])
    arguments = parser.parse_args(argv)

    worker = MapJobWorker()
    worker.start()
    failed = False

    try:
        for map_name in arguments.maps:
            job_id = worker.submit_check(client_id=1, map_name=map_name)
            print(f"Queued job {job_id}: {map_name}")

        for map_name in arguments.maps:
            result = worker.get_result()
            job_id = result["job_id"]
            print(f"Job {job_id}: {result['message']}")

            if not result["ok"]:
                failed = True

    except queue.Full:
        print("The map queue is full. Try fewer maps at once.")
        failed = True
    finally:
        worker.stop()

    if failed:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
