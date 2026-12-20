# Test Plan: `cli-anything-gemini-desktop` & `swarm_board`

## Inventory
- `test_core.py`: Unit tests for dynamic version discovery, UIA sidebar navigation filtering (ID/EN), chat matching (exact, substring, ambiguous, missing), and Click CLI `--json` contracts.
- `test_swarm_board.py`: Unit & concurrency tests for `swarm_board.py` (create, list, join, multi-thread append under Windows `msvcrt` lock, `@mention` parsing, short long-poll `wait`, `[done]`/`[blocker]` status transitions, advisory file `lock`/`unlock` conflicts, and worker brief generation + mocked spawn).

## Execution
```powershell
python -m unittest discover -s "C:\Users\zbook\.gemini\antigravity\scratch\gemini-desktop-swarm\agent-harness\cli_anything\gemini_desktop\tests" -p "test_*.py" -v
```
