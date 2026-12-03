# Build world requests and handle them on the server

from copy import deepcopy
import queue
import threading


MAX_GENERATED_PREVIEWS = 20


def read_integer(text, setting_name):
    # Give a clear error when a command setting is not a number
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"{setting_name} must be an integer.")


def build_map_file_request(parts):
    # Everything after check or select is the map filename
    action = parts[0].lower()

    if len(parts) < 2:
        raise ValueError(f"Use: {action} MAP_NAME")

    map_name = " ".join(parts[1:])
    request_type = "check_map"

    if action == "select":
        request_type = "select_map"

    return {
        "type": request_type,
        "map_name": map_name,
    }


def build_generation_request(parts):
    # A command can use defaults or provide dimensions and optional settings
    if len(parts) not in (1, 3, 4, 5):
        raise ValueError("Use: generate [ROWS COLUMNS [SEED [TREASURES]]]")

    rows = 9
    columns = 9
    seed = None
    treasure_count = 3

    if len(parts) >= 3:
        rows = read_integer(parts[1], "Rows")
        columns = read_integer(parts[2], "Columns")

    if len(parts) >= 4:
        seed = read_integer(parts[3], "Seed")

    if len(parts) == 5:
        treasure_count = read_integer(parts[4], "Treasure count")

    return {
        "type": "generate_map",
        "rows": rows,
        "columns": columns,
        "seed": seed,
        "treasure_count": treasure_count,
    }


def build_generated_selection_request(parts):
    # Generated maps are identified by the job that created them
    if len(parts) != 2:
        raise ValueError("Use: select-generated JOB_ID")

    job_id = read_integer(parts[1], "The generated job ID")

    if job_id < 1:
        raise ValueError("The generated job ID must be positive.")

    return {
        "type": "select_map",
        "generated_job_id": job_id,
    }


def build_world_request(command):
    # Choose the parser for the command entered by the player
    parts = command.split()

    if not parts:
        raise ValueError("Enter a command or type help.")

    action = parts[0].lower()

    if action == "maps":

        if len(parts) != 1:
            raise ValueError("Use: maps")

        return {"type": "list_maps"}

    if action in ("check", "select"):
        return build_map_file_request(parts)

    if action == "generate":
        return build_generation_request(parts)

    if action == "select-generated":
        return build_generated_selection_request(parts)

    raise ValueError("Unknown command. Type help for controls.")


def validate_request(client_id, request):
    # Check the requester and message before looking up the command
    if type(client_id) is not int:
        raise ValueError("The client ID must be an integer.")

    if client_id < 1:
        raise ValueError("The client ID must be positive.")

    if not isinstance(request, dict):
        raise ValueError("The request must be a JSON object.")


class WorldCommands:
    # The server supplies a callback that enforces host and lobby rules

    def __init__(self, worker, select_world=None):
        self.worker = worker
        self.select_world = select_world
        self.generated_maps = {}
        self.cache_lock = threading.Lock()

    def handle(self, client_id, request):
        # Send each request to the method that handles that command
        try:
            validate_request(client_id, request)
            command = request.get("type")

            if command == "list_maps":
                map_names = self.worker.list_maps()
                return {
                    "type": "maps",
                    "maps": map_names,
                }

            if command == "check_map":
                return self.handle_check(client_id, request)

            if command == "generate_map":
                return self.handle_generation(client_id, request)

            if command == "select_map":
                return self.handle_selection(client_id, request)

            raise ValueError("Unknown world command.")

        except queue.Full:
            return self.error_reply("The map queue is full. Try again later.")
        except (OSError, ValueError, RuntimeError) as error:
            return self.error_reply(str(error))

    def handle_check(self, client_id, request):
        # File checks run on the worker instead of blocking the connection handler
        map_name = request.get("map_name")
        job_id = self.worker.submit_check(client_id, map_name)
        return self.queued_reply(job_id)

    def handle_generation(self, client_id, request):
        # Read the settings before passing them to the queue
        rows = request.get("rows", 9)
        columns = request.get("columns", 9)
        seed = request.get("seed")
        treasure_count = request.get("treasure_count", 3)

        job_id = self.worker.submit_generation(
            client_id=client_id,
            rows=rows,
            columns=columns,
            seed=seed,
            treasure_count=treasure_count,
        )

        return self.queued_reply(job_id)

    def handle_selection(self, client_id, request):
        # The server must provide its own permission checks before selection
        if self.select_world is None:
            raise ValueError("Map selection needs server integration.")

        if "generated_job_id" in request:
            return self.select_generated(client_id, request)

        map_name = request.get("map_name")
        job_id = self.worker.submit_selection(client_id, map_name)
        return self.queued_reply(job_id)

    def queued_reply(self, job_id):
        return {
            "type": "map_job_queued",
            "job_id": job_id,
            "message": f"Map job {job_id} queued.",
        }

    def error_reply(self, message):
        return {
            "type": "error",
            "message": message,
        }

    def remember_generated_map(self, job_id, world_data):
        # Keep a private copy so game changes cannot alter a saved preview
        preview = deepcopy(world_data)

        with self.cache_lock:

            if len(self.generated_maps) >= MAX_GENERATED_PREVIEWS:
                oldest_id = min(self.generated_maps)
                del self.generated_maps[oldest_id]

            self.generated_maps[job_id] = preview

    def finish_file_selection(self, client_id, result):
        # Check current lobby permissions after the file check has finished
        world_data = result["world"]

        try:
            self.apply_selection(client_id, world_data)
        except (ValueError, RuntimeError) as error:
            result["ok"] = False
            result["message"] = str(error)
            result.pop("world", None)
        else:
            result["message"] = "Map selected."

    def get_result(self, timeout=None):
        # The server dispatcher uses the returned client ID to route this result
        result = self.worker.get_result(timeout=timeout)
        client_id = result["client_id"]

        if not result["ok"]:
            return client_id, result

        operation = result["operation"]

        if operation == "generate_map":
            job_id = result["job_id"]
            world_data = result["world"]
            self.remember_generated_map(job_id, world_data)

        if operation == "select_map":
            self.finish_file_selection(client_id, result)

        return client_id, result

    def select_generated(self, client_id, request):
        generated_job_id = request["generated_job_id"]

        if type(generated_job_id) is not int:
            raise ValueError("The generated job ID must be an integer.")

        with self.cache_lock:

            if generated_job_id not in self.generated_maps:
                raise ValueError("That generated preview is unavailable. Generate a new one.")

            saved_preview = self.generated_maps[generated_job_id]
            world_data = deepcopy(saved_preview)

        self.apply_selection(client_id, world_data)

        return {
            "type": "map_selected",
            "world": world_data,
            "message": f"Generated map {generated_job_id} selected.",
        }

    def apply_selection(self, client_id, world_data):
        # The callback checks host and lobby state under the server session lock
        if self.select_world is None:
            raise ValueError("Map selection needs server integration.")

        selection_data = deepcopy(world_data)
        self.select_world(client_id, selection_data)
