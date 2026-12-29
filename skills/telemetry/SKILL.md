---
name: telemetry
description: Start, stop, check, switch off or switch on the owner's local Langfuse telemetry (run with Docker on this computer). Runs only when the owner invokes /harness:telemetry themselves; never run it from the implement loop or the orchestrator.
---

Run this only when the owner invokes `/harness:telemetry` themselves. The implement loop and the orchestrator never run it.

Run the one subcommand the owner asked for with `scripts/telemetry.py`, then tell the owner what it printed in plain words. Take no other action.

## Steps

1. Work out which subcommand the owner wants: `start`, `stop`, `status`, `off` or `on`. If it is unclear, ask which one.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/telemetry.py" <subcommand>`, for example `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/telemetry.py" start`. For `start`, pass `--port <number>` only if the owner gave a port.
3. Relay the output plainly:
   - `start` starts Langfuse with Docker on this computer only and prints the web address and login. If it says Docker is missing or not running, or the port is taken, pass that on and change nothing else.
   - `stop` stops Langfuse; `status` says whether it is up; `off` and `on` switch sending of telemetry off and on.
