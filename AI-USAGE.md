# AI Usage — Policy and Disclosure

This document records the course's artificial intelligence (AI) usage policy and the team's disclosure of AI assistance throughout the Gridworld Arena project.

The document is divided into two sections:

- **Part 1 — Course AI Policy:** The original rules provided for the group project.
- **Part 2 — Team AI Usage Disclosure:** How each team member used AI tools during the project milestones.

The disclosure is updated at each project checkpoint to maintain transparency about the tools and resources used during development.

---

## Part 1 — The Policy

The rule behind every line below: **you must be able to explain and modify any code you submit.** At every checkpoint the TA asks each member about their own code. "The AI wrote it" is not an answer your lab instructor will accept.

### The policy changes at the midterm

| When | Project work | What you may use AI for |
|---|---|---|
| Weeks 1–8 | Milestones 0, 1 and 2 | **Explanation only** |
| Weeks 9–12 | Milestone 3 | **AI-assisted coding allowed** |

Use a **free** model. This mirrors the practice labs, which switch at the same point.

### Weeks 1–8 — Explanation Only (Milestones 0, 1, 2)

You are welcome, and encouraged, to ask an AI assistant to **explain ideas**: what a class is for, how `argparse` works, why a loop isn't terminating, what an error message means.

You may **not** have it generate code you then submit. The prototype and the application your team hands in at Milestones 1 and 2 must be **your own work**. If a member cannot explain code in their own slice, that is treated as a possible academic-integrity issue, starting with a conversation.

### Weeks 9–12 — AI-Assisted Coding Allowed (Milestone 3)

For the final milestone you may use a free AI model to help you **write** the networking, concurrency, data-structure and algorithm code. Two conditions:

- **Do the thinking first.** Work out the design yourself — the message protocol, who does what, which data structure, which algorithm — and let the AI help with the implementation, not the decisions. Sketch your approach before you open the assistant.
- **You own the result.** You must understand every line you submit, and be able to modify it live at the presentation. If the AI produces incorrect code, **the errors are yours** — test it, and fix what's wrong.

### Always, at Every Milestone

- **Never paste in code you cannot explain.** This is the one rule that decides everything else.
- **Commits stay honest.** A commit in your name is work you did and can account for.
- **Disclose it below.** Using AI within the policy costs you nothing; not disclosing it is the problem.

---

## Part 2 — Team AI Usage Disclosure

This section records how each team member used AI tools during development.

The disclosure is organized by milestone and identifies the tools used, their purposes, and whether assistance involved explanations, debugging, code examples, or implementation guidance.

Each member is responsible for reviewing their disclosure and ensuring it accurately represents their work.

### Milestone 1 — Core Prototype

| Student | AI tool(s) used | Used it for |
|---|---|---|
| Saad Moazzam | ChatGPT | Used for explanations of nested lists, grid coordinates, functions, conditionals, loops, movement validation, reward systems, Git commands, and interpreting test output. The submitted implementation was written and verified independently based on those explanations. |
| Irfan Nasery | ChatGPT |  Used for explanations of how nested lists represent the game board, how row and column coordinates identify a tile, and how conditionals distinguish walls, open spaces, treasures, and the goal. I used those explanations to write and verify my own world and map code for the prototype. |

### Milestone 2 — Practical Application (Unit 03)

| Student | AI tool(s) used | Used it for |
|---|---|---|
| Saad Moazzam | ChatGPT | I used ChatGPT as well my course lecture notes to better understand concepts and how to apply them to this project, particularly recursion, JSON file saving and loading, and object-oriented programming. It helped me review the material and work through areas where I got stuck, such as understanding recursive pathfinding, how player data is stored and restored, and how different parts of the game interact. I also received step-by-step debugging guidance, code examples, and assistance with the hint system and CLI integration, which helped me understand errors and resolve issues during development. |
| Irfan Nasery | ChatGPT | I used ChatGPT alongside my course lecture notes to clarify concepts related to class organization, JSON map loading, recursive map validation, and command-line arguments. It helped me understand how to organize the world system, check whether locations were reachable, and handle different map configurations. The step-by-step explanations and troubleshooting guidance helped me work through difficulties and understand the concepts more clearly. |

### Milestone 3 — Final Product

