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
| Irfan Nasery | Not recorded | An individual Milestone 1 disclosure was not included in the original record. To be confirmed by Irfan. |

### Milestone 2 — Practical Application (Unit 03)

| Student | AI tool(s) used | Used it for |
|---|---|---|
| Saad Moazzam | ChatGPT | I used ChatGPT as well my course lecture notes to better understand concepts and how to apply them to this project, particularly recursion, JSON file saving and loading, and object-oriented programming. It helped me review the material and work through areas where I got stuck, such as understanding recursive pathfinding, how player data is stored and restored, and how different parts of the game interact. I also received step-by-step debugging guidance, code examples, and assistance with the hint system and CLI integration, which helped me understand errors and resolve issues during development. |
| Irfan Nasery | ChatGPT | I used ChatGPT alongside my course lecture notes to clarify concepts related to class organization, JSON map loading, recursive map validation, and command-line arguments. It helped me understand how to organize the world system, check whether locations were reachable, and handle different map configurations. The step-by-step explanations and troubleshooting guidance helped me work through difficulties and understand the concepts more clearly. |

### Milestone 3 — Final Product

**Status:** Not yet completed.

This section will be updated as Milestone 3 development progresses.

| Student | AI tool(s) used | Used it for | Generated code? Where, and how was it verified? |
|---|---|---|---|
| Saad Moazzam | — | — | — |
| Irfan Nasery | ChatGPT | My client connects to the server and runs a command loop. If the server rejects the player or disconnects, execution might skip my cleanup code. How can I make sure the connection always closes? | Yes. Generated and refactored client code, including [connection and cleanup using `try`, `except`, and `finally` (lines 103–137)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/client.py#L103-L137). Verified through automated connection, command, and disconnect tests. |
| Irfan Nasery | ChatGPT | I am writing a TCP client that receives JSON. Sometimes `recv()` gives me only part of the JSON, and sometimes multiple messages arrive together. How can I reliably read one complete message? | Yes. Generated and refactored [`receive_message()` (lines 56–105)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/network.py#L56-L105). Verified through automated tests for fragmented messages, multiple messages arriving together, malformed JSON, oversized messages, and disconnections. |
| Irfan Nasery | ChatGPT | My client waits for keyboard input, so other players' updates do not appear while I am typing. How can I receive server messages in the background and safely stop the receiving thread when I quit or lose the connection? | Yes. Generated the [background receiver setup and message loop in `network.py` (lines 116–157)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/network.py#L116-L157), integrated into [the client startup (lines 119–120)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/client.py#L119-L120). Verified as part of a 19-test suite covering updates while input waits, idle receiver shutdown, malformed updates, partial messages across timeouts, and disconnections. |
| Irfan Nasery | ChatGPT| How can my background worker wait for queued jobs and stop when it receives a stop marker? How do I make sure every job taken from the queue is marked finished? | Yes. Generated map-job queue and worker code including the [queue-processing loop in map_jobs.py (lines 84–94)](https://github.com/saadmzmm/project-csci1030u/blob/main/gridworld/networking/map_jobs.py#L84-L94). Verified through 9 map-worker tests covering job ordering and error handling plus graceful shutdown. |



---

## Disclosure and Verification

Both team members are responsible for understanding and being able to explain the project features associated with their contributions.

The project uses Git and GitHub to record development history, while [CONTRIBUTIONS.md](CONTRIBUTIONS.md) documents each student's technical contributions and supporting commits.

This document records the use of AI tools separately from code authorship and will be maintained throughout the remaining project milestones.