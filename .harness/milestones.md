# Milestones

## M1 — Planning is run by the owner through /harness:plan, and implement and the loop point to it

Status: DONE

Detail: `.harness/archive/M1.md`

## M2 — An approved feature split creates each feature's branch, worktree, requirements and plan, or refuses the whole split

Status: DONE

Detail: `.harness/archive/M2.md`

## M3 — /harness:plan suggests a feature split, acts only on the owner's yes, no or adjust, and files the main requirements

Status: DONE

Detail: `.harness/archive/M3.md`

## M4 — Two features combine onto a new combined branch with their harness state filed per feature

Status: DONE

Detail: `.harness/archive/M4.md`

## M5 — /harness:combine-features lists features and refuses unsafe combines, and only the owner runs it

Status: DONE

Detail: `.harness/archive/M5.md`

## M6 — Combining settles mechanical conflicts itself and stops on real ones with plain options, recording each

Status: DONE

Detail: `.harness/archive/M6.md`

## M7 — A combined branch is tested and either reported ready or given one fix milestone

Status: DONE

Detail: `.harness/archive/M7.md`

## M8 — Re-running a combine updates or starts fresh, and never touches main, remotes or existing branches

Status: DONE

Detail: `.harness/archive/M8.md`

## M9 — Loops in two feature worktrees run at once and each notification names its feature

Status: DONE

Detail: `.harness/archive/M9.md`

## M10 — The README documents planning, features and combining, and projects without features work as before

Status: DONE

Detail: `.harness/archive/M10.md`

## M11 — Older settled milestones shrink to one-line stubs with nothing lost, starting with this repository's own plan

Status: DONE

Detail: `.harness/archive/M11.md`

## M12 — Settling a milestone archives the one settled before it, and the harness's own instructions state the new rule

Status: DONE

Detail: `.harness/archive/M12.md`

## M13 — `/harness:tidy` lists every spare copy and removes only the clean, already-merged ones the owner says yes to

Status: DONE

Detail: `.harness/archive/M13.md`

## M14 — The README documents `/harness:tidy` as owner-only, and the loop and orchestrator say they never run it

Status: DONE

Detail: `.harness/archive/M14.md`

## M15 — A milestone run inside a feature worktree or on a combined branch commits to that branch, and one opened in a feature worktree on the wrong branch stops and says so

Status: DONE

Detail: `.harness/archive/M15.md`

## M16 — /harness:combine-features lists a feature left behind on another branch and, on the owner's yes, fast-forwards it and carries on

Status: DONE

Detail: `.harness/archive/M16.md`

## M17 — On a phone, a /harness:design options page has a pinned jump bar and option boxes shorter than the screen, and the skill checks the page at phone size before handing it over

Status: DONE

Detail: `.harness/archive/M17.md`

## M18 — The orchestrator takes a dispatched agent's report as the `Agent` call's result, ends its turn only for a backgrounded dispatch, and no longer mentions `TaskOutput`

Status: DONE

Detail: `.harness/archive/M18.md`

## M19 — When a loop step stops on a usage limit that resets within 12 hours, the loop waits, says so once, and starts the next step by itself

Status: DONE

Detail: `.harness/archive/M19.md`

## M20 — The closing messages of five owner-run skills tell the owner to `/clear` before the next step

Status: DONE

Detail: `.harness/archive/M20.md`

## M21 — `scripts/phase-brief.py <milestone>` prints everything a phase needs to start in one read-only call, and refuses inconsistent state with a plain message

Status: DONE

Detail: `.harness/archive/M21.md`

## M22 — `scripts/state.py` records a milestone's status, accepted tasks, evidence, baseline and handoff in both state files at once, or changes neither

Status: DONE

Detail: `.harness/archive/M22.md`

## M23 — The orchestrator's reference files live outside `agents/`, and the implementation phase reads a planning reference with no milestone-generation material

Status: DONE

Detail: `.harness/archive/M23.md`