| Student | AI tool(s) used | Used it for | Generated code? Where, and how was it verified? |
|---|---|---|---|
| Saad Moazzam | ChatGPT | How can I build a TCP server that assigns player IDs, manages the lobby, and sends game state in the format our terminal client expects? | Yes. ChatGPT generated the [TCP lobby server and JSON request handlers](https://github.com/saadmzmm/project-csci1030u/commit/581ff8b "TCP lobby server and JSON request handlers") and a local test script. I ran the script with our terminal client and verified that a player could join, see the board, refresh the game state, and quit cleanly. |
| Saad Moazzam | ChatGPT | How can I serve two players at the same time and keep replies and broadcasts from mixing on one connection? | Yes. ChatGPT generated the [connection threads, shared lobby lock, and per-client outgoing queues](https://github.com/saadmzmm/project-csci1030u/commit/d760872 "connection threads, shared lobby lock, and per-client outgoing queues"). I ran two-client tests and verified that an idle player received roster updates, the host role transferred after a disconnect, and a player could reconnect. |
| Saad Moazzam | ChatGPT | How can I reuse our movement and scoring rules when two players reach the same treasure or goal at the same time? | Yes. ChatGPT generated the [shared gameplay and match-completion code](https://github.com/saadmzmm/project-csci1030u/commit/f928e50 "shared gameplay and match-completion code") and a local test script for simultaneous moves. I ran the tests and verified that only one player received the treasure bonus and both clients saw the same winner. |
| Saad Moazzam | ChatGPT | How can I use a stack to restore the game state before a move and allow only the player who made that move to undo it? | Yes. ChatGPT generated the [undo history stack, state restoration, and terminal undo command](https://github.com/saadmzmm/project-csci1030u/pull/5 "undo history stack, state restoration, and terminal undo command"). I tested with two terminal clients. An empty stack produced an error and play continued. The other player could not undo my move. When I undid my treasure pickup, both clients showed my position return to `[1, 0]`, my score return from 18 to −1, and the treasure reappear at `[2, 0]`. |
| Saad Moazzam | ChatGPT | How can I find a route through a selected treasure before reaching the goal and return the next direction to the player? | Yes. ChatGPT generated the [backtracking search, client and server hint handlers, and six automated tests](https://github.com/saadmzmm/project-csci1030u/commit/db40e8c "backtracking search, client and server hint handlers, and six automated tests"). It also helped me resolve a merge conflict so the client recognized both hint and map commands. All six tests passed. In a two-client demo, the second player received an error when requesting a hint to a treasure I had collected. After I used undo, the same request returned a direction. |
| Irfan Nasery | ChatGPT | My client connects to the server and runs a command loop. If the server rejects the player or disconnects, execution might skip my cleanup code. How can I make sure the connection always closes? | Yes. Generated and refactored client code, including [connecting and joining inside `try` (lines 124–129)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/client.py#L124-L129) and [closing the connection in `finally` (lines 149–151)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/client.py#L149-L151). Verified through automated connection, command, and disconnect tests. |
| Irfan Nasery | ChatGPT | I am writing a TCP client that receives JSON. Sometimes `recv()` gives me only part of the JSON, and sometimes multiple messages arrive together. How can I reliably read one complete message? | Yes. Generated and refactored `receive_message()`, including [waiting for a complete line (lines 62–64)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/network.py#L62-L64) and [buffering chunks and keeping later messages (lines 81–86)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/network.py#L81-L86). Verified through automated tests for fragmented messages, multiple messages arriving together, malformed JSON, oversized messages, and disconnections. |
| Irfan Nasery | ChatGPT | My client waits for keyboard input, so other players' updates do not appear while I am typing. How can I receive server messages in the background and safely stop the receiving thread when I quit or lose the connection? | Yes. Generated background receiving and client integration code, including [creating and starting the receiver thread (lines 130–136)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/network.py#L130-L136) and [signalling receiver shutdown in `finally` (lines 156–157)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/network.py#L156-L157). Verified as part of a 19-test suite covering updates while input waits, idle receiver shutdown, malformed updates, partial messages across timeouts, and disconnections. |
| Irfan Nasery | ChatGPT| How can my background worker wait for queued jobs and stop when it receives a stop marker? How do I make sure every job taken from the queue is marked finished? | Yes. Generated map-job queue and worker code including the [queue-processing loop in map_jobs.py (lines 113–135)](https://github.com/saadmzmm/project-csci1030u/blob/50be78e8ae2e2fcce6f89c9a3738f7f7015d6287/gridworld/networking/map_jobs.py#L113-L135). Verified through 9 map-worker tests covering job ordering and error handling plus graceful shutdown. |
| Irfan Nasery | ChatGPT  | My maze generator reaches a dead end and stops. How can I use a stack to return to the previous cell and continue exploring without visiting the same cells again? | Yes. Generated maze code including the [backtracking and passage updates in maze.py (lines 145–156)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/maze.py#L145-L156). Verified through 6 maze tests covering connectivity and repeatable seeds plus treasure reachability and JSON export. The full 43-test suite passed. |
| Irfan Nasery | ChatGPT | My map check runs in the background. The match might start before the check finishes. How can I call the server's permission checks when applying the completed selection and report a rejection without changing the active board? | Yes. Generated world-command code including [completed selection handling in world_commands.py (lines 221–232)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/world_commands.py#L221-L232). Verified through 9 world-command tests covering host and lobby checks plus queued results and real TCP communication. The full 43-test suite passed. |

---

## Disclosure and Verification

Both team members are responsible for understanding and being able to explain the project features associated with their contributions.

The project uses Git and GitHub to record development history, while [CONTRIBUTIONS.md](CONTRIBUTIONS.md) documents each student's technical contributions and supporting commits.

This document records the use of AI tools separately from code authorship and will be maintained throughout the project milestones.
