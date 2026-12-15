---
name: implement-loop
description: Start, check on, or stop the unattended background loop that runs /harness:implement milestone after milestone. Use when the user wants the harness to keep implementing in the background, or asks for the status of or to stop that loop.
---

Control the background implementation loop by running exactly one command
from the project directory. Choose it from what the user asked:

- User asks to start the loop: `start`
- User asks to stop the loop: `stop`
- User asks how it is going, or the request is unclear: `status`

Commands (run one only):

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" start
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" status
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" stop
```

Report the command's output back to the user plainly.

`start` returns immediately. A detached driver keeps working in the background
after it returns, so do not wait for the loop to finish and do not poll it.

If a step stops on a usage limit and the reset time can be read and is no more
than 12 hours away, the loop waits until 2 minutes after the reset, then starts
the next step and carries on by itself. It sends one notification naming the
reset time when the wait begins. While it waits, `status` shows "waiting for
the usage limit to reset at <time>", and `stop` ends the wait at once. Otherwise
the loop stops as before.

Do not run `/harness:implement` yourself. The driver runs it for each milestone.
Do not do any milestone work in this session.

Planning is owner-run through `/harness:plan`: the loop never plans, and `start`
refuses until every agreed requirement has a milestone.

The loop never runs the design skill (`/harness:design`) and never chooses a
design on the owner's behalf; a design is picked only with the owner present.

The loop never runs `/harness:combine-features`; combining features is owner-run. The loop never runs `/harness:tidy`; tidying spare copies is owner-run.