## M24 — An orchestrator phase starts from one `phase-brief.py` call, records state only through `state.py`, and a continuation resumes from its handoff alone

Status: DONE

Detail: `.harness/archive/M24.md`

## M25 — A dev-only `measure-spend.py` reports token spend by role, model and milestone for given projects and dates, pricing each record by its own model

Status: DONE

Detail: `.harness/archive/M25.md`

## M26 — While earlier work is unfinished, newly agreed requirements go to a holding file that the loop ignores and never commits

Status: DONE

Detail: `.harness/archive/M26.md`

## M27 — With earlier work unfinished, an agreed holding file becomes its own feature worktree branched from main, and the current checkout is left exactly as it was

Status: DONE

Detail: `.harness/archive/M27.md`

## M28 — Once earlier work has finished, /harness:plan folds the holding file into the requirements and plans as before, flags new work that needs an unfinished milestone first, and the README explains both

Status: DONE

Detail: `.harness/archive/M28.md`

## M29 — With a telemetry config present, a session in a harness project is sent live through the plugin's hooks to a fake local Langfuse as one trace of its model calls and tool calls, subagents nested under their parent; without the config or `.harness/` nothing is sent

Status: DONE

Detail: `.harness/archive/M29.md`

## M30 — Every trace carries the FR73 labels and the harness version that produced it, and every model call a list-price cost from the harness's dated price table, with an unknown model sent unpriced and flagged

Status: DONE

Detail: `.harness/archive/M30.md`

## M31 — `/harness:telemetry` starts, stops, reports on and switches sending off and on, and refuses plainly when Docker is missing, the port is taken or the configured address is not on this computer (fake Docker, fake Langfuse)

Status: DONE

### Outcome
The owner-run `/harness:telemetry` skill, backed by `scripts/telemetry.py`, takes `start`, `stop`, `status`, `off` and `on`. `start` checks Docker, brings up a pinned Langfuse with Docker Compose bound to loopback with data kept in volumes, creates the account, project and API keys without manual steps, and writes the address and keys to the per-user config (owner-only). Sending is gated on that config being on and naming a loopback address. All of it is proved here against a fake `docker` on `PATH` and the fake Langfuse; the real run is M32. Depends on: M29. Operational-complexity signals: none (the live-environment proof is split out into M32).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M31-AC1: `python3 scripts/telemetry.py start` with no `docker` on `PATH`, and with a fake `docker` reporting the daemon not running, prints one plain message and changes nothing (no config, no compose file, no outbox written); with the chosen port already taken it says so plainly and starts nothing — `.harness-dev/test-telemetry-command.py` (FR78, AC34).
- [x] M31-AC2: The first `start` with a fake `docker` runs Docker Compose for a pinned Langfuse version bound only to 127.0.0.1 with data in named volumes, creates the account, project and API keys with no manual step, writes the address and keys to the per-user config under `~/.config/harness/telemetry/` (file readable only by the owner) and prints the web address and login; a second `start` keeps the same keys; text assertions show `skills/telemetry/SKILL.md` is an owner-run skill that runs `scripts/telemetry.py` with `start`, `stop`, `status`, `off` and `on` — same test (FR78).
- [x] M31-AC3: `stop` stops Langfuse without removing its volumes; `status` reports whether Langfuse is running and reachable, its address, the number of records waiting in the outbox, when records were last sent and the date of the last review — same test, against the fake Langfuse (FR79, AC34).
- [x] M31-AC4: After `off`, replayed hooks record and queue nothing new while records already in the outbox stay; after `on` those records are sent and later activity is recorded, with nothing from while it was off backfilled; config, Langfuse and its data are untouched by either — same test (FR80, AC34).
- [x] M31-AC5: With the config naming a non-loopback address, sending stays off, nothing is delivered to that address, and the session shows one plain message saying so, once — same test (FR81, AC34).

### Baseline
1877ad793e12ff714c2ef6ac066ece0dfec48497 on m31-telemetry-command

