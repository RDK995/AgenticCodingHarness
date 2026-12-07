# Step speed and robustness: analysis of the FootballGame loop (15 Nov – 6 Dec 2026)

Goal set by the owner (6 Dec 2026): make each loop step faster, and make the loop
more robust so it asks fewer questions, **without reducing accuracy or quality**.
Cost is already optimised and is not the target. Idle time between steps is out of
scope where the waiting is genuinely necessary.

Owner decision, 6 Dec 2026: take forward changes **1, 2 and 3** below, the
**"unmeetable or untestable criterion"** stop pattern, and **page-level browser
testing**, via roast-requirements. The agreed requirements are in
`.harness/requirements.md` (FR1–FR14).

## Sources

- `~/Projects/FootballGame/.harness/loop/loop.log`: 85 driver runs, 353 steps.
- `~/Projects/FootballGame/.harness/archive/M*.md` (315), `.harness/reviews/` (154),
  `.harness/tasks/`, `.harness/evidence/`.
- Session transcripts in `~/.claude/projects/-Users-ryankenny-Projects-FootballGame/`
  (2.7 GB). All 353 steps were matched to their main session, so nothing was
  sampled.
- Claude Code docs (tools reference, env vars, settings, hooks), checked 6 Dec 2026.
- The analysis scripts and raw outputs went to the session scratchpad and were not
  kept.

The three analyses used different methods: transcript waiting-path attribution,
git-commit phase timing, and Bash command classification. Their hour figures
overlap across categories and are **not additive**.

## Headline numbers

| Measure | Value |
|---|---|
| Calendar span / loop running / inside steps | 502 h / 230 h / 230 h |
| Step outcomes | 272 progress, 53 human stop, 14 owner stop, 10 failed (9 timeouts), 4 finished |
| Progress steps total | 172.2 h; median 29 min, p90 ~90 min |
| Trend in progress-step time | mean 24 → 49 min, median 21 → 34 min |
| Milestones finished in one step | 252 of 294 |
| Milestones needing ≥ 1 review fix cycle | 132 of 314 (42%) |

Almost all of the growth over the period is browser tests plus waiting on them:
4.7 → 21.5 min per step. Orchestrator, verifier and reviewer model time stayed
flat. Worker model time rose slightly, 3.6 → 5.7 min. The cause is test-suite
growth, not context growth.

### Where progress-step time goes (172.2 h)

| Component | Hours | Share |
|---|---|---|
| Playwright: targeted 31.7 + full suite 15.3 + full gate 7.2 + waiting on background runs 13.8 | ~68 | 39% |
| Orchestrator (Opus) model time, ~6.6 min per step, flat | 30.0 | 17% |
| Verifier (10.7 model + 10.4 Bash, of which 7.9 Playwright) | 21.5 | 12% |
| Worker model time (plus 27.7 h worker Bash) | 20.5 | 12% |
| vitest (the full run grew from 16 s to 230 s) | 11.0 | 6% |
| Fixed-length sleeps (`perl -e 'sleep 580'` etc.), 165 commands | 4.0 | 2% |

Test infrastructure:

- Playwright grew from 86 tests in 7.3 min (20 Nov) to 288 tests in 19.5 min (3 Dec).
- `playwright.config.ts` runs 6 workers on a 10-core machine with
  `fullyParallel: false`.
- Each spec file starts its own server with its own temporary database, and there
  are no retries.

## Ranked findings: speed inside a step

### 1. The 10-minute Bash ceiling forces split, serial and polled test runs (SELECTED → FR1, FR2)

- **How often it bit.** 160 transcript results read "did not complete within its
  600s timeout", and about 20 more were cut off at 500–595 s.
- **Serial shards.** Agents ran the suite as `--shard=k/12`, one shard after
  another, to fit under the ceiling.
  - The shards in `evidence/M168c-T6-run1.log` total **36.4 min**.
  - One whole run the same day took **19.5 min** (`evidence/M168a-T1-run1-e2e.log`).
