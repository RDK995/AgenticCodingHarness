# Claude Code platform levers for reducing token spend (as of 11 Dec 2026)

Scope: platform settings, env vars and frontmatter keys that affect spend for a plugin of skills plus subagents (orchestrator Opus, workers Haiku/Sonnet/Opus, reviewer Sonnet, verifier Haiku). Context: the 11 Dec 2026 spend review (`../../README.md`). All docs were fetched on 11 Dec 2026. Version numbers are the Claude Code versions the docs give.

## 1. Prompt cache TTL: what the main session and subagents get, and how to change it

### Takeaway
On a subscription, Claude Code gives the **main conversation** a 1-hour cache by default. **Subagents get 5 minutes**, and the harness orchestrator is a subagent. That fits the review's finding of 262 gaps over 5 minutes and 163 mid-run cache rebuilds. The TTL can be set per agent (`experimental.cacheTtl: 1h` in the agent file, which plugin agents accept) or globally (`subagentPromptCacheTtl`). But a 1h write costs 2x base input against 1.25x for a 5m write. At API list prices, the review's own orchestrator numbers make switching roughly break-even or slightly worse (see Inferences). It needs measuring, not adopting blindly.

### Cited Findings
- Claude Code sorts each request into one of two TTL buckets:
  - **Main conversation**: interactive turns, `-p` runs, and Agent SDK turns.
  - **Everything else**: subagents, workflows, teammates, forks, compaction, and session titles.
  — [Prompt caching (Claude Code docs)](https://code.claude.com/docs/en/prompt-caching#which-ttl-each-request-gets)
- Default TTLs:
  - On a subscription within plan usage, the main conversation gets **1 hour**. "Everything else" gets **5 minutes**, apart from a few server-controlled helper requests that get 1 hour.
  - With usage credits past the plan limit, an API key, or a cloud provider, both buckets get 5 minutes.
  - "Subagents fall outside the main-conversation TTL bucket, so they get five minutes even on a subscription until you choose a longer one."
  — [Prompt caching](https://code.claude.com/docs/en/prompt-caching#which-ttl-each-request-gets); [Subagents and the cache](https://code.claude.com/docs/en/prompt-caching#subagents-and-the-cache)
- Once a subscription goes past its plan limit and draws on usage credits, Claude Code drops the main conversation to 5 minutes. — [Prompt caching](https://code.claude.com/docs/en/prompt-caching#which-ttl-each-request-gets)
- Controls (each takes `5m` or `1h`; all require v2.1.242+):
  - Main conversation: the `promptCacheTtl` setting or the `CLAUDE_CODE_PROMPT_CACHE_TTL` env var.
  - Everything else: the `subagentPromptCacheTtl` setting or the `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` env var.
  - Precedence, highest first: `FORCE_PROMPT_CACHING_5M=1`, then the bucket's env var, then the bucket's setting, then the subagent's `experimental.cacheTtl` frontmatter (v2.1.248+, and `1h` is ignored while the subscription is on usage credits), then `ENABLE_PROMPT_CACHING_1H=1` (both buckets), then the default.
  — [Choose the TTL yourself](https://code.claude.com/docs/en/prompt-caching#choose-the-ttl-yourself)
- `subagentPromptCacheTtl` covers subagents, workflows, and Claude Code's background and helper requests such as compaction and session titles. Scope: any settings file. Example: `{"subagentPromptCacheTtl": "1h"}`. — [settings reference](https://code.claude.com/docs/en/settings-reference#subagentpromptcachettl)
- Per-agent form: `experimental: { cacheTtl: 1h }` in the subagent's frontmatter. Claude Code reads it only from subagent files. — [Subagents frontmatter](https://code.claude.com/docs/en/sub-agents#supported-frontmatter-fields)
- **Plugin agents support "the `cacheTtl` key of `experimental`"**, along with `model`, `effort`, `maxTurns`, `autoCompactWindow`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `omitClaudeMd`, `isolation` and `color`. They ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt`. — [Plugin components](https://code.claude.com/docs/en/plugins/components#frontmatter-fields-in-plugin-agents)
- How to check which TTL applied:
  - Run `claude -p "hello" --output-format json` and look at `usage.cache_creation`. One-hour writes show as `ephemeral_1h_input_tokens` and five-minute writes as `ephemeral_5m_input_tokens`. — [Prompt caching](https://code.claude.com/docs/en/prompt-caching#choose-the-ttl-yourself)
  - Subagent transcripts (`agent-*.jsonl`) should carry the same `usage.cache_creation` split. This is an inference: the doc shows the field only for `-p` output.
- How a subagent's cache relates to the parent's:
  - "The parent's cache is unaffected. From the parent's side, the subagent's call and result append to the conversation, leaving the parent's prefix intact."
  - A subagent's own cache is separate. Its first request does not read the parent's cache.
  - A **fork** shares the parent's cache.
  - A resumed subagent "can read the cache the original run warmed".
  — [Subagents and the cache](https://code.claude.com/docs/en/prompt-caching#subagents-and-the-cache)
- API prices per million tokens (base input / 5m write / 1h write / cache read / output) — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing):

  | Model | Base input | 5m write | 1h write | Cache read | Output |
  |---|---|---|---|---|---|
  | Opus 5.5 | $4 | $5 | $8 | $0.20 (0.05x) | $20 |
  | Opus 5 | $5 | $6.25 | $10 | $0.50 | $25 |
  | Sonnet 5.5 | $2 | $2.50 | $4 | $0.10 (0.05x) | $10 |
  | Haiku 5.5, prompts ≤100k | $0.10 | $0.125 | $0.20 | $0.01 | $0.50 |
  | Haiku 5.5, prompts >100k | $0.50 | – | – | – | $2.50 |

  - Multipliers: 5m write 1.25x, 1h write 2x, cache read 0.1x on most models.
  - Break-even: a 5m write pays off "after one cache read" and a 1h write "after two cache reads".
- Aliases changed which model runs (Anthropic API):
  - `opus` → Opus 5.5 from v2.1.280.
  - `sonnet` → Sonnet 5.5 from v2.1.284.
  - `haiku` → Haiku 5.5 from v2.1.293.
  — [Model config version history](https://code.claude.com/docs/en/model-config#version-history)
- Where to see cache health:
  - `/usage` shows a `Prompt cache (main)` line (v2.1.251+) with hit %, misses, the likely cause of a miss, and warm/cold with the TTL.
  - It covers the **main conversation only, not subagents**.
  — [Costs](https://code.claude.com/docs/en/costs#prompt-cache-statistics)
- What invalidates the cache:
  - Switching model (including a skill whose `model` differs from the session's).
  - Changing effort. This does **not** invalidate the cache on Opus 5.5, Sonnet 5.5 or Haiku 5.5 with an API key or subscription.
  - Fast mode toggle; MCP or plugin changes (except plugin skills, agents and hooks); compaction; too many images; upgrading Claude Code.
  - These keep the cache: editing CLAUDE.md, invoking skills, changing permission mode, `/rewind`, and spawning a subagent.
  — [Prompt caching](https://code.claude.com/docs/en/prompt-caching#actions-that-invalidate-the-cache)
- Parallel sessions in the same directory can share cache prefixes. Sequential sessions share only if the git status snapshot taken at startup matches. — [Cache scope](https://code.claude.com/docs/en/prompt-caching#cache-scope)

### Inferences
- **The likely cause of the orchestrator's mid-run rebuilds is now explained by the docs.** `harness:orchestrator` is a subagent, so it runs on a 5-minute TTL even on a subscription. Any wait over 5 minutes for a worker or reviewer expires its cache. This answers the README's follow-up item 1. It still needs confirming on a transcript: check that the rebuild writes are `ephemeral_5m_input_tokens`.
- **Break-even estimate for `cacheTtl: 1h` on the orchestrator.** This uses the README's figures (60M write tokens, 19.7M of them mid-run rebuilds) at Opus 5.5 prices.
  - Today: 60M × $5 = $300.
  - With 1h: 40.3M non-rebuild writes × $8 = $322, plus 19.7M rebuilds turned into reads × $0.20 ≈ $4. Total ≈ $326.
  - So on API pricing the 1h TTL is **roughly a wash or slightly worse**. The extra cost on every incremental write outweighs the rebuilds it avoids.
  - It wins only if waits over 5 minutes are more common than the 14-day sample shows, or if the subscription limit doesn't charge for 1h writes at 2x. Anthropic defaulting the subscription main conversation to 1h hints that it might not, but this is unconfirmed.
  - Recommend an A/B trial: about 10 milestones with `experimental.cacheTtl: 1h` on `agents/orchestrator.md` only. Compare cache-write tokens and the 5-hour usage % per milestone.
- The README's price assumptions (Opus $5/$25, cache read 0.1x) look out of date if the harness runs Opus 5.5:
  - Opus 5.5 is $4/$20 with cache reads at 0.05x, so cache reads are half as heavy as assumed.
  - Opus:Sonnet is 2:1 (Opus 5.5 against Sonnet 5.5), not 5:3.
  - Haiku 5.5 is 40x cheaper than Opus 5.5.
  - The analysis scripts should key prices by model ID taken from the transcripts.
- A user-level `subagentPromptCacheTtl: "1h"` would also move workers, verifiers and compaction to 1h writes. For short Haiku verifier runs (median 7 turns, seconds apart) that is pure extra cost. So per-agent frontmatter is the better tool than the global setting.

### Gaps
- I found no official statement on whether the subscription usage meter charges 1h cache writes at 2x, or how it weights cache read, cache write and output.
- I found no doc that says which TTL a *plugin* agent gets when spawned from inside another subagent (nested orchestrator → worker). The docs put all non-main requests in the "everything else" bucket, so presumably 5 minutes.

## 2. How subscription usage limits weight models and token types

### Takeaway
Anthropic publishes no numeric weighting. The official help article says only that Opus costs "several times more per turn than Sonnet, and Sonnet more than Haiku". Session (5-hour) and weekly limits are shared across all models, so switching model doesn't get round them. The model-specific "Opus limit" or "Sonnet limit" messages are the exception. The best practical gauges are `/usage` (plan bars plus attribution) and the statusline's `rate_limits` fields.

### Cited Findings
- Opus "uses meaningfully more of your quota". It costs "several times more per turn than Sonnet, and Sonnet more than Haiku". Cached turns after the first are "billed at the much cheaper cache-read rate". The article gives no numeric ratios and says nothing about cache writes, output or effort. — [Models, usage, and limits in Claude Code (Help Center)](https://support.claude.com/en/articles/14552983-models-usage-and-limits-in-claude-code)
- How the limits behave:
  - "You've hit your session limit" and "You've hit your weekly limit" are seat-based windows "shared across all models", so `/model` doesn't restore access.
  - After the model-specific "You've hit your Opus limit" or "Sonnet limit", switching to another model family does let you keep working.
  — [Costs: When a developer asks about a limit](https://code.claude.com/docs/en/costs#when-a-developer-asks-about-a-limit)
- Team and Enterprise allowances reset "on a rolling five-hour window and a weekly window", shared with Claude chat and Cowork. — [Costs](https://code.claude.com/docs/en/costs#claude-for-teams-and-enterprise)
- On subscriptions, `/usage` shows:
  - plan usage bars;
  - **attribution** to skills, subagents, plugins and MCP servers as a % of the total;
  - **recommendations** for behaviours behind at least 10% of usage, with an `f` shortcut to apply them (v2.1.305+);
  - Loops rows (v2.1.242+);
  - a 24h/7d toggle, computed from local history.
  — [Costs: Plan usage breakdown](https://code.claude.com/docs/en/costs#plan-usage-breakdown)
- Statusline JSON has `rate_limits.five_hour.used_percentage`, `rate_limits.seven_day.used_percentage` and `*.resets_at` for Pro, Max and Ultra subscribers. — [Statusline](https://code.claude.com/docs/en/statusline)
- `autoContinueAtUsageLimit` (default `true`, v2.1.234+): after a usage limit stops the session, Claude Code waits and then resumes the task automatically after the reset. — [settings reference](https://code.claude.com/docs/en/settings-reference#autocontinueatusagelimit)
- Third-party reports, unverified: in May 2026 Anthropic doubled 5-hour limits for Pro, Max, Team and seat Enterprise. Weekly Claude Code limits have been 25% above the pre-May standard since 14 Sep 2026. — summarised from search results (e.g. [notokenlimit.com](https://notokenlimit.com/guides/claude-usage-limits), [voyager.so](https://voyager.so/blog/claude-usage-limits)). The Max-plan Help Center article ([11014257](https://support.claude.com/en/articles/11014257-about-claude-s-max-plan-usage)) returned 404 on 11 Dec 2026, so I could not check these against it.

### Inferences
- API list price is the best public proxy for the subscription meter. The relative Opus:Sonnet:Haiku cost (about 40:20:1 for Opus 5.5 : Sonnet 5.5 : Haiku 5.5) fits the help article's "several times" wording.
- `autoContinueAtUsageLimit: true` plus `implement-loop` means the harness resumes as soon as the window resets and drains the next window immediately. If pacing is wanted, set it to `false` (user settings) as a cheap safeguard.

### Gaps
- I found no official per-token-type weighting for subscriptions.
- The Max-plan Help Center article could not be fetched (404).

## 3. Subagent and skill frontmatter levers

### Takeaway
Every relevant control is a frontmatter key that plugin agents honour: `model`, `effort`, `maxTurns`, `autoCompactWindow`, `tools`/`disallowedTools`, `skills`, `background`, `omitClaudeMd`, and `experimental.cacheTtl`. Skills can also set `model` and `effort`. But a skill whose `model` differs from the session's model is a cache-invalidating model switch for that turn, unless it uses `context: fork`.

### Cited Findings
- Subagent fields:
  - `model`: `sonnet`, `opus`, `haiku`, `fable`, a full ID, or `inherit`.
  - `effort`: `low` to `max`. It overrides the session effort but not `CLAUDE_CODE_EFFORT_LEVEL`.
  - `maxTurns`: when reached, output is returned marked partial (v2.1.246+) and can be resumed.
  - `autoCompactWindow`: at least 100000 (v2.1.296+).
  - `omitClaudeMd: true` (v2.1.271+) starts the agent "without the user, project, and local CLAUDE.md files". Use it "for subagents that take everything they need from the delegation prompt".
  - `skills`: preloads the full skill content.
  - `background: true`.
  - `experimental.cacheTtl`.
  — [Subagents](https://code.claude.com/docs/en/sub-agents#supported-frontmatter-fields)
- Model precedence: per-invocation `model` param (alias only), then the definition's `model`, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the parent's model. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` makes the env var win. — [Subagents](https://code.claude.com/docs/en/sub-agents)
- Each subagent starts fresh with:
  - its system prompt;
  - the task;
  - CLAUDE.md (unless omitted);
  - a git status snapshot;
  - any preloaded skills.
  Subagent requests "count toward the same usage limits". — [Subagents](https://code.claude.com/docs/en/sub-agents)
- Background behaviour:
  - Custom subagents spawned from the main conversation start in the background by default.
  - Background subagents get a smaller built-in tool set.
  - `CLAUDE_CODE_FORK_SUBAGENT=0` or `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` makes Claude wait.
  - Concurrency limit is 20 (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`).
  — [Subagents](https://code.claude.com/docs/en/sub-agents)
- Forks inherit the parent's system prompt, tools, model and history, and **share its prompt cache**: "a fork costs less than a fresh subagent for tasks that need the same context". Fork mode is on by default from v2.1.302. — [Subagents: fork](https://code.claude.com/docs/en/sub-agents)
- A background subagent reporting back counts as a new turn. `UserPromptSubmit` hooks fire on "A background subagent reporting back to the session that started it". — [Hooks](https://code.claude.com/docs/en/hooks#userpromptsubmit)
- Skill frontmatter includes `model`, `effort`, `context`, `agent`, `background`, `allowed-tools` and `disallowed-tools`.
  - A skill's `effort` "applies until the end of the turn it runs in, or for the forked subagent's run with `context: fork`".
  - The combined `description` and `when_to_use` is truncated at 1,536 chars in the listing.
  — [claude-directory frontmatter table](https://code.claude.com/docs/en/claude-directory#frontmatter-fields-by-file); [Model config](https://code.claude.com/docs/en/model-config); [Skills](https://code.claude.com/docs/en/skills#frontmatter-reference)
- When a skill's `model` applies and differs from the session's, "that turn is a model switch. The next request reads the entire conversation history with no cache hits". With `context: fork` the model goes to a subagent with its own cache instead. — [Prompt caching](https://code.claude.com/docs/en/prompt-caching#skills-and-commands-that-set-a-model)
- Waiting:
  - While fork mode is on, Claude "can't wait for a subagent" other than web-fetch in interactive sessions.
  - Results arrive "as a completion notification in a later turn".
  — [Subagents](https://code.claude.com/docs/en/sub-agents)

### Inferences
- **`omitClaudeMd: true`** suits harness worker, verifier, navigator and reviewer agents, which take everything from a task packet. It saves the CLAUDE.md tokens (user plus project) on every turn of every subagent run. The project CLAUDE.md for harness-in-dev is long, and the FootballGame one may be too. Risk: losing any project rule the packet assumes is loaded.
- **`maxTurns`** caps runaway retries. It suits workers and verifiers, where p90 turns are known.
- A background orchestrator wakes on every completion notification and pays a full-context turn each time. Batching several workers before acting (fewer wake-ups) cuts turns. The TTL problem in section 1 is the same gap seen from the other side.

### Gaps
- No doc quantifies the token cost of the smaller background tool set, or whether nested subagents (the orchestrator spawning workers) are background by default.

## 4. Effort and extended thinking

### Takeaway
Opus 5.5, Sonnet 5.5 and Haiku 5.5 **default to `medium`** effort and always think; thinking can't be turned off on them. Effort can be set per agent (`effort:` frontmatter), per skill, per model in settings, or forced by env var. Anthropic says Opus 5.5 at `medium` matches or beats Opus 5 at `high`. On the 5.5 models, changing effort no longer breaks the cache.

### Cited Findings
- Defaults: "Fable 5.2, Opus 5.5, Sonnet 5.5, and Haiku 5.5 default to `medium`, and Opus 4.7 defaults to `xhigh`. Other models … default to `high`." — [Model config](https://code.claude.com/docs/en/model-config)
- Resolution order: `CLAUDE_CODE_EFFORT_LEVEL`, then the session pick (`/effort`), then `--effort`, then settings (`modelSettings` per model, or `effortLevel`), then the model default. The managed `maxEffortLevel` caps it. A top-level `effortLevel` in *user* settings is ignored for Opus, Sonnet and Haiku 5.5; use per-model `modelSettings` instead. — [Model config](https://code.claude.com/docs/en/model-config)
- How thinking is billed:
  - "Thinking tokens are billed as output tokens, and the default budget can be tens of thousands of tokens per request."
  - "You can't turn off thinking on Opus 5.5, Sonnet 5.5, Haiku 5.5, or the Fable models."
  - `MAX_THINKING_TOKENS` applies only to fixed-budget models; "Adaptive-reasoning models ignore nonzero budgets".
  — [Costs](https://code.claude.com/docs/en/costs#adjust-extended-thinking)
- "In Anthropic's testing, Opus 5.5 at `medium` matches or exceeds Opus 5 at `high` on coding and knowledge-work evaluations." `max` "is prone to overthinking". — [Model config](https://code.claude.com/docs/en/model-config)
- `/usage` recommendations can include rows like "Switch from max to high effort · /effort high". — [Costs](https://code.claude.com/docs/en/costs#apply-recommendations-with-the-fix-shortcut)
- Changing effort keeps the cache on Opus, Sonnet and Haiku 5.5 with an API key or subscription. On other models it invalidates the cache. — [Prompt caching](https://code.claude.com/docs/en/prompt-caching#changing-effort-level)

### Inferences
- Output is 25% of spend and includes thinking. Explicit levels would be: `effort: low` on verifier and navigator (mechanical work), and `effort: medium` held explicitly on the orchestrator. That stops a user-level `xhigh` or `max` from leaking in. Pinning `CLAUDE_CODE_EFFORT_LEVEL` would override all agent frontmatter, so avoid it.
- First check whether the owner's user settings or `/effort` raised the session effort above `medium`. Subagent `effort:` overrides the session level, but agents without the key inherit the session level.

### Gaps
- No published figure for output-token savings per effort step.

## 5. Auto-compact, context warnings, statusline, hooks, /clear and /compact

### Takeaway
Native-1M models (Opus 5.5, Sonnet 5.5, Haiku 5.5) compact "near 400K" by default (`auto`, about 367k). That is how interactive sessions reach 200k–540k. Levers:
- lower the window with `autoCompactWindow`, `/autocompact`, or `CLAUDE_CODE_AUTO_COMPACT_WINDOW`;
- set a per-agent `autoCompactWindow`;
- show context % in the statusline;
- add hooks on `SessionStart` (resume) and `UserPromptSubmit`.
`/clear` costs nothing. `/compact` is cheap only while the cache is warm.

### Cited Findings
- Compaction thresholds:
  - "Current models with a native 1M window compact near 400K tokens by default" (Fable, Sonnet 5+, Haiku 5.5, Opus 4.7+). "On `auto` at 400K, compaction runs at about 367K tokens."
  - Sessions resumed past 400k use 1M until they compact.
  - Versions before v2.1.334 use 1M.
  — [Model config: Compaction near 400K](https://code.claude.com/docs/en/model-config#compaction-near-400k-on-a-1m-model)
- Setting the window:
  - `/autocompact 200k` saves per model in `modelSettings`.
  - `autoCompactWindow` (settings, all models), `--autocompact` (one launch), and `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (env, takes precedence) set it more broadly.
  - The minimum is 100k.
  — [Model config: Set the auto-compact window](https://code.claude.com/docs/en/model-config#set-the-auto-compact-window)
- `CLAUDE_CODE_DISABLE_1M_CONTEXT=1` holds 1M-native models to a 200K window, so they compact at 200K. — [Model config](https://code.claude.com/docs/en/model-config#turn-off-1m-context)
- `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` sets the trigger as a percentage of the window and applies to main and subagents. — [Env vars](https://code.claude.com/docs/en/env-vars)
- Idle compaction (`idleCompaction`, default `true`, v2.1.290+) compacts a 1h-TTL conversation after about an hour idle once it is at least 200k (`CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS`). It runs "before the prompt cache expired", so the summary reads from the cache. — [settings reference](https://code.claude.com/docs/en/settings-reference#idlecompaction)
- Cost of compaction versus clearing:
  - `/compact` sends a separate summarisation request. Warm cache: "costs a fraction". After a break longer than the TTL it "reprocesses that history as uncached input".
  - "When you want a fresh start instead of continuity, `/clear` costs nothing."
  - `/rewind` returns to an already-cached prefix.
  — [Prompt caching: Compacting](https://code.claude.com/docs/en/prompt-caching#compacting-the-conversation); [Costs](https://code.claude.com/docs/en/costs#why-usage-climbs-in-a-long-session)
- `/usage` session totals reset on `/clear` (v2.1.211+). — [Costs](https://code.claude.com/docs/en/costs)
- Statusline fields:
  - `context_window.used_percentage` is a % of the **auto-compact window** since v2.1.336. Before that it was a % of the full window.
  - Also available: `total_input_tokens`, `context_window_size`, `exceeds_200k_tokens`, `cost.total_cost_usd`, `prompt_cache.{warm,ttl,expires_at,hit_ratio,misses}`, and `rate_limits.five_hour/seven_day`.
  — [Statusline](https://code.claude.com/docs/en/statusline)
- Hooks:
  - `SessionStart` matchers: `startup`, `resume`, `clear`, `compact`, `fork`.
  - `UserPromptSubmit` can add context or block a prompt. It also fires when a background subagent reports back.
  - `PreCompact` (`manual` or `auto`) can block compaction with exit 2.
  — [Hooks](https://code.claude.com/docs/en/hooks)
- Other causes of background spend: session recap, idle compaction, prompt suggestions (mostly cache reads), background command check-ins, goal check-ins (`CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` turns them off), `/loop` scheduled tasks, and cross-session messages (`crossSessionInbound: hold`). — [Costs: Why usage climbs](https://code.claude.com/docs/en/costs#why-usage-climbs-in-a-long-session)

### Inferences
- `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200000`, or `autoCompactWindow: 200000` in user settings, would have capped the 12 sessions at 210k–540k near 183k (auto at 400k triggers at about 92% of the window, so 200k would trigger near 183k). Caveat: each compaction is itself an Opus request, and compaction loses detail. `/clear` at job boundaries is cheaper and cleaner.
- A per-agent `autoCompactWindow: 100000`–`150000` on the orchestrator would stop long continuation runs creeping up. It is mostly moot, since the median peak is 91k.
- Warning hook design: a `UserPromptSubmit` command hook can read the session's token count and warn or block above about 150k. It gets the count by parsing the last assistant `usage` in the transcript file; hooks receive a transcript path in their JSON input, which is my understanding of the common hook input and not re-verified here. A `SessionStart` hook with matcher `resume` can warn when the resumed transcript is large. Simpler still: a statusline that turns red when `total_input_tokens > 150000` and shows `rate_limits.five_hour.used_percentage`.

### Gaps
- No doc found for a built-in "context over N tokens" warning threshold beyond the auto-compact notices.

## 6. Context editing, tool-result clearing and memory

### Takeaway
Claude Code does clear old tool results from context itself, and counts the rebuild that follows as an "expected rebuild". But I found no documented user setting to turn this on or tune it. Memory features (auto memory, subagent `memory:` scope) add context rather than remove it.

### Cited Findings
- The `/usage` cache line counts "expected rebuilds" when Claude Code "has itself just rewritten the conversation, by compaction or by clearing old tool results from context". — [Costs](https://code.claude.com/docs/en/costs#prompt-cache-statistics); [Statusline prompt_cache fields](https://code.claude.com/docs/en/statusline#prompt-cache-fields)
- Images and PDFs:
  - When a request would pass the per-request image limit or the total size cap, "Claude Code removes a batch of the oldest images and PDFs".
  - Each batch removal causes one cache-rebuilding turn. Until then, screenshots stay in context and are re-read every turn.
  — [Prompt caching: Accumulating many images](https://code.claude.com/docs/en/prompt-caching#accumulating-many-images)
- After compaction: CLAUDE.md and auto memory reload; up to 5 recently edited files return; invoked skill bodies return up to per-skill and total caps (the start of the file is kept). — [Context window](https://code.claude.com/docs/en/context-window#what-survives-compaction)
- Subagent `memory: user|project|local` "Enables cross-session learning". — [Subagents](https://code.claude.com/docs/en/sub-agents)

### Inferences
- The README counted 316 screenshot Reads in interactive sessions. Each stays in context, re-read at the cache rate on every later turn, until a batch eviction (one rebuild) or `/clear`. Delegating screenshot inspection to a subagent (Haiku or Sonnet), or downscaling before Read, keeps images out of the long-lived Opus context.

### Gaps
- Whether the API's context-editing feature (tool-result clearing) is exposed as a Claude Code setting. None was found in the env-var, settings or search results checked.

## 7. Tool output limits and file reads

### Takeaway
Bash output inline is 30k chars by default. Over that, Claude gets a file path plus a 2k preview. MCP output is capped at 25k tokens; file reads at 25k tokens. Lowering the Bash limit and filtering output with a PreToolUse hook shrinks what enters the Opus orchestrator's context.

### Cited Findings
- Bash output:
  - `bashOutputMaxChars` (v2.1.261+, clamped to 4,000–128,000) or `BASH_MAX_OUTPUT_LENGTH` (default 30,000). The setting wins over the env var.
  - Successful output over the limit is saved to a file, and Claude gets "a preview of up to 2,000 characters".
  - Failures get about 10k chars inline as a head-and-tail excerpt.
  — [settings reference](https://code.claude.com/docs/en/settings-reference#bashoutputmaxchars); [Tools reference: Output limits](https://code.claude.com/docs/en/tools-reference#output-limits)
- MCP output: `MAX_MCP_OUTPUT_TOKENS` (default 25,000). A warning appears in the transcript viewer above 10k. Text over 50,000 chars is saved to a file regardless. — [MCP](https://code.claude.com/docs/en/mcp#mcp-output-limits-and-warnings)
- File reads: `CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS` (default 25,000). — [Env vars](https://code.claude.com/docs/en/env-vars)
- Output tokens: `CLAUDE_CODE_MAX_OUTPUT_TOKENS` caps the output tokens per request. — [Env vars](https://code.claude.com/docs/en/env-vars)
- The official example is a PreToolUse hook that rewrites test commands to `| tail -n 100` through `updatedInput`. "Instead of Claude reading a 10,000-line log file … a hook can grep for ERROR". — [Costs: Offload processing to hooks](https://code.claude.com/docs/en/costs#offload-processing-to-hooks-and-skills)
- MCP tool definitions are deferred by default (tool search). CLI tools are "more context-efficient than MCP servers". — [Costs](https://code.claude.com/docs/en/costs#reduce-mcp-server-overhead)

### Inferences
- The orchestrator's Bash use is mostly state reads: `sed` 9.7M chars, plus `grep`, `cat` and `python3`. A plugin-level PreToolUse hook can't target a single agent, because agent-file `hooks` are ignored for plugin agents. A plugin hook in `hooks/hooks.json` could still trim known noisy commands. Lowering `bashOutputMaxChars` to about 8,000–10,000 in project settings is a blunt cap. Risk: the orchestrator then has to read the overflow file anyway.

## 8. Measurement tooling

### Takeaway
`/usage` (plan bars, attribution by skill, subagent and plugin, cache line), the statusline JSON, and OpenTelemetry (`claude_code.token.usage` by `agent.name`, `skill.name`, `plugin.name` and token `type`) are enough to measure before and after any change, alongside the existing `scripts/`.

### Cited Findings
- `/usage` on a subscription shows attribution to "skills, subagents, plugins, and individual MCP servers" as percentages, plus recommendations, with 24h/7d views. The session block shows tokens per model split into input, output, cache read and cache write. — [Costs](https://code.claude.com/docs/en/costs#track-your-costs)
- OTel: `CLAUDE_CODE_ENABLE_TELEMETRY=1` (shell, user or managed settings). The `claude_code.token.usage` metric can be broken down by token `type` (`input`, `output`, `cacheRead`, `cacheCreation`), model, `skill.name`, `plugin.name` and `agent.name`. Input excludes cache tokens. — [Monitoring usage](https://code.claude.com/docs/en/monitoring-usage#usage-monitoring); [Env vars](https://code.claude.com/docs/en/env-vars)
- `/insights` writes an HTML report on usage patterns to `~/.claude/usage-data/report.html`. It uses tokens itself. — [Costs](https://code.claude.com/docs/en/costs#analyze-your-usage-patterns)
- `/context` gives a live breakdown by category. — [Context window](https://code.claude.com/docs/en/context-window#check-your-own-session)

### Inferences
- For the TTL experiment, compare `ephemeral_1h_input_tokens` against `ephemeral_5m_input_tokens` in subagent transcript `usage.cache_creation`, and the `rate_limits.five_hour.used_percentage` delta per milestone. Use `/usage` attribution by plugin and subagent as a cross-check that needs no scripts.

### Gaps
- `/usage` figures are local-machine only. Usage from claude.ai or other devices is not included.

## Summary table of levers

| Lever | How to set | Targets | Caveat |
|---|---|---|---|
| Orchestrator cache TTL 1h | `experimental:\n  cacheTtl: 1h` in `agents/orchestrator.md` (v2.1.248+) | mid-run rebuilds (19.7M writes) | 1h writes cost 2x and roughly break even on the review's numbers; A/B test it; ignored while on usage credits |
| Global subagent TTL | `subagentPromptCacheTtl: "1h"` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` | all subagents | penalises short Haiku runs |
| Lower effort on mechanical agents | `effort: low` in verifier, navigator and as-built frontmatter | thinking/output tokens | quality risk is small for mechanical work |
| Skip CLAUDE.md in packet-driven agents | `omitClaudeMd: true` (v2.1.271+) | per-turn input on every subagent | loses project rules the packet doesn't restate |
| Turn caps | `maxTurns: N` | runaway workers and retries | partial output needs resuming |
| Smaller compaction window | `autoCompactWindow: 200000` / `CLAUDE_CODE_AUTO_COMPACT_WINDOW` / per-agent `autoCompactWindow` | 200k–540k interactive sessions | compaction is an Opus request; detail lost |
| Context % and limit display | statusline on `context_window.*`, `rate_limits.five_hour.used_percentage` | habit of using `/clear` | none |
| Resume or size guard | `SessionStart` (`resume`) / `UserPromptSubmit` hook | resuming huge sessions | a hook timeout stalls prompts |
| Bash output cap and filter | `bashOutputMaxChars`; PreToolUse `updatedInput` hook | orchestrator state-read noise | overflow means an extra file read |
| Stop auto-resume at limit | `autoContinueAtUsageLimit: false` (user settings) | loop draining the next window | manual restart needed |
| Avoid model switches mid-session | don't set a skill `model` unless it uses `context: fork` | cache invalidation | none |
| Downstream model choice | `model: haiku` (Haiku 5.5 at $0.10/$0.50) and `sonnet` (Sonnet 5.5 at $2/$10) | Opus share (75%) | quality trade-off; see review |