### Evidence
- T1 — start command, skill and refusal tests: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: python3 .harness-dev/test-telemetry-command.py exit 0, 6 tests OK. Logs: `.harness/evidence/M31-T1-verifier.log`.
- T2 — stop, status and last-sent state: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: test-telemetry-command (13), test-telemetry-outbox-send (27), test-telemetry-send (16): exit 0. Logs: `.harness/evidence/M31-T2-verifier.log`.
- T3 — off/on with no backfill; non-loopback address refused once per session: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: test-telemetry-command (17), outbox-send (27), records (18), labels (53): exit 0. Logs: `.harness/evidence/M31-T3-verifier.log`.
- M31-AC1: test-telemetry-command.py RefusalTests.test_no_docker, test_daemon_not_running, test_port_taken_and_not_running (one line, non-zero exit, no folder/config/compose/.env/outbox, no compose up) — verifier PASS, .harness/evidence/M31-T1-verifier.log
- M31-AC2: test-telemetry-command.py StartTests.test_first_and_second_start (pinned LANGFUSE_VERSION 3.29.0, only 127.0.0.1:<port>:3000 published, named volumes, LANGFUSE_INIT_*, compose up -d, config.json 0600 with pk-lf/sk-lf keys, address and login printed, second start keeps keys), SkillTests.test_skill_text — verifier PASS, .harness/evidence/M31-T1-verifier.log
- M31-AC3: test-telemetry-command.py StopStatusTests.test_stop_keeps_data (compose stop only; no down/-v/volume), test_status_running (Running/Reachable yes against FakeLangfuse, Address, Records waiting 5, Last sent, Last review), test_status_not_running — verifier PASS, .harness/evidence/M31-T2-verifier.log
- M31-AC4: test-telemetry-command.py SwitchTests.test_off_and_on (outbox keeps 3 pre records and nothing new while off; after on exactly pre0-pre2 delivered then post-on MARKs, no off-period-only MARKs; config.json bytes identical; no docker call) — verifier PASS, .harness/evidence/M31-T3-verifier.log
- M31-AC5: test-telemetry-command.py SwitchTests.test_not_local_says_so_once_per_session (host http://0.0.0.0:P, which the verifier showed does reach the loopback fake; fake got no requests; outbox unchanged; one systemMessage per session id) — verifier PASS, .harness/evidence/M31-T3-verifier.log

### Validation
Milestone validation, for the reviewer to run once: `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done` (every dev test, including the new `.harness-dev/test-telemetry-command.py`). Not run in this phase; targeted tests passed per task (test-telemetry-command 6/13/17 at T1/T2/T3; outbox-send 27, send 16, records 18, labels 53 unedited).

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task Mid/sonnet); diff 1877ad7..afce3c6, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. No report file (PASS). Reviewer re-ran test-telemetry-command.py (17 OK) and every .harness-dev/test-*.py (no failures); the real-Docker part of AC34 is M32.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: Langfuse's documented headless initialisation (organisation, project and API keys supplied as environment variables to the container on first start) is the expected route to "without manual steps"; the pinned version is chosen in this milestone and recorded in `scripts/telemetry.py`.
- Implementation: the off/on switch, last-sent time and last-review date live in a per-user `~/.config/harness/telemetry/state.json` (owner-only, written atomically under `state.lock`), not in `config.json`, so `off`/`on` leave the config byte-for-byte untouched (M31-AC4). `load_config()` returns None while switched off, so the sender stops and keeps the outbox.
- Implementation: no backfill after `on` is achieved by the hook still advancing each session's per-session state while switched off and discarding the records (no outbox write, no sender). With no config at all the hook still does nothing, as before.
- Implementation: the non-loopback message is shown through the hook's JSON `systemMessage` output, at most once per session (a per-session marker under `sessions/`); every other hook run still prints nothing.
- Implementation: the compose project, its secrets env file and the compose file live under `~/.config/harness/telemetry/langfuse/`; only the Langfuse web port is published, on 127.0.0.1. `start` treats a port held by its own running compose project as not taken.

