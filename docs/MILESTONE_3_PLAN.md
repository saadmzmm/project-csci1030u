## Milestone 3 progress

### Irfan
- [x] Integrated the TCP/JSON command-line client with the multiplayer server. Tested with two connected clients and confirmed that both displayed the updated board and scores after a move.
- [x] Added a background receiver so players can see server updates while waiting at the command prompt. Tested receiver shutdown and disconnect handling.
- [x] Integrated the FIFO map-job queue and background worker with the multiplayer server. Tested map checks and maze generation and confirmed that the requesting player received the completed preview.
- [x] Implemented seeded backtracking maze generation. Verified that generated mazes were connected. Generation takes O(N) time and space for N board cells.
- [x] Integrated and tested the world commands. Listed available maps, checked a map file, generated a maze, and confirmed that both clients displayed the board selected by the host.

### Saad
- [x] Built the multiplayer TCP server to accept connections, assign player IDs, and manage the lobby.
- [x] Added concurrent client handling with a thread per connection, a lock for shared game state, and an outgoing queue per client.
- [x] Implemented shared movement, scoring, treasure collection, and match completion. Tested that simultaneous moves awarded a treasure only once.
- [x] Implemented an undo stack that restores positions, scores, and treasure. Verified that only the player who made the latest move could undo it.
- [x] Extended backtracking hints to route a player through a selected treasure before reaching the goal. Verified that hints used the current board after a pickup or undo.