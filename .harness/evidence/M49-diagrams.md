# M49 diagrams: trace and render record (M49-AC3, FR104, AC44)

Sources read at commit `feac6626526a545c411307174e41fac845eb40d0` (no skill or agent file is changed since). README line numbers are those of the README as left by M49-T2.

Totals: 19 boxes (journey 11, build step 8), 28 arrows (journey 17, build step 11). 70 rows, counting claims inside labels and the sentences around the build diagram: 70 supported, 0 unsupported.

## Wording changed, and why

| Where | Before | After | Why |
|---|---|---|---|
| Journey, roast to design | `screen changes` | `screen changes, no design yet` | Roast offers design only when no agreed design covers the screen. |
| Journey, hand to BLOCKED and loop to BLOCKED | no label | `stuck` | Without a condition the arrow read as a normal next step. |
| Journey, hand to DONE and loop to DONE | no label | `last one passes` | "All milestones DONE" is reached only when every milestone has passed. |
| Sentence under the build diagram | `fixes only to the harness's own records, which need no new review` | `fixes only to the harness's own records after every criterion has passed, which need no new review` | The skill skips the new review only if the original per-criterion rows were all PASS. |

## Trace

| # | README line | Box or arrow (quoted) | Source file:line | What the source says | Result |
|---|---|---|---|---|---|
| 1 | 64 | box idea: “idea["Your rough idea"]” | `skills/roast-requirements/SKILL.md:6` | “Turn the user's rough input into agreed, implementation-ready requirements” | supported |
| 2 | 64 | box roast: “roast["Roast:” | `skills/roast-requirements/SKILL.md:3` | “description: Converts rough, ambiguous requirements into agreed, implementation-ready requirements” | supported |
| 3 | 64 | claim: “You answer questions” | `skills/roast-requirements/SKILL.md:38` | “Ask with the multiple-choice question tool (AskUserQuestion)” | supported |
| 4 | 64 | claim: “and agree the result” | `skills/roast-requirements/SKILL.md:62-63` | “Require explicit agreement before treating requirements as complete.” | supported |
| 5 | 64 | arrow idea>roast: “idea["Your rough idea"] --> roast” | `skills/roast-requirements/SKILL.md:3` | “Use when the user gives a rough feature/bug description and wants it turned into requirements” | supported |
| 6 | 65 | arrow roast>design: “roast -->\|"screen changes,<br/>no design yet"\| design” | `skills/roast-requirements/SKILL.md:68-69` | “If a requirement changes how a screen looks and no agreed design covers it, offer the owner the design skill” | supported |
| 7 | 65 | claim: “screen changes,<br/>no design yet” | `skills/roast-requirements/SKILL.md:68` | “If a requirement changes how a screen looks and no agreed design covers it” | supported |
| 8 | 65 | box design: “design["optional: design” | `skills/design/SKILL.md:3` | “Draws three options (A, B, C) for a screen or change” | supported |
| 9 | 65 | claim: “optional: design” | `skills/roast-requirements/SKILL.md:72-73` | “If the owner declines, continue roasting unchanged.” | supported |
| 10 | 65 | claim: “You pick a look” | `skills/design/SKILL.md:3` | “revises them with the owner, from typed feedback, until one is picked.” | supported |
| 11 | 66 | arrow design>roast: “design --> roast” | `skills/design/SKILL.md:77`; `skills/design/SKILL.md:78` | “hand the record back to that roast, which writes it”; “pass the record through the roast-requirements process” | supported |
| 12 | 67 | box arch: “arch["optional: architect” | `skills/architect/SKILL.md:3` | “Turns agreed requirements into an agreed architecture for a new project” | supported |
| 13 | 67 | claim: “(new project)” | `skills/architect/SKILL.md:15` | “For a **new** project, where the architecture must be *decided*.” | supported |
| 14 | 67 | claim: “optional: architect” | `skills/implement/SKILL.md:45` | “proceed normally — architecture is optional” | supported |
| 15 | 67 | claim: “You agree it” | `skills/architect/SKILL.md:97` | “Require explicit agreement.” | supported |
| 16 | 67 | arrow roast>arch: “roast --> arch” | `skills/architect/SKILL.md:3` | “Use after roast-requirements and before implement” | supported |
| 17 | 68 | box scope: “scope["optional: scope-mvp” | `skills/scope-mvp/SKILL.md:3` | “Carves an agreed full-scope requirements document and architecture down to the smallest implementation” | supported |
| 18 | 68 | claim: “optional: scope-mvp” | `skills/scope-mvp/SKILL.md:3` | “when the full scope is larger than the first thing worth having.” | supported |
| 19 | 68 | claim: “You agree the cut” | `skills/scope-mvp/SKILL.md:243` | “Present the carve in full and require explicit agreement.” | supported |
| 20 | 68 | arrow roast>scope: “roast --> scope” | `skills/scope-mvp/SKILL.md:3` | “Use after roast-requirements (and architect)” | supported |
| 21 | 69 | box plan: “plan["Plan into milestones” | `skills/plan/SKILL.md:3` | “turns agreed requirements into milestones” | supported |
| 22 | 69 | claim: “You answer its questions” | `skills/plan/SKILL.md:3`; `skills/plan/SKILL.md:104` | “asks the per-batch full-browser-suite question”; “show the owner the suggested split before anything is created” | supported |
| 23 | 69 | arrow roast>plan: “roast --> plan” | `skills/roast-requirements/SKILL.md:125-126` | “the next step is to run `/harness:plan`” | supported |
| 24 | 70 | arrow arch>scope: “arch --> scope” | `skills/scope-mvp/SKILL.md:3` | “Use after roast-requirements (and architect)” | supported |
| 25 | 71 | arrow arch>plan: “arch --> plan” | `skills/plan/SKILL.md:26`; `skills/plan/SKILL.md:29` | “Read .harness/architecture.md”; “STOP — the architecture is still DRAFT” | supported |
| 26 | 72 | arrow scope>plan: “scope --> plan” | `skills/scope-mvp/SKILL.md:3`; `skills/implement/SKILL.md:67` | “Writes the MVP to .harness/requirements.md and .harness/architecture.md”; “STOP — tell the owner in one plain line to run /harness:plan first.” | supported |
| 27 | 73 | box hand: “hand["Build by hand:” | `skills/implement/SKILL.md:3` | “Use when the user asks to implement, build, or continue work” | supported |
| 28 | 73 | claim: “You run implement” | `skills/plan/SKILL.md:166` | “After the planning boundary or the final report, it is `/harness:implement`.” | supported |
| 29 | 73 | arrow plan>hand: “plan --> hand” | `skills/plan/SKILL.md:166` | “tell the owner to run `/clear` before the next step (`/harness:implement`)” | supported |
| 30 | 74 | box loop: “loop["optional: background loop” | `skills/implement-loop/SKILL.md:3` | “the unattended background loop that runs /harness:implement milestone after milestone” | supported |
| 31 | 74 | claim: “optional: background loop” | `skills/implement-loop/SKILL.md:3` | “Use when the user wants the harness to keep implementing in the background” | supported |
| 32 | 74 | claim: “You start it” | `skills/implement-loop/SKILL.md:9` | “User asks to start the loop: `start`” | supported |
| 33 | 74 | arrow plan>loop: “plan --> loop” | `skills/implement-loop/SKILL.md:36-37` | “`start` refuses until every agreed requirement has a milestone.” | supported |
| 34 | 75 | arrow hand>hand: “hand -->\|"more milestones"\| hand” | `skills/implement/SKILL.md:275-276` | “tell the user to /clear and re-invoke this skill for the next milestone.” | supported |
| 35 | 76 | box blocked: “blocked["BLOCKED: it stops.” | `skills/implement/SKILL.md:140` | “STOP — report the escalation contract to the human” | supported |
| 36 | 76 | claim: “You make a decision” | `agents/orchestrator.md:715`; `agents/orchestrator.md:719` | “Recommended decision:”; “return control to the human.” | supported |
| 37 | 76 | arrow hand>blocked: “hand -->\|"stuck"\| blocked” | `skills/implement/SKILL.md:96` | “STOP — report the milestone's escalation contract to the human” | supported |
| 38 | 76 | claim: “"stuck"” | `skills/implement/SKILL.md:273` | “or needs a human planning decision” | supported |
| 39 | 77 | arrow loop>blocked: “loop -->\|"stuck"\| blocked” | `skills/implement-loop/SKILL.md:33`; `skills/implement/SKILL.md:96` | “The driver runs it for each milestone.”; “STOP — report the milestone's escalation contract to the human” | supported |
| 40 | 78 | box done: “done["All milestones DONE"]” | `skills/implement/SKILL.md:86` | “IF none exists (all DONE):” | supported |
| 41 | 78 | arrow hand>done: “hand -->\|"last one passes"\| done” | `skills/implement/SKILL.md:90-91` | “every milestone is DONE, every criterion passed” | supported |
| 42 | 78 | claim: “last one passes” | `skills/implement/SKILL.md:91` | “Report completed milestone ids” | supported |
| 43 | 79 | arrow loop>done: “loop -->\|"last one passes"\| done” | `skills/implement-loop/SKILL.md:3`; `skills/implement/SKILL.md:90-91` | “runs /harness:implement milestone after milestone”; “every milestone is DONE, every criterion passed” | supported |
| 44 | 80 | box merge: “merge["You review and merge"]” | `skills/implement/SKILL.md:410-411` | “integrating a milestone is the human's decision and may go through a pull request, a review” | supported |
| 45 | 80 | arrow done>merge: “done --> merge” | `agents/orchestrator.md:572-573` | “**Never merge the milestone branch, rebase it, or delete it.** Integrating it is a human decision” | supported |
| 46 | 121 | sentence: “This is one milestone inside `/harness:implement`.” | `skills/implement/SKILL.md:7` | “one milestone at a time, and one phase of a milestone per invocation” | supported |
| 47 | 125 | box split: “split["orchestrator splits” | `agents/orchestrator.md:6` | “breaks work into tasks and routes every one of them to a worker by tier” | supported |
| 48 | 125 | box work: “work["worker does one task"]” | `agents/worker.md:10` | “You implement exactly one bounded task packet handed to you by the orchestrator.” | supported |
| 49 | 125 | arrow split>work: “--> work["worker does one task"]” | `agents/orchestrator.md:56` | “break it into tasks → route every task by tier” | supported |
| 50 | 126 | box check: “check{"verifier checks it"}” | `agents/verifier.md:3` | “Independently re-runs the validation for one already-implemented task” | supported |
| 51 | 126 | arrow work>check: “work --> check” | `agents/verifier.md:3` | “Invoke after a worker returns, before its result is recorded.” | supported |
| 52 | 127 | arrow check>work: “check -->\|"fails: retry, stronger<br/>model if needed"\| work” | `agents/orchestrator.md:504`; `agents/orchestrator.md:418` | “Any of those failing means the attempt failed, and the ladder climbs.”; “Every attempt is a *new* invocation” | supported |
| 53 | 127 | claim: “stronger<br/>model if needed” | `agents/orchestrator.md:453` | “Escalation is a **model override on the same `worker` agent**” | supported |
| 54 | 128 | box blocked: “blocked["BLOCKED:<br/>your decision"]” | `agents/orchestrator.md:443`; `agents/orchestrator.md:445-446` | “follow the Human Escalation Contract below.”; “All three are human decisions.” | supported |
| 55 | 128 | arrow check>blocked: “check -->\|"retries run out"\| blocked” | `agents/orchestrator.md:442` | “**When the ladder is exhausted, the task is blocked.**” | supported |
| 56 | 129 | box commit: “commit["orchestrator commits the task"]” | `agents/orchestrator.md:547-548` | “**After each accepted task — and only once you have judged the verifier's evidence — commit.**” | supported |
| 57 | 129 | arrow check>commit: “check -->\|"passes"\| commit” | `agents/orchestrator.md:419-420` | “accept the result only if the worker returns PASS **and** an independent check confirms it.” | supported |
| 58 | 130 | arrow commit>work: “commit -->\|"next task"\| work” | `agents/orchestrator.md:56-57` | “route every task by tier → validate each result independently → commit each accepted task” | supported |
| 59 | 131 | box review: “review{"fresh reviewer"}” | `skills/implement/SKILL.md:142`; `agents/reviewer.md:10` | “invoke a FRESH harness:reviewer”; “You review someone else” | supported |
| 60 | 131 | arrow commit>review: “commit -->\|"all tasks done"\| review” | `agents/orchestrator.md:57-58`; `skills/implement/SKILL.md:131` | “commit each accepted task → record validation commands and artifacts → set `REVIEW` and return.”; “WHILE its Status is REVIEW:” | supported |
| 61 | 132 | box fix: “fix["fix cycle: orchestrator,” | `skills/implement/SKILL.md:250` | “invoke a FRESH harness:orchestrator for ONE fix cycle” | supported |
| 62 | 132 | claim: “worker, verifier” | `agents/orchestrator.md:365`; `skills/implement/references/fix-cycle.md:61` | “validation for that task through the worker and verifier”; “Findings are **routed like any other task**” | supported |
| 63 | 132 | arrow review>fix: “review -->\|"changes needed"\| fix” | `skills/implement/SKILL.md:230`; `skills/implement/SKILL.md:249` | “IF it returns CHANGES REQUIRED:”; “IF Scope is SUBSTANTIVE:” | supported |
| 64 | 133 | arrow fix>review: “fix --> review” | `skills/implement/references/fix-cycle.md:116` | “findings were fixed and validated; the work needs a fresh review” | supported |
| 65 | 134 | arrow review>blocked: “review -->\|"still failing after<br/>2 fix cycles"\| blocked” | `skills/implement/references/fix-cycle.md:142-143` | “BLOCKER or IMPORTANT findings remain after 2 cycles, set the milestone to `BLOCKED`” | supported |
| 66 | 135 | box done: “done["DONE<br/>” | `skills/implement/SKILL.md:370` | “Set the milestone to `DONE` in both state views.” | supported |
| 67 | 135 | claim: “as-built draws it if there<br/>is an agreed architecture” | `skills/implement/SKILL.md:364`; `skills/implement/SKILL.md:40-41`; `agents/as-built.md:24` | “If `.harness/architecture.md` exists, invoke `harness:as-built`”; “IF present AND Status != AGREED: STOP”; “## RECORD one milestone” | supported |
| 68 | 135 | arrow review>done: “review -->\|"PASS"\| done” | `skills/implement/SKILL.md:200-201` | “IF it returns PASS: apply the completion gate yourself” | supported |
| 69 | 138 | sentence: “fixes only to the harness's own records after every criterion has passed” | `agents/reviewer.md:399-400`; `skills/implement/SKILL.md:242` | “`RECORD_ONLY` is allowed only when every blocking finding concerns files under `.harness/`”; “per-criterion rows were all PASS” | supported |
| 70 | 138 | sentence: “which need no new review” | `skills/implement/SKILL.md:244-245` | “Do not invoke a worker, orchestrator, reviewer” | supported |

## Render

Renderer: `@mermaid-js/mermaid-cli`, version `12.2.0` as printed by `mmdc --version`. Run from the scratch folder `/tmp/m49-diagrams.0STpgU` (outside the project), with the npm cache inside it and the installed Google Chrome as the browser. Nothing was added to the project.

Commands:

```
python3 extract.py /Users/ryankenny/Tools/harness-in-dev/README.md
echo '{"executablePath":"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}' > puppeteer.json
printf 'flowchart TD\n  a["open --> b\n' > broken.mmd
export npm_config_cache="$PWD/npm-cache" PUPPETEER_SKIP_DOWNLOAD=1
npx --yes -p @mermaid-js/mermaid-cli mmdc --version
# for n in journey build-step broken:
npx --yes -p @mermaid-js/mermaid-cli mmdc -p puppeteer.json -s 2 -b white -i $n.mmd -o $n.png
```

`extract.py`:

```python
import re,sys
from pathlib import Path
t=Path(sys.argv[1]).read_text()
for head,name in [('## The whole journey','journey'),('## Inside one build step','build-step')]:
    sec=re.search(rf'^{head}\n(.*?)(?=^## )',t,re.M|re.S).group(1)
    [b]=re.findall(r'^```mermaid\n(.*?)^```$',sec,re.M|re.S)
    Path(name+'.mmd').write_text(b)
```

| Run | Exit status |
|---|---|
| `mmdc --version` | 0 |
| journey | 0 |
| build-step | 0 |
| broken (deliberately bad) | 1 |

The broken diagram failed with `Error: Parse error on line 4:` and wrote no image, so exit status 0 means a real render.

| File | SHA-256 |
|---|---|
| `journey.mmd` (extracted block) | `ed077e3be8685682968aaaccf84e14af07e289226392db0f50b1c1700ab99816` |
| `build-step.mmd` (extracted block) | `8f72a8505c011b47654f077f79a534a6f5b2bcc6c758adab521c25bfe5e5507a` |
| `.harness/evidence/M49-journey.png` (140577 bytes) | `1ff30cf88c6a565dacc7edacd7ec6968fca37fac6c0688c6db3839f804337b53` |
| `.harness/evidence/M49-build-step.png` (120132 bytes) | `1de942b8b4882aac2271e3b7966a038bddac918a23ff49a54e1dd51ae5a2d7eb` |

## What the images show

Both were opened and looked at. No error picture, nothing cut off, and every label is readable.

- Journey: the idea leads to roast; design branches off and returns to roast; architect and scope-mvp sit between roast and plan, each marked optional; plan forks into build by hand and the background loop; each has a "stuck" arrow to BLOCKED and a "last one passes" arrow to "All milestones DONE", which leads to "You review and merge". "more milestones" loops on build by hand. One "stuck" line hops over one "last one passes" line, and the two stay distinct. Labels wrap onto several lines; "scope-mvp" breaks after the hyphen.
- Build step: split, worker, verifier; the retry arrow goes back up to the worker, "retries run out" goes to BLOCKED, "passes" to the commit; "next task" returns to the worker; "all tasks done" goes to the fresh reviewer; "changes needed" to the fix cycle and back; "still failing after 2 fix cycles" to BLOCKED; "PASS" to DONE.

## Check

Run from the project root (`python3 check.py`).

```python
import hashlib, re
from pathlib import Path
doc = Path('.harness/evidence/M49-diagrams.md').read_text()
readme = Path('README.md').read_text().split('\n')
table = doc.split('\n## Trace\n')[1].split('\n## ')[0]
rows = [l for l in table.split('\n') if re.match(r'\| \d+ \|', l)]
bad, quotes, covered = [], 0, set()
J, B = readme.index('## The whole journey'), readme.index('## Inside one build step')
numbers = []
for r in rows:
    n, line, part, src, says, result = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', r)[1:-1]]
    numbers.append(int(n))
    kind, quoted = re.match(r'(.*?): “(.*)”$', part).groups()
    if quoted not in readme[int(line) - 1]:
        bad.append(f'#{n}: not at README line {line}')
    section = 'journey' if J < int(line) - 1 < B else 'build'
    covered.add((section, kind))
    locs = re.findall(r'`([^`]+?\.md):(\d+)(?:-(\d+))?`', src)
    found = re.findall(r'“(.*?)”', says)
    if not locs or len(locs) != len(found):
        bad.append(f'#{n}: {len(locs)} sources but {len(found)} quotes')
    if not any(f.startswith(('skills/', 'agents/')) for f, a, b in locs):
        bad.append(f'#{n}: no skill or agent file')
    for (f, a, b), q in zip(locs, found):
        quotes += 1
        span = ' '.join(l.strip() for l in Path(f).read_text().split('\n')[int(a) - 1:int(b or a)])
        if q not in span:
            bad.append(f'#{n}: quote not at {f}:{a}')
    if result != 'supported':
        bad.append(f'#{n}: result {result}')
if numbers != list(range(1, len(rows) + 1)):
    bad.append('row numbers have a gap: a row is missing')

blocks = re.findall(r'^```mermaid\n(.*?)^```$', '\n'.join(readme), re.M | re.S)
totals = []
for section, block in zip(('journey', 'build'), blocks):
    nodes, edges = set(), []
    for l in block.split('\n')[1:]:
        if not l.strip():
            continue
        bare = re.sub(r'\|"[^"]*"\|', '', re.sub(r'(\["[^"]*"\]|\{"[^"]*"\})', '', l)).split()
        assert len(bare) == 3 and bare[1] == '-->', l
        nodes |= {bare[0], bare[2]}
        edges.append(f'{bare[0]}>{bare[2]}')
    bad += [f'{section}: no row for box {x}' for x in sorted(nodes) if (section, f'box {x}') not in covered]
    bad += [f'{section}: no row for arrow {x}' for x in edges if (section, f'arrow {x}') not in covered]
    totals.append((len(nodes), len(edges)))
    print(f'{section}: {len(nodes)} boxes, {len(edges)} arrows')
print(f'total: {sum(t[0] for t in totals)} boxes, {sum(t[1] for t in totals)} arrows')
for name in ('journey', 'build-step'):
    png = Path(f'.harness/evidence/M49-{name}.png')
    digest = hashlib.sha256(png.read_bytes()).hexdigest()
    if digest not in doc:
        bad.append(f'{png}: hash not recorded')
for block, name in zip(blocks, ('journey', 'build-step')):
    if hashlib.sha256(block.encode()).hexdigest() not in doc:
        bad.append(f'{name}: README block differs from the rendered one')
print(f'rows {len(rows)}, supported {sum(r.rstrip().endswith("| supported |") for r in rows)}, quotes checked {quotes}, problems {len(bad)}')
for b in bad:
    print(b)
```

Output:

```
journey: 11 boxes, 17 arrows
build: 8 boxes, 11 arrows
total: 19 boxes, 28 arrows
rows 70, supported 70, quotes checked 86, problems 0
```