### Follow-ups
- Langfuse 3.29.0 and the supporting image tags in scripts/telemetry.py were chosen without checking a registry; M32's real run must confirm or re-pin them.
- scripts/telemetry-hook.py module docstring still describes only the pre-M31 behaviour (prints nothing, off means exit); it should mention the switched-off collect-and-discard and the one not-local systemMessage.
- After `on`, the first model call's input may quote tool results that arrived while off (they are part of that call's new messages); no record from while off is sent on its own. Owner may want to confirm this reading of "nothing backfilled".
- FR76 outbox cap and dropped count shown by `status` are not part of M31.


## M32 — A real run on this computer: `/harness:telemetry start` brings up a real local Langfuse, a real harness session appears in its web UI with its labels and nested subagents, and its data survives stop and start

Status: REVIEW

### Outcome
The one recorded real check the owner agreed (AC34): run on this computer against the real Docker and a real Langfuse, never in an automated test. Whatever the real Langfuse exposes that the fake did not is fixed here, with a fake-Langfuse test reproducing it. Depends on: M30, M31. This milestone owns the AC34 live run. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: the command's implementation is M31, so only fixes found by the live run land here.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M32-AC1: `python3 scripts/telemetry.py start` on this computer brings up the pinned Langfuse under Docker reachable only on loopback, and writes the address and keys to the per-user config with owner-only permissions; the command output, `docker compose ps` and `ls -l` of the config are recorded in `.harness/evidence/M32-live.md` (FR78, AC34).
- [ ] M32-AC2: A real harness session that dispatches at least one subagent, run with this checkout's plugin (`claude --plugin-dir /Users/ryankenny/Tools/harness-in-dev`) in a scratch harness project outside `~/Projects`, appears in the real Langfuse web UI with its FR73 labels and its subagent nested under it; the trace's web address and the Langfuse API's view of that trace are recorded in the same evidence file (FR72, FR73, AC34).
- [ ] M32-AC3: After `python3 scripts/telemetry.py stop` then `start`, that same trace is still present; the API's view after restart is recorded in the same evidence file (FR79, AC34).

### Baseline
b4793cac3eaa0c5f4a4f025e90c1c8de8056c36e on m32-live-telemetry-run

### Evidence
- T1 — live start on real Docker; MinIO image pin fixed: Mid (sonnet), attempt 3 Mid PASS — routed Mid: NOT_EASILY_VERIFIED. Verifier: test-telemetry-command.py exit 0 18 OK; live compose ps 6 up, web 127.0.0.1:3300 only; config.json 0600; health OK 3.29.0; keyed projects 200. Logs: `.harness/evidence/M32-T1-verifier.log`.
- M32-AC1: .harness/evidence/M32-live.md section M32-AC1 (start output, compose ps, ls -l, health, keyed check, lsof); verifier .harness/evidence/M32-T1-verifier.log
- T2 — real claude session with a navigator subagent reaches real Langfuse: Mid (sonnet), attempt 3 Mid PASS — routed Mid: NOT_EASILY_VERIFIED. Verifier: 4 telemetry test files exit 0; live GET trace 85397ea3 200 with FR73 metadata, sessionId scratch-app/main/M1, harness:navigator span parented to Agent span; web address 200. Logs: `.harness/evidence/M32-T2-verifier.log`.
- M32-AC2: .harness/evidence/M32-live.md section M32-AC2 (claude -p run in /tmp scratch project, trace 85397ea3-127b-4cd5-9576-52d0db6467fa API view, web address); verifier .harness/evidence/M32-T2-verifier.log
- T3 — trace survives real stop then start: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: readback trace 85397ea3 200, 10 observations after restart; status Running yes Reachable yes; volumes CreatedAt 17:06:20 before stop. Logs: `.harness/evidence/M32-T3-verifier.log`.
- M32-AC3: .harness/evidence/M32-live.md section M32-AC3 (before/after read-back, stop, ps -a, volume ls, status, start); verifier .harness/evidence/M32-T3-verifier.log
- T4 — start right after stop no longer refused by TIME_WAIT on the port: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: test-telemetry-command.py exit 0 20 OK; red at 57a4dd4 exit 1 on test_time_wait_only_port_is_free; live status and readback 200. Logs: `.harness/evidence/M32-T4-verifier.log`.