- **Waiting.** Agents spent 13.8 h waiting on background runs (11.1 h of it by
  reviewers) and 4.0 h in fixed sleeps that cannot end early.
- **What the docs say** (tools-reference, env-vars):
  - `BASH_DEFAULT_TIMEOUT_MS` is 2 min by default, and `BASH_MAX_TIMEOUT_MS` is
    10 min. The effective ceiling is the larger of the two.
  - A foreground command that reaches its timeout is moved to the background, not
    stopped.
  - In a `-p` run whose prompt is passed as text, background commands have a
    **10-minute** limit, not 30. So a suite moved to the background at 600 s can be
    stopped about 10 min later, and a run longer than about 20 min was likely to die
    part-way.
  - An effective ceiling above 2 h also becomes the background limit in unattended
    sessions.
  - It is not documented whether an `env` block inside `--settings` JSON reaches
    Bash subprocesses. The driver already builds each session's environment (the
    env dict in `session_command`), so setting the variables there is the
    documented-safe route.
- **Why the existing rule isn't enough.** `agents/reviewer.md` already asks for "one
  blocking foreground call", but a 20-minute suite cannot be one under a 10-minute
  ceiling.
- **No blocking wait exists.** `TaskOutput` was removed in v2.1.277, and Monitor
  watches without blocking. The fix is to make the foreground call long enough, not
  to wait better.

### 2. The whole suite re-runs in every review cycle (SELECTED → FR3, FR10–FR12)

- Reviewers ran the full Playwright suite 306 times, 21.0 h of raw run time.
  Counting full vitest runs and waiting, reviewer test time was about 46 h.
- 104 of 272 progress steps had 2–3 review cycles, and each cycle re-ran the full
  gate.
- FootballGame moved to impact-assessed testing on 4 Dec (FR213, `"full_suite":
  "on_request"`). Its impact lines are broad, though: an engine change is "used by
  every match". The harness default was still the full suite every review.
- Examples:
  - M35e (session `d1f0c759`): 59 min of reviewer waiting.
  - M167g (`4d9148eb`): 21-min full runs plus 38 min of waiting.
  - M34c (`3c79784a`): a reviewer re-ran a 601 s command on an unchanged tree.

### 3. Existing "guard" tests break, and only review notices (SELECTED → FR4–FR6)

- **The commonest blocking finding.** 116 of 215 blocking findings were this (91
  unit, 25 browser). In 66 review cycles it was the only blocking finding, about
  **17 h** in all.
