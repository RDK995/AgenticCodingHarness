# External practices for reducing token cost in orchestrator + worker coding agents (researched 11 Dec 2026)

Scope: what Anthropic and others publish about cost in multi-agent coding systems, and what it means for this harness. The harness has an Opus orchestrator at 37.5% of spend, Sonnet, Haiku and Opus workers, an Opus or Sonnet reviewer and a Haiku verifier. See `../../README.md`.

## 1. What Anthropic publishes on multi-agent cost

### Takeaway
Anthropic says multi-agent setups cost a lot of tokens (about 15x a chat) and pay off only for high-value, parallel work. It says most coding is a poor fit. Its newest cost guidance (Apr 2026) inverts the hierarchy: a cheap model drives the work and consults Opus only at decision points. In Anthropic's eval, that was both better and cheaper than running Sonnet alone.

### Cited Findings
- **Token multiples.** Agents use about 4x the tokens of a chat, and multi-agent systems about 15x. On BrowseComp, token usage alone explains 80% of performance variance. Token usage, tool-call count and model choice together explain 95%. — [Anthropic, multi-agent research system (Jun 2025)](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Opus lead with Sonnet subagents.** An Opus 4 lead with Sonnet 4 subagents beat single-agent Opus 4 by 90.2% on Anthropic's internal research eval. Upgrading to Sonnet 4 gained more than doubling the token budget on Sonnet 3.7. — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Fit.** Multi-agent work is a poor fit for tasks with "many inter-agent dependencies"; the article names most coding tasks as an example. It suits high-value tasks where the value justifies the extra cost. — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Effort scaling.** Anthropic gives explicit budgets: a simple task gets 1 agent and 3–10 tool calls, a comparison gets 2–4 subagents, complex work gets 10 or more. Early versions over-spawned, for example 50 subagents for a simple query. Subagents can write large outputs to files and pass back "lightweight references". — [same](https://www.anthropic.com/engineering/multi-agent-research-system)
- **Subagent summaries.** A subagent may use "tens of thousands of tokens or more" but should return a condensed summary of "often 1,000-2,000 tokens". — [Anthropic, Effective context engineering (Sep 2025)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- **Advisor strategy (Apr 9 2026).** This inverts the sub-agent pattern: "a smaller model drives the task and escalates when needed", with no decomposition or worker pool. Published results:
  - Sonnet with an Opus advisor scored +2.7 points on SWE-bench Multilingual (300 problems, 5 trials) and cost 11.9% less per agentic task than Sonnet alone.
  - Haiku with an Opus advisor scored 41.2% on BrowseComp, against 19.7% for Haiku alone. It trails Sonnet alone by 29% in score but costs 85% less.
  - The advisor typically writes 400–700 tokens per consultation.
  - Anthropic recommends running your own evals on Sonnet alone, Sonnet with an Opus advisor, and Opus alone.
  - [Claude blog, The advisor strategy](https://claude.com/blog/the-advisor-strategy)
- **Advisor in Claude Code.**
  - It is enabled with `/advisor opus`, the `advisorModel` setting or `--advisor`. It runs on subscription and API billing but not on Bedrock, Vertex or Foundry.
  - "Subagents inherit the configured advisor and apply the same pairing check against their own model." The advisor must rank at or above the main model. For example, a Sonnet 5.5 main model accepts Opus 5 or later.
  - The documented pairing "Sonnet main + Opus advisor" is described as: Sonnet "handles routine work and escalates planning, ambiguous failures, and completion checks to Opus".
  - Claude tends to consult the advisor before committing to an approach, when an error recurs, and "before declaring a task done". There is "no setting to cap or force advisor calls" in Claude Code; only prompt instructions steer it.
  - Toggling the advisor does not invalidate the main cache. However, "each advisor call processes the full transcript anew, with no reuse between calls".
  - [Claude Code docs, advisor](https://code.claude.com/docs/en/advisor)
- **Model choice guidance in Claude Code docs.**
  - "Start with Opus for most coding and other complex, multi-step work, and switch to Sonnet … for lighter, well-scoped tasks." Use `model: haiku` for simple subagent tasks.
  - For agent teams, "Use Sonnet for teammates. It balances capability and cost for coordination tasks." Agent teams use "approximately 7x more tokens than standard sessions" when teammates run in plan mode.
  - [Claude Code docs, costs](https://code.claude.com/docs/en/costs)
- **opusplan.** This setting runs Opus in plan mode and Sonnet for execution. Each plan-mode toggle is a model switch and starts a fresh cache. — [Claude Code docs, prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Long-running harness (Nov 2025).** Anthropic's design uses:
  - an initializer agent, a `claude-progress.txt` file and git commits;
  - a JSON feature list in which agents may only flip `passes` (JSON because it is "less likely to inappropriately overwrite" than Markdown);
  - "only one feature at a time";
  - a fixed startup routine, plus an `init.sh` that "saves Claude some tokens in every session".

  Failure modes it reports: declaring victory too early, and marking features done after only unit or curl tests. Browser-level testing fixed the latter. No token figures are given. — [Anthropic, Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

### Inferences
- The harness already follows most of Anthropic's long-running pattern: state files, one milestone at a time, and independent verification. The structural lever Anthropic itself now promotes is the **advisor inversion**: a Sonnet orchestrator with an Opus advisor called at planning, ambiguous failures and the completion check. That targets exactly the "orchestrator on Sonnet" risk in the README, which is weak verification and trusting worker claims. It keeps Opus judgment at the "before declaring done" point.
- Caveat on the advisor: each call re-reads the full transcript uncached at Opus rates. At an orchestrator median peak of 91k tokens, a few calls per run is about 100–300k uncached Opus input tokens. That is not trivial, so advisor calls must be few. Claude Code has no `max_uses` cap, so the cap would have to be written into the prompt.
- Anthropic's own data point that the model upgrade beat doubling the budget implies that model choice for the *planner* matters more than raw token volume.

### Gaps
- No Anthropic publication gives a figure for Sonnet-as-orchestrator against Opus-as-orchestrator on coding.
- The advisor's +2.7 points and −11.9% result is for an Opus 4.6 advisor with a Sonnet 4.6 executor on single-agent SWE-bench. I found no results for 5.x-generation models or for an advisor inside a subagent.
- I could not confirm whether a background subagent's advisor calls count against the same subscription window weighting as Opus main-model use.

## 2. Smaller vs larger model as orchestrator: quality impact, failure modes, mitigations

### Takeaway
The available evidence, mostly from non-coding tasks, says multi-agent systems are **planner-limited, not executor-limited**. Orchestrator capacity and reasoning matter more than worker size. Verification failures are a leading, predictive cause of multi-agent failure. That argues against a plain swap of the orchestrator to Sonnet unless the checking is moved into deterministic gates or an Opus checkpoint.

### Cited Findings
- **GAIA ablation (Qwen3).** An 8B orchestrator with thinking scored 23.0 / 23.0 / 23.6 with 1.7B / 8B / 32B sub-agents. Without thinking it scored 7.9 / 12.7 / 13.3. Moving the orchestrator from 8B to 32B gave "only moderate gains", less than turning on thinking in the 8B. The authors conclude: "multi-agent systems are planner-limited rather than executor-limited." — [Żywot et al., arXiv 2601.11327 (rev. Apr 2026)](https://arxiv.org/html/2601.11327v2)
- **Other domains.** A building-operations study (25 size pairings) found accuracy "primarily driven by the orchestrator tier". In a chest X-ray agent study, dispatch was fairly insensitive to orchestrator size (87.0% to 93.0% going from 4B to 30B), but conflict resolution, which is synthesis and judgment, was "considerably more sensitive" to it. These are search snippets only and were not fully read: [OptAgent arXiv 2601.20005](https://arxiv.org/pdf/2601.20005); [RadAgents arXiv 2509.20490](https://arxiv.org/pdf/2509.20490)
- **MAST failure taxonomy (Berkeley, 2025).**
  - It finds 14 failure modes in 3 categories, built from 150 traces (κ = 0.88) and 1,600+ annotated traces across 7 frameworks.
  - The **task verification** category covers premature termination, no or incomplete verification, and incorrect verification.
  - The authors argue that better base models alone will not fix these failures, which come from organizational design.
  - [Cemri et al., arXiv 2503.13657](https://arxiv.org/abs/2503.13657v3)
  - A later secondary paper reports that incorrect verification shows the largest gap between failed and successful traces across all models. Single source. — [arXiv 2601.17915](https://arxiv.org/pdf/2601.17915)
- **Anthropic on premature completion.** Even with Opus, agents "mark features done prematurely" and declare victory early. The mitigations are an external feature list, one feature per session, and test-like-a-user verification. — [Anthropic, Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- **Advisor completion check.** The advisor is consulted "before declaring a task complete". Claude "surfaces the conflict rather than following the guidance unconditionally" when its own evidence contradicts the advice. — [Claude Code docs, advisor](https://code.claude.com/docs/en/advisor)

### Inferences
- The orchestrator's expensive judgment comes in a few places: sizing and splitting, routing tier, and deciding whether a worker result is really done. The rest is mechanical: reading state, writing packets, recording evidence. The literature says the judgment parts are where model capacity matters.
- Safer ways to move the orchestrator to Sonnet, in order of evidence strength:
  1. Move "is it done?" into **deterministic gates**: scripts that re-run tests, check that files touched stay within scope, and check that evidence is present. The existing Haiku verifier plus scripts already does part of this.
  2. Add an **Opus checkpoint** only at planning or sizing and at acceptance (the advisor, or a short Opus subagent call).
  3. Keep reasoning or effort high on the Sonnet orchestrator (from the GAIA thinking result).
- The README's proposed trial is the right shape and should be kept: about 10 milestones, comparing the reviewer cycle ≥ 2 rate, the retry rate and $/milestone. MAST suggests also tracking **premature-acceptance** events, meaning work the reviewer bounces that the orchestrator had accepted.

### Gaps
- I found no coding-benchmark ablation of orchestrator model size. All the clean ablations are on GAIA or non-coding domains, with open-weight models much smaller than Sonnet or Opus.
- I found no published Sonnet 5.x against Opus 5.x comparison on orchestration or verification tasks.

## 3. Model routing, cascades and escalation ladders

### Takeaway
Two-tier routing pays off. Deeper ladders rarely do. Escalating early to the strong model is cheaper than repeated cheap retries when the cheap model's failure signal is weak. One 2026 coding-agent paper found that delegating to a cheaper model *raised* total cost in half of the settings it tested, because extra turns cost more than the cheaper per-token rate saves.

### Cited Findings
- **Cascade depth.** Two-model cascades raise mean accuracy over single-model selection by 2.1–8.2 points. Adding more than two models did not help in 118 of 135 comparisons, adding at most 0.43 points. The optimum equalises "expected accuracy gain to expected downstream cost" across escalation boundaries. Extra depth helped only with idealised confidence scores, and those gains vanished when scores reflected shared query difficulty. — [Bouchard, "Is Escalation Worth It?", arXiv 2605.06350 (May/Oct 2026)](https://arxiv.org/abs/2605.06350)
- **Recovery routing for coding agents.**
  - The choices after a failure are cheap recovery or escalating to a frontier model. The two have "complementary success patterns".
  - One calibrated policy beat *always-escalate* on solve rate at **35% of its mean recovery cost** (GPT-5.4-nano / GPT-5.4).
  - Note: the v2 listing was withdrawn at ByteDance's request (internal review), so treat it as preliminary.
  - [CodeRescue, arXiv 2607.19338 (Jul 2026)](https://arxiv.org/abs/2607.19338)
- **Turns drive cost.**
  - In coding-agent trajectories, turn count explains 84% of the variance in log cost, against 4% for observation size. Median observations are 118–286 tokens.
  - 98.6% of input tokens are served from cache.
  - "Delegation to a cheaper model raises cost in half of the evaluated settings", near the authors' closed-form break-even prediction.
  - [TurnCost, arXiv 2610.15093 (Oct 2026)](https://arxiv.org/abs/2610.15093)
- Other 2026 cascade work found but not read in depth: CascadeDebate, with deliberation before escalation ([arXiv 2604.12262](https://arxiv.org/html/2604.12262)), and Cluster–Route–Escalate ([arXiv 2606.27457](https://arxiv.org/pdf/2606.27457)). Older classics such as FrugalGPT (2023) and RouteLLM (2024) were not re-fetched; they are flagged as pre-2025 background only.

### Inferences
- The harness's "escalate on attempt 4 to Top" ladder is a deep, multi-step ladder. The cascade evidence says most of the value is in **one** cheap-to-strong boundary. Ladders past two tiers rarely add accuracy and do add the structural cost of the failed cheap attempts. A tighter rule follows: at most one cheap retry, which is the "cheap recovery" that CodeRescue finds complementary, then escalate. Escalate immediately when the failure signal is ambiguous: the same error recurring, or a test failure the worker cannot explain.
- TurnCost's break-even result explains why Haiku or Sonnet workers on hard tasks can cost more than Opus. If a cheaper tier takes about 2x the turns over a large cached context, the per-token saving disappears. Routing should use expected turns, not price per token alone. The harness's own data (Sonnet worker median 13 turns, Opus worker median 23, which includes retries) could be used to fit this.
- Routing by difficulty at the start (first-time Top) is justified only when difficulty is predictable from the packet. The cascade paper says a weak difficulty signal makes extra tiers worthless.

### Gaps
- I found no published numbers for the specific crossover "after N cheap retries, escalation is cheaper" in coding agents. CodeRescue's thresholds and the SWE-Router paper's details were not accessible.
- I found no 2025–2026 study of Haiku, Sonnet and Opus specifically as a routing ladder.

## 4. Context management techniques

### Takeaway
The proven levers are small orchestrator context, short subagent returns, observation masking or tool-result clearing, structured progress files, and scripts that do state reads. **Turn count matters more than observation size**, so collapsing many small state-read calls into one script call is worth more than trimming prompts. This matches the README's own finding that prompt trimming is a minor lever.

### Cited Findings
- **Anthropic's context-engineering advice** (Sep 2025):
  - Tool-result clearing is "one of the safest lightest touch forms of compaction".
  - Compaction keeps decisions, bugs and the "five most recently accessed files".
  - Structured note-taking (NOTES.md or a todo list) suits "iterative development with clear milestones".
  - Just-in-time retrieval keeps "file paths, stored queries, web links", while Claude Code preloads CLAUDE.md and uses grep and glob just in time.
  - [Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- **Observation masking vs LLM summarization.** On SWE-agent, simple observation masking roughly **halves cost** against the raw agent and matches the solve rate of LLM summarization. There is initial evidence that this generalises to OpenHands. — [arXiv 2508.21433 (Aug 2025)](https://arxiv.org/abs/2508.21433)
- **OpenHands condenser.** It cuts per-turn API cost "up to 2x" on a SWE-bench Verified subset, with slightly more problems solved. This is a vendor figure. — [OpenHands blog (Apr 2025)](https://openhands.dev/blog/openhands-context-condensensation-for-more-efficient-ai-agents)
- **Turns, not observations.** See TurnCost above: 84% of cost variance comes from turn count, and observations are median 118–286 tokens. — [arXiv 2610.15093](https://arxiv.org/abs/2610.15093)
- **Claude Code docs: offloading work.**
  - Use hooks and scripts to preprocess output, for example a PreToolUse hook that tails test output to 100 lines, "reducing context from tens of thousands of tokens to hundreds".
  - Delegate verbose operations to subagents.
  - Move workflow instructions from CLAUDE.md into on-demand skills (keep CLAUDE.md under 200 lines).
  - `/clear` "costs nothing", whereas `/compact` of a large context "is itself a large request".
  - [Claude Code docs, costs](https://code.claude.com/docs/en/costs)
- **Compaction caching in Claude Code.** Claude Code's compaction reuses the parent's prefix (cache-safe forking), so warm compaction is cheap. After a TTL gap, it reprocesses the history uncached. — [Claude Code docs, prompt caching](https://code.claude.com/docs/en/prompt-caching); [Claude blog, Prompt caching is everything (Apr 2026)](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)
- **Images.** When the per-request image cap is hit, Claude Code drops a batch of old images, which reprocesses the conversation from that point. — [Claude Code docs, prompt caching](https://code.claude.com/docs/en/prompt-caching)

### Inferences
- The orchestrator makes a median of 15 Bash calls (about 1,200 each of `sed`, `grep` and `python3`) and reads `planning.md` 477 times. That is the "many small turns" pattern TurnCost identifies as the main cost driver. Replacing those reads with **one script per workflow step** that returns a compact state digest cuts turns directly. Each removed orchestrator turn saves a full cached read of a 33–91k context.
- `planning.md` and `fix-cycle.md` being re-read on most runs suggests preloading them into the agent prompt only for the phase that needs them, or having the script return just the relevant excerpt.
- Worker, verifier and reviewer returns should be capped at roughly 1–2k tokens (Anthropic's figure), with detail written to files and referenced by path.
- For interactive sessions (about 21%), the documented levers match README item 2: `/clear` between jobs, avoid accumulating screenshots (each image batch drop forces a rebuild), and skills rather than CLAUDE.md for workflow text.

### Gaps
- I found no published figures for the token saving of replacing LLM state reads with deterministic scripts specifically. This is inferred from the TurnCost turn-cost finding and the Claude Code hooks guidance.

## 5. Prompt caching strategy for agent loops

### Takeaway
The most actionable external finding for this harness is that **Claude Code gives subagents a 5-minute cache TTL by default, even on a subscription**. The main conversation gets 1 hour. The orchestrator runs as a subagent, so its waits of more than 5 minutes on background workers expire its cache. This almost certainly explains the 163 mid-run rebuilds in the README. It can be changed per agent or globally.

### Cited Findings
- **TTL buckets.**
  - On a Claude subscription within plan usage, the main conversation gets a **1-hour** TTL. "Everything else", which includes subagents, workflows, teammates, forks and compaction, gets **5 minutes**.
  - Subagents "get five minutes even on a subscription until you choose a longer one".
  - Once usage credits or an API key are in use, the main conversation also drops to 5 minutes.
  - [Claude Code docs, prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Controls (Claude Code v2.1.242+).**
  - `subagentPromptCacheTtl` setting, or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h`.
  - Per-agent `cacheTtl` in a subagent's `experimental` frontmatter (v2.1.248+). This is ignored while a subscription is drawing usage credits.
  - `ENABLE_PROMPT_CACHING_1H=1` sets both buckets.
  - Verify with `usage.cache_creation.ephemeral_1h_input_tokens`.
  - [same](https://code.claude.com/docs/en/prompt-caching)
- **API pricing.**
  - 5-minute cache writes cost 1.25x base input, and 1-hour writes cost **2x**.
  - Cache reads cost 0.1x by default but **0.05x for Opus 5.5 and Sonnet 5.5** (0.025x for Fable 5.1/5.2).
  - The table lists Opus 5 base input at $5 and Sonnet 5.5 at $2.
  - Each cache hit refreshes the TTL at no cost. The lifetime is measured from the *start* of the request.
  - Anthropic recommends the 1-hour TTL when "an agentic side-agent takes longer than 5 minutes". It also notes that "cache hits are not deducted against your rate limit".
  - [Claude API docs, prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- **What breaks the cache.** Switching models, changing effort (except on Opus 5.5, Sonnet 5.5 and Haiku 5.5 with an API key or subscription), changing the tool set, MCP connect without tool search, compaction, image eviction and Claude Code upgrades. Skills, CLAUDE.md edits, permission-mode changes and spawning subagents keep the parent cache. A skill or command with a different `model` is a model switch for that turn. — [Claude Code docs, prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **How Anthropic works.**
  - Anthropic alerts on cache hit rate and treats drops as incidents.
  - Order content static to dynamic, and pass updates through messages.
  - "Don't change models mid-session". Use a subagent with a hand-off message instead. At 100k tokens into an Opus session, a Haiku question costs more than letting Opus answer.
  - [Claude blog, Prompt caching is everything (Apr 30 2026)](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)
- **Fan-outs.** In workflow fan-outs, Claude Code holds same-prefix agents for up to 5s so they share the first agent's cache. Parallel sessions in the same directory share prefixes. — [Claude Code docs, prompt caching](https://code.claude.com/docs/en/prompt-caching)

### Inferences
- **Fix for README item 4.** Set `experimental: { cacheTtl: 1h }` in `agents/orchestrator.md` frontmatter, or set `subagentPromptCacheTtl: "1h"` in settings. This trades a 2x write rate, against 1.25x for 5 minutes, for avoiding full rebuilds after gaps of more than 5 minutes. The orchestrator has 262 gaps of more than 5 minutes across 509 runs and 19.7M rebuild-write tokens. The 1-hour TTL is likely net positive for the orchestrator. It is not worth it for short-lived workers or verifiers that never idle; apply it per agent, not globally.
- **Price assumptions.** The README assumes a 0.1x cache read. On Opus 5.5 and Sonnet 5.5 it is 0.05x, so the cache-read share of cost is overstated by about 2x. That shifts relative weight toward cache *writes* (33%) and output (25%), which makes the TTL fix and fewer rebuilds relatively more valuable. The README's Opus price ($5/$25) matches the Opus 5 list price. The listed Sonnet 5.5 base is $2, not $3.
- Because cache hits do not count against rate limits on the API, cache misses may weigh disproportionately in the subscription window. This is unconfirmed for subscription weighting.
- Orchestrator skills or commands that set a different `model` mid-run would each force a full uncached turn. Check that none do.

### Gaps
- I could not find how cache reads versus writes are weighted against the subscription's rolling 5-hour and weekly windows.
- `experimental.cacheTtl` is marked experimental. I could not confirm whether a plugin-supplied agent's frontmatter is honoured the same way as a user agent's.

## 6. Practices from other coding-agent tools

### Takeaway
Planner/editor splits reliably raise quality with a strong planner and a cheaper editor. Context condensation or masking roughly halves cost. Little rigorous public cost data exists for Cursor, Codex or Devin.

### Cited Findings
- **Aider architect/editor (Sep 2024, older).** An o1-preview architect with a cheaper editor scored 85.0% (o1-mini or DeepSeek editor), against 79.7% for o1-preview alone. Claude 3.5 Sonnet as both architect and editor scored 80.5%, against 77.4% alone. Many models scored higher paired with themselves. No cost figures; the top configurations are "slow and probably impractical for interactive use". — [Aider blog](https://aider.chat/2024/09/26/architect.html)
- **OpenHands condenser and SWE-agent observation masking.** About 2x cost reduction at equal or better solve rate. See section 4. — [OpenHands](https://openhands.dev/blog/openhands-context-condensensation-for-more-efficient-ai-agents); [arXiv 2508.21433](https://arxiv.org/abs/2508.21433)
- **Claude Code opusplan** (Opus plans, Sonnet executes), and Explore agents run on Haiku through a subagent hand-off rather than a model switch. — [Claude Code docs, advisor comparison table](https://code.claude.com/docs/en/advisor); [Claude blog](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)
- **Code as orchestration.** A Dec 2026 paper proposes multi-agent orchestration through executable scripts. Title only; not read. — [arXiv 2612.03504](https://arxiv.org/pdf/2612.03504)

### Inferences
- Every external planner/executor split puts the **stronger model on planning**. The harness's planned Sonnet orchestrator would be the reverse of Aider, opusplan and Anthropic's research system. Only the advisor pattern legitimises a cheaper driver, and only with Opus available at decision points.

### Gaps
- I found no reliable primary-source cost data for Cursor, Codex or Devin planners within the call budget.

## 7. Pacing autonomous loops against usage limits

### Takeaway
Claude Code now has native tools for this: automatic wait-and-continue after a limit reset, per-loop usage attribution in `/usage`, and documented sources of hidden idle spend. Pacing reduces how fast the window is used, not cost per milestone.

### Cited Findings
- Subscription seats use a **rolling five-hour window and a weekly window**, shared across models.
- From Claude Code v2.1.234, it can "wait and continue the interrupted task automatically after the reset". This is controlled by `autoContinueAtUsageLimit`.
- `/usage` shows attribution by skill, subagent and plugin, and from v2.1.242 per-loop rows: frequency, runs, total and per-run tokens.
- Hidden idle spend comes from scheduled tasks, background-command check-ins, goal check-ins (capped at 3), cross-session messages, and idle compaction (`idleCompaction: false` turns it off).
- [Claude Code docs, costs](https://code.claude.com/docs/en/costs)

### Inferences
- The `implement-loop` cap per window (README item 1) can be informed by the `/usage` per-loop rows instead of custom accounting. Auto-continue at reset is a native alternative to a hand-built sleep. Check that the loop does not trigger idle check-ins or idle compaction while it waits.

### Gaps
- I found no external study on optimal pacing for usage-capped agent loops. The weighting of Opus against Sonnet tokens in subscription windows is not published.