### Validation
Milestone validation, for the reviewer to run once: `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done`. Not run in this phase. Targeted per task: `.harness-dev/test-telemetry-command.py` 18 OK (T1), 20 OK (T4, red shown at 57a4dd4); send/records/labels/outbox-send 16/18/53/27 OK unedited (T2). Live, against the real Langfuse left running on 127.0.0.1:3300: trace `85397ea3-127b-4cd5-9576-52d0db6467fa` read back 200 with 10 observations after the T3 and T4 restarts; `status` Running yes, Reachable yes. Evidence: `.harness/evidence/M32-live.md`.

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: this is the only milestone that touches the owner's real Docker and real `~/.config/harness/telemetry/`. Docker 29.8.2 was installed and running at planning time. It needs several GB of memory while Langfuse runs and spends a few real model calls on the scratch session. If Docker or sign-in needs the owner, the milestone stops for the owner rather than faking the evidence.
- Planning: the per-user config written by the live run turns telemetry on for every harness project on this computer, but only copies of the harness that include telemetry send anything; the `AgenticCodingHarness` copy used by FootballGame does not until the owner updates it.
- Implementation: the live run uses port 3300 (`start --port 3300`), because ports 3000 and 3100 on this computer are held by the owner's own programs; the config now names 127.0.0.1:3300, so later starts reuse it.
- Implementation: T4 (port probe fix) was added mid-phase because T3's live stop-then-start showed `start` falsely refusing a port held only by TIME_WAIT connections; this is the milestone outcome's "fixed here, with a fake test reproducing it" case, not new scope.

### Follow-ups
- The navigator subagent span in the real trace has no endTime (subagent was launched in the background); delivery is unaffected, but its duration is not shown in Langfuse.
- FR73 labels are carried in trace metadata and sessionId; Langfuse `tags` is empty. Reviewer/owner may want labels also as tags for filtering in the web UI.
- Only sessions running the `implement` skill get a milestone label; a plain session in a harness project gets sessionId `<project>/<checkout>/other`.
- When `docker compose up` fails, `start` prints a generic message and hides Docker's error; a short excerpt would have made the MinIO pull failure (T1) diagnosable without running compose by hand.
- MINIO_IMAGE is now pinned by digest (cgr.dev/chainguard/minio@sha256:...) because Chainguard publishes only `latest`; it is a concrete pin but not a version tag.


## M33 — Milestone status changes, verifier results, review verdicts, worker retries and tier escalations arrive as events on the trace of the run they happened in, derived only from what the harness already writes

Status: TODO

### Outcome
FR74's harness events, first half: the telemetry hooks derive status changes from writes to `.harness/state.json` / `.harness/milestones.md`, verifier results and review verdicts from those subagents' return contracts when they stop, and retries and tier escalations from the orchestrator re-dispatching the same task id (same tier = retry, higher tier = escalation). No agent or skill is asked to report telemetry. FR74's seven event kinds were planned as two milestones (this one and M34, which owns FR74) because one would have carried seven criteria. Depends on: M29. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M33-AC1: A fixture session whose write changes a milestone's status in `.harness/state.json` and `.harness/milestones.md` produces one status-change event (milestone, old and new status) on that session's trace — `.harness-dev/test-telemetry-events.py` (FR74, AC32).
- [ ] M33-AC2: Fixture verifier returns of PASS and FAIL each produce one verifier-result event (task, command, exit status, pass or fail) and a fixture reviewer return produces one review-verdict event (verdict, finding count, review-cycle number), read from the return contracts when those subagents stop, on the trace of the run they happened in — same test (FR74, AC32).
- [ ] M33-AC3: A fixture orchestrator that dispatches the same task id again at the same tier produces one retry event, and again at a higher tier one escalation event; a first dispatch produces neither — same test (FR74, AC32).
- [ ] M33-AC4: Text assertions show no file under `agents/` or `skills/` other than the telemetry and review-runs skills mentions telemetry or Langfuse, so no agent instruction asks for telemetry — same test (FR74, AC32).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: `agents/orchestrator.md` is capped at 720 lines by `.harness-dev/test-orchestrator-inventory.py` and must not change in this milestone; events come from hooks reading existing output.