- **What a fix cycle costs.** +16–20 min (median 22 vs 5 min after "implementation
  complete"). Two cycles cost +68 min.
- **Typical guard tests.** The route-secrecy sweep, exact public-method lists, the
  config-docs map, shared schema fixtures, and `toEqual` shape tests. Examples:
  - M14c: a new GET route was missing from the SWEPT list in
    `auction-secrecy.test.ts`.
  - M44: five server tests expected the four-field badge with `toEqual`.
  - Also M134a, M23b, M30a.
- **The same root cause drove 21 failed task attempts and escalations.** The test
  that had to change was not in the packet's `Files Allowed To Change`. M85 spent
  its whole tier ladder on this and then blocked.
- **Why not just run more tests.** A full unit run per milestone would cost about
  what it saves (2.5–4 min × 314 milestones ≈ 21 h).

### 4. Flaky-test proof runs are serial and duplicated (not selected yet)

- Workers ran `for i in 1..5` loops one run after another, then the verifier re-ran
  the same loop. Verifier test time was 17.4 h.
- `--repeat-each=N --workers=N` in one call is about 4–5x faster and a harsher
  proof.
- 17.0 h went on identical test runs with no source change in between. Of that,
  4.3 h was the worker re-running the same spec (M6b, session `09af6245`).

### 5. Random-outcome browser tests are both the flaky ones and the slow ones (not selected yet)

- 24 spec files loop "play up to N matches until a goal, chance, card or penalty".
  The top 10 files are 42% of suite time.
- Flake chasing cost at least ~22 h. M168a–c alone took 18.8 h, and 88 of 315
  milestones mention flakiness.
- The scripted test match arrived with M178b–d on 5 Dec, after a test-only seed
  hook was declined on 3 Dec (`archive/M168a.md`). Having it on 3 Dec would have
  saved ~15 h.
- Follow-up: migrate the remaining chance-loop specs and cut their timeouts.

### 6. The timeouts were steps too big, not hung (not selected yet)

- 9 steps hit the 3-hour limit. Each had committed 3–15 commits, and their retries
  finished in 13–40 min (one took 65).
- Measured from the last commit to the kill, only about 4.3 h of work was really
  lost.
- Fix: the driver exports the step deadline, and the orchestrator hands off rather
  than starting a review or a whole-suite run when less than ~45 min remains.
- M34f: `twenty-team-phone.spec.ts` is a single 27-min test, and it was re-run 4
  times.

### 7. Smaller items

- The as-built drawing (3.7 h) runs after the reviewer; it could run alongside it.
- Failures that existed before the milestone cost ~8.5 h of review rework (15
  reviews: M113a, M121, M133). A background baseline run at pick-up would record
  them first.
- Parallel independent tasks: 14.7 h at most, but only ~4.1 h on a dependency
  estimate (162 of 699 non-first tasks look independent). Overlapping a worker with
  the previous verifier needs a worktree.
- Worker turn-limit handoffs cost ~7 h. Top-tier design tasks hand off 50% of the
  time.

**Rejected:** starting tasks at a higher tier. Only 12–17% of mid-tier design and
browser-test tasks escalate. Top-tier tasks are slower (7.2 vs 4.2 min median) and
hit turn limits 16% of the time.

**Worth measuring, not yet evidenced:** `fullyParallel: true`, or more than 6
Playwright workers.

## Ranked findings: fewer questions

Of the 53 human stops:

- **16 necessary:** genuine product, priority or live-ops calls.
- **20 decidable:** the owner picked the recommended or obvious option, or repeated
  an earlier decision.
- **17 preventable.**

| Pattern | Stops | Examples | Rule that removes it |
|---|---|---|---|
| **Criterion contradictory, unreachable or untestable (SELECTED → FR7–FR9)** | 11 | M59, M35e, M119b, M167h, M163, M13a, M27c, M149 | At planning, check every criterion is reachable and testable. At pick-up, apply the recommended reword when it keeps the requirement's intent, record it, and let the owner veto afterwards |
| Flaky tests exhausted the review or retry cap | 7 | M60b, M164b, M168a, M168b, M177 | When every criterion passes and the only open finding is a flake outside the milestone, carry it to a follow-up |
| New requirements arrived mid-plan | 6 | M9c, M50b, M187 | Standing preference: finish the current milestone, plan the new work next, start once it is planned |
| Harness mechanics | 6 | M27c (stopped again after resolution), M101 ×2 (parked, asked again), M149 (checklist tool), M160 (design image missing) | Sync state on resolution, skip parked milestones, accept set-aside criteria, check design inputs at planning |
| Cosmetic design or wording differences | 5 | M160, M161, M164, M163a, M175 | Extend FR212 "decided by the loop" with defaults: readable contrast, never truncate text, keep full names |
| Balance threshold or baseline | 3 | M12e1, M178b, M136b | Retune thresholds not in the requirements and record it; re-save the baseline when all checks pass |
| Waiting for a background run | 3 | M46b, M60b, M138 | Goes away with finding 1 |

Caveats on the classification:

- Finding classes come from keyword rules plus a manual read, so allow about ±10%
  per class.
- For M27c, M47a, M85 (its second stop), M102 and M156, it is unknown whether the
  owner picked the recommended option.

## Not measured

- What turn-limit continuations cost (~375 truncations).
- Playwright server start-up time per spec file.
- Per-file vitest timings, and the cause of the vitest jump at M140.
- Suite timings after M178 (no full runs since 4 Dec).
- How much parallel subagents overlap within the category totals.
