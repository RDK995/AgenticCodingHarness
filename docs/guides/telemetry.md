# Telemetry and measurement

This page covers recording and reviewing runs, and measuring what a run used.

## Telemetry and reviewing runs

Telemetry is optional: without setup the harness behaves as before and records nothing.
Once you set it up, it covers every project on this computer that has a `.harness/` directory.

To set it up, run `/harness:telemetry start`.
Docker must be installed and running.
The command starts Langfuse on this computer, a local web app that holds the runs.
Langfuse uses several GB of memory while it runs.
The command prints the web address and the login.
The default port is 3000; pass `--port` to use another.

What is sent is the full text of each run: prompts, tool inputs and outputs, and answers, with their tokens, times and labels.
It is not masked, so any secrets that appear in a run are in it.
The record stays on this computer: it is sent only to a Langfuse address on this computer.
The model provider still receives the calls, as any Claude Code session does.

The cost is a list-price estimate of what the calls would cost on the API, not a bill.
A call to a model that is not in the price table is marked unpriced and adds nothing to the cost.

The controls are `stop`, `status`, `off` and `on`, each run as `/harness:telemetry <control>`.

- `stop` stops Langfuse and keeps its data; records made while it is stopped wait on disk and are sent once it runs again.
- `status` shows whether Langfuse is running, whether it can be reached, how many records are waiting and how many were dropped.
- `off` stops sending; nothing new is recorded, and waiting records stay where they are.
- `on` resumes sending, and the waiting records go out.

Unlike `stop`, `off` leaves Langfuse running.
What a session does before telemetry is set up, or while sending is off, is never recorded, even if the session carries on afterwards.

In Langfuse, the Sessions page groups the runs of one milestone.
Inside a run, the work is in folders: the stage (build, fix or review), then the task, then the agents that worked on it.
Runs can also be filtered by tag, such as `milestone:M3`, `stage:review` or `task:T1`.
A review covers the whole milestone, so it is not under a task.

When Langfuse cannot be reached, records wait on disk in the outbox at `~/.config/harness/telemetry/`.
They are sent in order later.
The outbox is capped at 1 GB; beyond that the oldest records are dropped, and `status` shows how many.

Reviewing runs is a separate step: `/harness:review-runs` is run only by the owner.
The implement loop and the orchestrator never run it.
It writes a dated report with the spend, the recurring problems and their causes, suggestions with their evidence, and verdicts on harness changes.
It compares the spend and the problem rates per milestone with the previous report.
Each harness change since then, and each suggestion of the previous report, gets one verdict.
The six verdicts are: worked, partly worked, no effect seen, made things worse, too little data, and intent unclear.
Reports are kept in `~/.config/harness/telemetry/run-reviews/<date>.md`, for all projects together.
If records are still waiting to be sent, the next full review covers the same period again, so they are not missed.
If a session is in the middle of something, the next review starts from that point, so a little work can appear in both.
The review changes nothing but the report and the review date.

When a milestone becomes DONE with telemetry on, and since the last review either 10 milestones have become DONE across all projects or 7 days have passed, the milestone's closing message gets one line suggesting `/harness:review-runs`.
That line appears at most once a day.

## Measuring a run

Use `python3 .harness-dev/measure-context.py <session-dir> [more...] --json report.json`
to produce deduplicated token traffic, estimated cost, role/milestone splits,
peak contexts, polling, repeated commands, duplicate validation, review/diff
counts, and the harness commit. Price assumptions are replaceable
with `--prices <json>`.

After the behavioural fixtures and independent gates are confirmed, copy
`examples/accuracy-evidence.example.json` and run
`python3 .harness-dev/check-efficiency.py report.json --accuracy-evidence <file>`.
This fails if any release threshold in the token-efficiency plan is missed.