### Follow-ups


## M34 — Each loop step's result, each usage-limit wait and each action a guard hook blocks arrive as events on the right trace, and the guard hooks and the loop decide exactly as before

Status: TODO

### Outcome
FR74's harness events, second half: `scripts/implement-loop.py` emits each step's result (`BOUNDARY` or `HUMAN` and its sentence) and each usage-limit wait (FR51) with its reset time, and the guard hooks record each block with the guard and reason, all through the outbox and without changing any decision. Owns FR74, whose first half is M33. Depends on: M33. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M34-AC1: A fixture loop run (a fake `claude` CLI as in `.harness-dev/test-implement-loop.py`) with a `BOUNDARY` step, a `HUMAN` step and a usage-limit step produces one loop-step event with its result and sentence for each step, and one usage-limit-wait event with the reset time, on the right trace — `.harness-dev/test-telemetry-loop-events.py` (FR74, AC32).
- [ ] M34-AC2: When `scripts/guard-bash.py` and `scripts/guard-after-handback.py` block a fixture action, one guard-block event with the guard and its reason is recorded on that session's trace, and each guard's output and exit status are byte-identical with telemetry on, with it off, and with the fake Langfuse down — same test (FR74, FR77, AC32).
- [ ] M34-AC3: With no telemetry config the loop and the guards write nothing under the per-user telemetry folder; `.harness-dev/test-implement-loop.py` passes, `.harness-dev/test-guard-bash.py` and `.harness-dev/test-guard-after-handback.py` pass without edits, and the loop's deny rules are unchanged — same test (FR71, FR77, AC33).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: guard tests in `.harness/guard-tests.md` pin `scripts/implement-loop.py` (deny rules, step-session environment, notification texts); packets that touch the loop list them. The guard scripts' decision paths are not edited beyond recording a block after it is decided.

### Follow-ups


## M35 — With Langfuse down, every telemetry hook still returns within a second and records wait in an owner-only outbox capped at 1 GB, then arrive once each and in order when it comes back, even from two sessions writing at once

Status: TODO

### Outcome
Telemetry never slows, blocks or fails harness work (FR77), and records survive Langfuse being unreachable (FR76): the outbox is safe under concurrent writers, owner-only, capped with oldest-first dropping that `status` reports, delivered with stable ids so nothing appears twice, and a killed session or cut-short subagent transcript leaves a trace marked incomplete, never failed. Depends on: M29, M31. Operational-complexity signals: CONCURRENCY_LIFECYCLE (concurrent outbox writers, one sender at a time); seam checked: the sending path itself is M29, so this milestone is only the failure behaviour.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M35-AC1: With the fake Langfuse down, every telemetry hook returns in under 1 second (measured by the test), the records land in the outbox with owner-only permissions on the file and folder, the session shows exactly one short warning that telemetry is waiting, and at most one sender runs at a time — `.harness-dev/test-telemetry-outbox.py` (FR76, FR77, AC33).
- [ ] M35-AC2: The default outbox cap is 1 GB (asserted); with the cap lowered through a test-only override, filling the outbox past it drops the oldest records first and `python3 scripts/telemetry.py status` shows the number dropped — same test (FR76, AC33).
- [ ] M35-AC3: When the fake Langfuse comes back, every queued record arrives in order with none duplicated, including records from two sessions replayed at the same time — same test (FR76, AC33).
- [ ] M35-AC4: Each telemetry hook entry point forced to raise internally exits 0, writes nothing that alters the tool call, and the tool call proceeds; `.harness-dev/test-guard-bash.py` and `.harness-dev/test-guard-after-handback.py` pass without edits — same test (FR77, AC33).
- [ ] M35-AC5: A session whose last hook never fired is marked incomplete (never failed) by the next hook or by `status`, with its records already in the outbox sent; a missing or cut-short subagent transcript sends what exists and marks that trace incomplete — same test (FR72, FR76).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: the test-only cap override exists so the cap can be tested without writing 1 GB; it does not change the default (FR76).

