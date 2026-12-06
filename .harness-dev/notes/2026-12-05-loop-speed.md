# Loop speed: where the hours go (observed on FootballGame, 4-5 Dec 2026)

Source: `~/Projects/FootballGame/.harness/loop/loop.log`, `.harness/archive/M175.md`, `M177.md`, and M178b's
section in `.harness/milestones.md`. A building run is roughly 1-1.5 h per milestone. Most of the wall-clock loss
is elsewhere, ranked by hours lost.

## 1. One HUMAN/BLOCKED stop idles the whole loop (~9.5 h on 5 Dec)

| Stop | Stopped (UTC) | Restarted (UTC) | Idle |
| --- | --- | --- | --- |
| M175 BLOCKED | 04:54 | 06:46 | ~1 h 50 |
| M177 BLOCKED | 11:03 | 17:43 | ~6 h 40 |
| M178b HUMAN (balance baseline decision) | 18:33 | 19:11 | ~40 min |

The driver ends at the first BLOCKED/HUMAN outcome (`final outcome: stopped for the human`), even when later TODO
milestones don't depend on the blocked one.

Proposals:
- **Continue past a blocked milestone.** Park it, notify, and pick the next TODO milestone whose dependencies don't
  include it. Stop only when nothing runnable is left. This needs a dependency field per milestone, or a conservative
  rule such as "same FR group = dependent".
- **Ask decisions up front.** At planning or pickup, list the decisions a milestone is likely to need (for example,
  a baseline that will not match, or design deviations that FR212 can't settle) and put them to the owner in one
  batch before building starts. M178b's baseline question was predictable at planning: the baseline was known to be
  stale since M176.

## 2. Phases end before their workers report, so work is redone (6 h lost on 4 Dec, plus repeated attempts)

- M168c, 4 Dec: two consecutive steps were killed at the 10800 s step limit (`exit 143`, 06:06-12:06). That is 6 h with
  no usable result. The third attempt finished in 65 min.
- M177: T3 took 5 attempts. Handoffs 3 and 5 record "the orchestrator was made to return before the worker
  reported", so the attempt was UNCOLLECTED and UNVERIFIED. The next phase then had to `ps` for stray Playwright and
  server processes and work out what had finished.
- M178b: T3 interrupted, with partial work left uncommitted (85ac0e05). It was accepted on attempt 4.

Proposals:
- The orchestrator waits for dispatched workers and verifiers, or sizes the phase so they fit, rather than returning
  mid-flight.
- When a step nears its time limit, write a handoff that says what is committed and what is in flight, instead of
  being killed with nothing recorded. A rerun after a timeout should resume from that handoff.
- Kill the processes a phase started (Playwright, `node dist/main.js`, dev servers) when it ends. Stray servers from
  earlier runs were found days old (playtest scripts 4-7 days, a dev server on :3005 3 days, a deploy-test fixture
  2 days). They slow the machine and make e2e runs flaky.

## 3. The verifier repeats every slow command

M178b fix cycle 1: the worker ran the full balance study (~13 min), then the verifier ran it again (~13 min), with
an identical result. A seconds-long identity test already proved that match play was unchanged. FootballGame
now limits the full study by project rule (CLAUDE.md, owner decision 5 Dec 2026, commit 172ec338), but the
pattern is general: any long command in a packet's Tests is paid for twice.

Proposal: for a long-running command (over N minutes), the verifier may accept the worker's saved log when the tree
hash at the worker's run equals the tree hash now. It checks the hash and the log's exit line instead of re-running.
It still re-runs every fast test.

## 4. Smaller: per-slice review overhead

FR243 was split into three slices (M178b-d). Each gets a fresh review (~15 min) plus any fix cycles. Splitting is
right for risk, but planning could weigh review overhead when slices are small and share one subsystem.