### Follow-ups


## M36 — `/harness:review-runs` reads the local Langfuse and writes a dated report in the per-user run-reviews folder with coverage, spend, recurring problems, the costliest runs and evidenced suggestions, and changes nothing else

Status: TODO

### Outcome
The owner-run review, backed by `scripts/review-runs.py`: it reads telemetry for all projects since the last review (or one project, or a date range), writes `~/.config/harness/telemetry/run-reviews/<YYYY-MM-DD>.md` (`-2`, `-3` for a later same-day review) whichever checkout it runs from, and records the review date. The script computes the figures; the skill reads the full text of the traces it cites and writes the causes and suggestions. Comparison with the previous report is M37 and verdicts M38. Depends on: M30, M33, M34, M35. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M36-AC1: `python3 scripts/review-runs.py` against fixture data in the fake Langfuse writes `~/.config/harness/telemetry/run-reviews/<today>.md` (under the test's `HOME`), a second run the same day writes `<today>-2.md`, both from a main-checkout and a feature-worktree fixture into the same folder, and records the review date in the per-user telemetry state — `.harness-dev/test-review-runs.py` (FR82, AC35).
- [ ] M36-AC2: The report has every FR83 section with figures equal to hand-computed fixture values: period and coverage (gaps, unpriced records, outbox backlog, records dropped), spend by project, role and model and cost per milestone labelled a list-price estimate, recurring problems (verifier failures, review cycles beyond the first, `BLOCKED` milestones, worker retries and escalations, tool errors, guard blocks, usage-limit stops, continuations), and the most expensive milestones and sessions with links to their Langfuse traces; `--project` and a date range narrow it; with no data since the last review it says so and suggests nothing — same test (FR82, FR83, AC35).
- [ ] M36-AC3: Text assertions show `skills/review-runs/SKILL.md` is owner-run, reads the full text of each trace it cites to explain causes, makes every suggestion state its evidence (numbers and trace links), expected benefit and risk, and closes by naming the report, suggesting `/harness:roast-requirements` for chosen suggestions, and telling the owner to `/clear` — same test (FR83, FR84, AC35).
- [ ] M36-AC4: Comparing snapshots of the checkout it runs from and of the per-user folder before and after the review shows only the new report and the review date changed — same test (FR84, AC35).
- [ ] M36-AC5: Text assertions show nothing in `agents/`, `skills/implement/`, `skills/implement-loop/` or the system prompt `scripts/implement-loop.py` appends runs the review — same test (FR84, AC35).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: FR82 and the later owner decision put reports in the one per-user folder; the earlier "report under `.harness/run-reviews/`" line in the first 24 Dec decision block is superseded by it.

### Follow-ups


## M37 — The review compares its headline figures per milestone with the newest earlier report, from whichever project it was written, and lists the harness changes between the two reports' versions

Status: TODO

### Outcome
The report finds the newest earlier report in the per-user `run-reviews/` folder and shows spend, cost per milestone and the per-milestone rate of each FR83 problem side by side; it states the harness version(s) it covers and lists the plugin's commits between the previous report's version and the current one, grouped by requirements batch, or names both versions when there is no git history. Depends on: M36. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M37-AC1: With a previous report in the per-user folder written from a different project fixture, the new report shows spend, cost per milestone and the per-milestone rate of each FR83 problem side by side, previous and current — `.harness-dev/test-review-compare.py` (FR88, AC38).
- [ ] M37-AC2: With no earlier report, the report says it is the first review and has no comparison section — same test (FR88, AC38).
- [ ] M37-AC3: The report states the harness version(s) it covers, with a `<commit>-dirty` version shown as a separate version, and with a fixture git history of the plugin lists the commits between the previous report's version and the current one grouped by requirements batch — same test (FR87, FR89, AC38).
- [ ] M37-AC4: With a plugin directory that is not a git repository, the report names both versions and says plainly that no change history is available — same test (FR89, AC38).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.

### Follow-ups


## M38 — The review gives each listed harness change and each earlier suggestion one verdict with before and after figures and trace links, splitting runs by harness version

Status: TODO

### Outcome
For each change M37 lists and each suggestion in the previous report, the review states the intended effect taken from what is already written and gives one verdict (worked, partly worked, no effect seen, made things worse, too little data, intent unclear) with before/after per-milestone figures and example trace links. Runs are split by their FR87 version label, not by date; batches arriving in one update share one joint verdict. The script computes the split, the figures, too little data, intent unclear and the joint grouping; the skill judges among the other verdicts from those figures. Depends on: M37. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M38-AC1: With fixture traces from two harness versions, a previous report with suggestions and a fixture plugin git history, each listed change and each earlier suggestion gets its intended effect quoted from the batch goal, requirements, commit messages or earlier suggestion, exactly one of the six verdicts, before and after per-milestone figures and example trace links; text assertions show `skills/review-runs/SKILL.md` never guesses an intent — `.harness-dev/test-review-verdicts.py` (FR90, AC38).
- [ ] M38-AC2: Runs whose dates overlap across the two versions are split into before and after by their version labels, not by date — same test (FR90, AC38).
- [ ] M38-AC3: A change with fewer than 5 milestones on either side gets **too little data**, and one with no written intent gets **intent unclear** — same test (FR90, AC38).
- [ ] M38-AC4: Two batches arriving in one harness update get one joint verdict that says plainly their effects cannot be told apart — same test (FR90, AC38).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.

### Follow-ups


## M39 — Closing a milestone suggests `/harness:review-runs` once a review is due, and the README explains telemetry, its controls and the review

Status: TODO

### Outcome
When a milestone becomes `DONE` with telemetry on and, since the last review, at least 10 milestones have become `DONE` across all projects or at least 7 days have passed, the closing message carries one line suggesting `/harness:review-runs`, at most once a day. The README documents the whole batch, so it is written last. Depends on: M33 (status-change events counted as DONE), M36 (review date), M38. Operational-complexity signals: MULTIPLE_OUTCOMES (the nudge and the README); seam checked: the README describes every milestone of the batch, so it belongs at its end, and the nudge alone is too small for its own milestone.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M39-AC1: The nudge entry point used by the implement skill's DONE step prints the one suggestion line when, since the last review, 10 milestones have become `DONE` across fixture projects, or 7 days have passed; it prints nothing at 9 milestones and 6 days, and nothing when telemetry is off or there is no config — `.harness-dev/test-telemetry-nudge.py` (FR85, AC36).
- [ ] M39-AC2: A second milestone becoming `DONE` on the same day as a nudge prints no line; the next day it does again — same test (FR85, AC36).
- [ ] M39-AC3: Text assertions show the closing message of the DONE step in `skills/implement/SKILL.md` includes that line when the nudge prints one — same test (FR85, AC36).
- [ ] M39-AC4: Text assertions show `README.md` documents setup (`/harness:telemetry start`, Docker needed, memory use), what is sent (full text, kept on this computer), cost as a list-price estimate, `stop`, `status`, `off` and `on`, the outbox and its cap, where reports are kept, the review skill with its comparison with the previous report and its verdicts on harness changes, and the nudge — `.harness-dev/test-readme-telemetry.py` (FR86, AC37).
- [ ] M39-AC5: With no telemetry config, every `.harness-dev/test-*.py` passes, with the tests that existed before this batch unchanged — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR71, AC37).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.

### Follow-ups

