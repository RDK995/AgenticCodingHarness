# M47-T3 test evidence: tests follow the moved text (FR106, M47-AC4)

Recorded at commit `fe242389f1be908c4256d024f10faf3f91b71167` (M47 T1), branch `m47-readme-guides`.

Method: the existing test files changed by the M47 T1 diff were read from `f8e21cc` (before) and `HEAD` (after). Each was run unchanged in a clone of this repository made in a temporary directory outside the tree. Then, in that clone only, one moved rule was removed from a guide (or one forbidden phrase was added to a guide, for the two tests that forbid text), the test file was run, and the clone was restored from git. The clone was deleted at the end. Nothing in the repository was edited for this evidence.

`.harness-dev/test-guides.py` is a new file, not an existing one, so it is not in the tables below.

## Assertions removed or loosened (reported first, not fixed)

1. `.harness-dev/test-plan-skill.py`, `ReadmeDocumentsFeatures.test_four_new_headings_sit_between_workflow_and_after`: the old check that the four feature headings sat between the README's `## Workflow` and `## What it does to your repository` cannot run as written, because features.md is a separate page. Its exact equivalent is now checked in features.md. Lower bound: the first `## ` heading of features.md is `## Planning: /harness:plan`. Upper bound: each of the four headings comes before `## Tidying spare copies: /harness:tidy`, which must exist, since it was the section that followed them in the old README. The increasing-order check, the `## Guides` check and the workflow-before-features link check are kept. The only assertion no longer present is the README-relative `assertLess(index, workflow_end)`, and the upper bound replaces it.
2. `.harness-dev/test-readme-telemetry.py`, `TelemetryReadmeSection.setUpClass`: the old check that the telemetry section sat straight between the browser-suite section and the next section of the README cannot compare two positions in one file any more. Its exact equivalent across the two pages is now checked. The last `## ` heading of testing.md must be `## Running the full browser suite` (PREVIOUS_HEADING), and the first `## ` heading of telemetry.md must be `## Telemetry and reviewing runs` (HEADING). Both are read from the raw text, not the joined text, and `NEXT_HEADING` is `## Measuring a run`. The README still links testing.md before telemetry.md. The failure message names both headings.

Nothing else was removed. Every other change is a change of page read, or a broadened scan (the guide pages are added to a list of pages that must not contain forbidden text).

## Assertion calls before and after

Counted with `grep -o 'self\.assert'` on each version of the file.

| Test file | Before (`f8e21cc`) | After (working tree) | What changed | Reason for any count change |
|---|---|---|---|---|
| `test-archive-milestones.py` | 99 | 99 | `test_no_size_threshold_anywhere` also scans `docs/guides/*.md` for forbidden text | none |
| `test-combine-features.py` | 699 | 699 | `TestCatchUpText.readme()` reads `docs/guides/features.md` instead of README | none |
| `test-design-skill.py` | 109 | 109 | `README` constant now `docs/guides/workflow.md` | none |
| `test-full-suite.py` | 40 | 40 | `ReadmePipelineTests` reads `docs/guides/testing.md` | none |
| `test-implement-loop-skill.py` | 10 | 10 | `README` constant now `docs/guides/features.md` | none |
| `test-no-project-review.py` | 7 | 7 | guide pages added to `RUNTIME_FILES` | none |
| `test-plan-skill.py` | 75 | 81 | `raw` reads workflow.md; `section()` reads features.md; heading loop now checks order and the Tidying bound (see item 1); first-heading and Tidying-heading checks added; Guides-link block added; step-six check scans every page | net +6: HEAD is +2 (the loop lost its `assertLess(index, workflow_end)` line, -1, and three assertions were added for the Guides link block, +3); the working tree adds four more for the section-order checks (first `## ` heading, Tidying heading exists, and the Tidying bound in the loop), +4 |
| `test-readme-held.py` | 20 | 20 | reads `docs/guides/features.md` | none |
| `test-readme-slow-tests.py` | 32 | 32 | `readme_section()` and the limit tests read `docs/guides/testing.md`; `ReusedPassIsNeverFresh` adds the guide pages | none |
| `test-readme-telemetry.py` | 32 | 32 | reads `docs/guides/telemetry.md`; `previous` read from testing.md; `NEXT_HEADING` now `## Measuring a run`; the section-order check now requires the exact heading at each page edge (see item 2) | none in count; assertion content restored to the exact equivalent (item 2) |
| `test-tidy.py` | 81 | 81 | `test_readme_has_tidy_section...` reads features.md; `test_workflow_list_names...` reads workflow.md | none |

The plan-skill count is exact: 75 in `f8e21cc`, 77 at HEAD (the loop lost one `assertLess` against `workflow_end`, and three Guides-link assertions were added), and 81 in the working tree (four section-order assertions added by M47-T4). `assertSentence` and the other tests in the telemetry file are unchanged, so its count stays at 32.

## Test diff of the existing test files (`f8e21cc..working tree`)

Generated with `git diff f8e21cc41714219be01f10025a44917371607c2b -- .harness-dev/ ':(exclude).harness-dev/test-guides.py'`. It covers the existing test files only, and includes the M47-T4 changes to `test-plan-skill.py` and `test-readme-telemetry.py`.

```diff
diff --git a/.harness-dev/test-archive-milestones.py b/.harness-dev/test-archive-milestones.py
index 27a70df..a7ac252 100644
--- a/.harness-dev/test-archive-milestones.py
+++ b/.harness-dev/test-archive-milestones.py
@@ -511,7 +511,7 @@ class ArchivingRuleTextTests(unittest.TestCase):
         self.assertLessEqual(len(text.splitlines()), 720)
 
     def test_no_size_threshold_anywhere(self):
-        for path in (self.TEMPLATE, self.ORCH, self.NAV, self.README):
+        for path in (self.TEMPLATE, self.ORCH, self.NAV, self.README, *sorted((ROOT / "docs" / "guides").glob("*.md"))):
             text = path.read_text()
             for bad in ("400 lines", "~400", "archiving is due", "archiving due"):
                 self.assertNotIn(bad, text, f"{path.name}: {bad}")
diff --git a/.harness-dev/test-combine-features.py b/.harness-dev/test-combine-features.py
index c22ca84..940b6e9 100644
--- a/.harness-dev/test-combine-features.py
+++ b/.harness-dev/test-combine-features.py
@@ -993,7 +993,7 @@ class TestCatchUpText(unittest.TestCase):
         return " ".join(body.split())
 
     def readme(self):
-        return " ".join((ROOT / "README.md").read_text().split())
+        return " ".join((ROOT / "docs/guides/features.md").read_text().split())
 
     def test_skill_marks_feature_not_on_its_branch(self):
         body = self.body().lower()
diff --git a/.harness-dev/test-design-skill.py b/.harness-dev/test-design-skill.py
index 9be2bd6..1b1b834 100644
--- a/.harness-dev/test-design-skill.py
+++ b/.harness-dev/test-design-skill.py
@@ -10,7 +10,7 @@ SKILL = ROOT / "skills" / "design" / "SKILL.md"
 ROAST = ROOT / "skills" / "roast-requirements" / "SKILL.md"
 LOOP = ROOT / "skills" / "implement-loop" / "SKILL.md"
 ORCH = ROOT / "agents" / "orchestrator.md"
-README = ROOT / "README.md"
+README = ROOT / "docs/guides/workflow.md"
 
 
 def skill_text():
diff --git a/.harness-dev/test-full-suite.py b/.harness-dev/test-full-suite.py
index 8079516..03d6e84 100644
--- a/.harness-dev/test-full-suite.py
+++ b/.harness-dev/test-full-suite.py
@@ -123,19 +123,19 @@ class ReadmePipelineTests(unittest.TestCase):
     HEADING = "## Running the full browser suite"
 
     def section(self):
-        text = (ROOT / "README.md").read_text()
+        text = (ROOT / "docs/guides/testing.md").read_text()
         self.assertIn(self.HEADING, text)
         body = text.split(self.HEADING, 1)[1]
         return body.split("\n## ", 1)[0]
 
     def test_readme_has_section(self):
-        text = (ROOT / "README.md").read_text()
+        text = (ROOT / "docs/guides/testing.md").read_text()
         self.assertIn(self.HEADING, text)
         self.assertIn("scripts/full-suite.py", text)
         self.assertIn("full_suite_command", text)
 
     def test_readme_states_failure_fails_pipeline(self):
-        text = (ROOT / "README.md").read_text()
+        text = (ROOT / "docs/guides/testing.md").read_text()
         self.assertIn("A failing suite exits non-zero, so it fails the pipeline.", text)
 
     def test_section_has_fenced_example_calling_script(self):
diff --git a/.harness-dev/test-implement-loop-skill.py b/.harness-dev/test-implement-loop-skill.py
index 3e09562..6942d63 100644
--- a/.harness-dev/test-implement-loop-skill.py
+++ b/.harness-dev/test-implement-loop-skill.py
@@ -7,7 +7,7 @@ import unittest
 
 ROOT = Path(__file__).resolve().parents[1]
 SKILL = ROOT / "skills" / "implement-loop" / "SKILL.md"
-README = ROOT / "README.md"
+README = ROOT / "docs/guides/features.md"
 
 COMMANDS = [
     'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" start',
diff --git a/.harness-dev/test-no-project-review.py b/.harness-dev/test-no-project-review.py
index 6a409fe..1364f0f 100644
--- a/.harness-dev/test-no-project-review.py
+++ b/.harness-dev/test-no-project-review.py
@@ -8,6 +8,7 @@ import unittest
 ROOT = Path(__file__).resolve().parents[1]
 RUNTIME_FILES = [
     ROOT / "README.md",
+    *sorted((ROOT / "docs" / "guides").glob("*.md")),
     ROOT / "agents" / "as-built.md",
     ROOT / "agents" / "orchestrator.md",
     ROOT / "agents" / "reviewer.md",
diff --git a/.harness-dev/test-plan-skill.py b/.harness-dev/test-plan-skill.py
index 41fa0fe..a33b18a 100644
--- a/.harness-dev/test-plan-skill.py
+++ b/.harness-dev/test-plan-skill.py
@@ -300,18 +300,19 @@ class ReadmeDocumentsFeatures(unittest.TestCase):
 
     @classmethod
     def setUpClass(cls):
-        cls.raw = (ROOT / "README.md").read_text()
+        cls.raw = (ROOT / "docs/guides/workflow.md").read_text()
+        cls.features = (ROOT / "docs/guides/features.md").read_text()
         cls.workflow_start = cls.raw.find(cls.WORKFLOW)
         cls.workflow_end = cls.raw.find(cls.AFTER)
         cls.workflow_raw = cls.raw[cls.workflow_start:cls.workflow_end] if cls.workflow_start != -1 and cls.workflow_end != -1 else ""
         cls.workflow = " ".join(cls.workflow_raw.split())
 
     def section(self, heading):
-        start = self.raw.find("\n" + heading + "\n")
+        start = self.features.find("\n" + heading + "\n")
         self.assertNotEqual(start, -1, f"missing heading {heading!r}")
         start += 1
-        end = self.raw.find("\n## ", start + len(heading))
-        return " ".join(self.raw[start:end].split())
+        end = self.features.find("\n## ", start + len(heading))
+        return " ".join(self.features[start:end].split())
 
     def test_workflow_and_after_headings_exist_in_order(self):
         self.assertNotEqual(self.workflow_start, -1, "missing '## Workflow'")
@@ -325,12 +326,26 @@ class ReadmeDocumentsFeatures(unittest.TestCase):
             "## Running loops in parallel",
             "## Combining features: /harness:combine-features",
         ]
+        first_heading = re.search(r"(?m)^## .*$", self.features)
+        self.assertIsNotNone(first_heading, "features.md has no '## ' heading")
+        self.assertEqual(first_heading.group(0), "## Planning: /harness:plan", "first '## ' heading in features.md is not Planning")
+        tidying = self.features.find("\n## Tidying spare copies: /harness:tidy\n")
+        self.assertNotEqual(tidying, -1, "missing '## Tidying spare copies: /harness:tidy' after the four headings")
+        position = -1
         for heading in headings:
             with self.subTest(heading=heading):
-                index = self.raw.find("\n" + heading + "\n")
+                index = self.features.find("\n" + heading + "\n")
                 self.assertNotEqual(index, -1, f"missing exact heading {heading!r}")
-                self.assertGreater(index, self.workflow_start)
-                self.assertLess(index, self.workflow_end)
+                self.assertGreater(index, position)
+                self.assertLess(index, tidying, f"{heading!r} does not come before the Tidying section")
+                position = index
+        readme = (ROOT / "README.md").read_text()
+        guides = readme[readme.find("\n## Guides\n"):]
+        workflow_link = guides.find("](docs/guides/workflow.md)")
+        features_link = guides.find("](docs/guides/features.md)")
+        self.assertIn("\n## Guides\n", readme)
+        self.assertNotEqual(workflow_link, -1, "README does not link the workflow guide")
+        self.assertGreater(features_link, workflow_link)
 
     def test_workflow_names_plan_before_implement(self):
         plan = self.workflow.find("/harness:plan")
@@ -353,7 +368,9 @@ class ReadmeDocumentsFeatures(unittest.TestCase):
         self.assertIn("the unattended loop never runs it", self.workflow)
 
     def test_workflow_step_six_is_not_stale(self):
-        self.assertNotIn("planning them if", self.raw)
+        for page in [ROOT / "README.md", *sorted((ROOT / "docs" / "guides").glob("*.md"))]:
+            with self.subTest(page=page.name):
+                self.assertNotIn("planning them if", page.read_text())
 
     def test_planning_section(self):
         text = self.section("## Planning: /harness:plan")
diff --git a/.harness-dev/test-readme-held.py b/.harness-dev/test-readme-held.py
index 3b83fd1..88a8a77 100644
--- a/.harness-dev/test-readme-held.py
+++ b/.harness-dev/test-readme-held.py
@@ -24,7 +24,7 @@ class HeldReadmeSection(unittest.TestCase):
 
     @classmethod
     def setUpClass(cls):
-        text = read("README.md")
+        text = read("docs/guides/features.md")
         start = text.find(HEADING)
         end = text.find(NEXT_HEADING, start + 1) if start != -1 else -1
         features = text.find("## Features")
diff --git a/.harness-dev/test-readme-slow-tests.py b/.harness-dev/test-readme-slow-tests.py
index a7da721..4d07e20 100644
--- a/.harness-dev/test-readme-slow-tests.py
+++ b/.harness-dev/test-readme-slow-tests.py
@@ -38,7 +38,7 @@ def agent(name):
 
 def readme_section():
     """The README text from the slow-tests heading to the browser-suite heading, and whether the two are adjacent."""
-    text = read("README.md")
+    text = read("docs/guides/testing.md")
     lines = text.splitlines()
     if HEADING not in lines or NEXT_HEADING not in lines:
         return "", False
@@ -164,11 +164,11 @@ class Limits(unittest.TestCase):
     """The README's limits equal the script's constants, and no agent file gives another figure."""
 
     def test_readme_minute_limit_equals_slow_seconds(self):
-        minutes = int(re.search(r"(\d+) minute or more", flat(read("README.md"))).group(1))
+        minutes = int(re.search(r"(\d+) minute or more", flat(read("docs/guides/testing.md"))).group(1))
         self.assertEqual(minutes * 60, script_constants()["SLOW_SECONDS"])
 
     def test_readme_hour_limit_equals_max_age_seconds(self):
-        hours = int(re.search(r"less than (\d+) hours", flat(read("README.md"))).group(1))
+        hours = int(re.search(r"less than (\d+) hours", flat(read("docs/guides/testing.md"))).group(1))
         self.assertEqual(hours * 3600, script_constants()["MAX_AGE_SECONDS"])
 
     def test_agents_state_no_limit_other_than_the_readme_s(self):
@@ -205,6 +205,7 @@ class ReusedPassIsNeverFresh(unittest.TestCase):
 
     def test_no_document_calls_a_reused_pass_a_fresh_run(self):
         documents = {"README.md": read("README.md")}
+        documents.update({p.relative_to(ROOT).as_posix(): p.read_text() for p in sorted((ROOT / "docs" / "guides").glob("*.md"))})
         documents.update({f"agents/{name}.md": agent(name) for name in AGENTS})
         for label, text in documents.items():
             for sentence in sentences_with(text, r"fresh (run|pass|test run)"):
diff --git a/.harness-dev/test-readme-telemetry.py b/.harness-dev/test-readme-telemetry.py
index de1ccc5..0b2d99d 100644
--- a/.harness-dev/test-readme-telemetry.py
+++ b/.harness-dev/test-readme-telemetry.py
@@ -9,13 +9,21 @@ import unittest
 ROOT = Path(__file__).resolve().parents[1]
 HEADING = "## Telemetry and reviewing runs"
 PREVIOUS_HEADING = "## Running the full browser suite"
-NEXT_HEADING = "## Philosophy"
+NEXT_HEADING = "## Measuring a run"
 
 
 def read(name):
     return " ".join((ROOT / name).read_text().split())
 
 
+def raw(name):
+    return (ROOT / name).read_text()
+
+
+def level_two_headings(name):
+    return [line for line in raw(name).splitlines() if line.startswith("## ")]
+
+
 def sentences(text):
     return re.split(r"(?<=\.)\s+", text)
 
@@ -25,11 +33,22 @@ class TelemetryReadmeSection(unittest.TestCase):
 
     @classmethod
     def setUpClass(cls):
-        text = read("README.md")
+        text = read("docs/guides/telemetry.md")
         start = text.find(HEADING)
         end = text.find(NEXT_HEADING, start + 1) if start != -1 else -1
-        previous = text.find(PREVIOUS_HEADING)
-        cls.found = start != -1 and end != -1 and previous != -1 and previous < start < end
+        previous = read("docs/guides/testing.md").find(PREVIOUS_HEADING)
+        readme = read("README.md")
+        guides = readme[readme.find("## Guides"):]
+        before = guides.find("](docs/guides/testing.md)")
+        after = guides.find("](docs/guides/telemetry.md)")
+        testing_headings = level_two_headings("docs/guides/testing.md")
+        telemetry_headings = level_two_headings("docs/guides/telemetry.md")
+        cls.last_testing_heading = testing_headings[-1] if testing_headings else ""
+        cls.first_telemetry_heading = telemetry_headings[0] if telemetry_headings else ""
+        cls.found = (
+            start != -1 and end != -1 and previous != -1 and start < end and "## Guides" in readme and -1 < before < after
+            and cls.last_testing_heading == PREVIOUS_HEADING and cls.first_telemetry_heading == HEADING
+        )
         cls.section = text[start:end] if cls.found else ""
 
     def assertSentence(self, *phrases):
@@ -37,7 +56,12 @@ class TelemetryReadmeSection(unittest.TestCase):
         self.assertTrue(matches, f"no sentence in the section contains all of: {phrases}")
 
     def test_section_sits_between_browser_suite_and_philosophy(self):
-        self.assertTrue(self.found, "missing '## Telemetry and reviewing runs' between '## Running the full browser suite' and '## Philosophy'")
+        self.assertTrue(
+            self.found,
+            f"expected '## Telemetry and reviewing runs' as the first '## ' heading of telemetry.md (found {self.first_telemetry_heading!r}), "
+            f"'## Running the full browser suite' as the last '## ' heading of testing.md (found {self.last_testing_heading!r}), "
+            "'## Measuring a run' after it, and testing.md linked before telemetry.md in the README",
+        )
 
     def test_optional_and_records_nothing_without_setup(self):
         self.assertSentence("optional", "without setup", "records nothing")
diff --git a/.harness-dev/test-tidy.py b/.harness-dev/test-tidy.py
index 4bd46d8..3df550f 100644
--- a/.harness-dev/test-tidy.py
+++ b/.harness-dev/test-tidy.py
@@ -314,7 +314,7 @@ class TestReadme(unittest.TestCase):
         return text[start:] if end == -1 else text[start:end]
 
     def test_readme_has_tidy_section_with_required_statements(self):
-        raw = (ROOT / "README.md").read_text()
+        raw = (ROOT / "docs/guides/features.md").read_text()
         self.assertIn("\n## Tidying spare copies: /harness:tidy\n", raw)
         section = flat(self._section(raw, "## Tidying spare copies: /harness:tidy"))
         for phrase in (
@@ -333,7 +333,7 @@ class TestReadme(unittest.TestCase):
             self.assertIn(phrase, section)
 
     def test_workflow_list_names_tidy_as_owner_only(self):
-        raw = (ROOT / "README.md").read_text()
+        raw = (ROOT / "docs/guides/workflow.md").read_text()
         workflow = flat(self._section(raw, "## Workflow"))
         idx = workflow.find("10. ")
         self.assertNotEqual(idx, -1, "Workflow list has no item 10")
```

The new file `.harness-dev/test-guides.py` (174 lines) is excluded from this diff, because it did not exist before.

## Baseline: each changed test file passes unchanged in the clone

| Test file | Command (run in the clone) | Exit | Result |
|---|---|---|---|
| `test-archive-milestones.py` | `python3 .harness-dev/test-archive-milestones.py` | 0 | Ran 23 tests, OK |
| `test-design-skill.py` | `python3 .harness-dev/test-design-skill.py` | 0 | Ran 22 tests, OK |
| `test-full-suite.py` | `python3 .harness-dev/test-full-suite.py` | 0 | Ran 9 tests, OK |
| `test-implement-loop-skill.py` | `python3 .harness-dev/test-implement-loop-skill.py` | 0 | Ran 5 tests, OK |
| `test-no-project-review.py` | `python3 .harness-dev/test-no-project-review.py` | 0 | Ran 4 tests, OK |
| `test-plan-skill.py` | `python3 .harness-dev/test-plan-skill.py` | 0 | Ran 35 tests, OK |
| `test-readme-held.py` | `python3 .harness-dev/test-readme-held.py` | 0 | Ran 10 tests, OK |
| `test-readme-slow-tests.py` | `python3 .harness-dev/test-readme-slow-tests.py` | 0 | Ran 27 tests, OK |
| `test-readme-telemetry.py` | `python3 .harness-dev/test-readme-telemetry.py` | 0 | Ran 18 tests, OK |
| `test-tidy.py` | `python3 .harness-dev/test-tidy.py` | 0 | Ran 19 tests, OK |
| `test-combine-features.py` (class `TestCatchUpText` only) | `python3 .harness-dev/test-combine-features.py TestCatchUpText` | 0 | Ran 9 tests, OK |

`test-combine-features.py` is marked slow (376.6 s). Only its changed class, `TestCatchUpText`, was run here, as the orchestrator asked. The rest of that file is unchanged by the diff, but it was not run in full. It is left for the verifier, and is named under Slow Tests Left For The Verifier in the return.

## Removal proof: one moved rule removed per test file, in the clone

Each row: the guide edit made in the clone, the command, the first failing test, the assertion message, and the exit status. Full output for every case is in `.harness/evidence/M47-T3-worker.log`. The clone was restored from git after each case, and it was clean after each restore.

| Test file | Edit in the clone | Command | Failing test | Assertion message (start) | Exit |
|---|---|---|---|---|---|
| `test-archive-milestones.py` | forbidden text added (no rule can be removed): appended the line `400 lines` to `docs/guides/workflow.md` | `python3 .harness-dev/test-archive-milestones.py` | `ArchivingRuleTextTests.test_no_size_threshold_anywhere` | `'400 lines' unexpectedly found in ...: workflow.md: 400 lines`; Ran 23, FAILED (failures=1) | 1 |
| `test-combine-features.py` | removed `wrong branch` from `docs/guides/features.md` (replaced by `other branch`) | `python3 .harness-dev/test-combine-features.py TestCatchUpText` | `TestCatchUpText.test_readme_wrong_branch_stops_build_and_can_be_caught_up` | `'wrong branch' not found in '# Features and parallel work ...'`; Ran 9, FAILED (failures=1) | 1 |
| `test-design-skill.py` | removed `; the unattended loop never runs it` from `docs/guides/workflow.md` | `python3 .harness-dev/test-design-skill.py` | `LoopNeverRunsDesign.test_readme_lists_design` | `'the unattended loop never runs it' not found in "# Workflow guide ..."`; Ran 22, FAILED (failures=1) | 1 |
| `test-full-suite.py` | removed `A failing suite exits non-zero, so it fails the pipeline. ` from `docs/guides/testing.md` | `python3 .harness-dev/test-full-suite.py` | `ReadmePipelineTests.test_readme_states_failure_fails_pipeline` | `'A failing suite exits non-zero, so it fails the pipeline.' not found in "# Testing guide ..."`; Ran 9, FAILED (failures=1) | 1 |
| `test-implement-loop-skill.py` | removed ` by itself` from `docs/guides/features.md` (`carries on by itself` becomes `carries on`) | `python3 .harness-dev/test-implement-loop-skill.py` | `ImplementLoopSkillTests.test_readme_describes_usage_limit_wait` | `'by itself' not found in 'If a loop step stops on a usage limit ...'`; Ran 5, FAILED (failures=1) | 1 |
| `test-no-project-review.py` | forbidden text added (no rule can be removed): appended the line `final review mode` to `docs/guides/workflow.md` | `python3 .harness-dev/test-no-project-review.py` | `NoProjectReviewTests.test_project_review_modes_are_absent` | `'final review mode' unexpectedly found in '# harness ...'`; Ran 4, FAILED (failures=1) | 1 |
| `test-plan-skill.py` | removed `` `[<project> / <feature>]` `` from `docs/guides/features.md` (replaced by `the project and feature`) | `python3 .harness-dev/test-plan-skill.py` | `ReadmeDocumentsFeatures.test_parallel_section` | `'[<project> / <feature>]' not found in '## Running loops in parallel ...'`; Ran 35, FAILED (failures=1) | 1 |
| `test-readme-held.py` | removed `, and commits nothing` from `docs/guides/features.md` | `python3 .harness-dev/test-readme-held.py` | `HeldReadmeSection.test_roasting_commits_nothing_and_adds_to_same_file` | `no sentence in the section contains all of: ('roast-requirements', 'commits nothing')`; Ran 10, FAILED (failures=1) | 1 |
| `test-readme-slow-tests.py` | replaced `measures this itself and keeps the times` with `keeps the times` in `docs/guides/testing.md` | `python3 .harness-dev/test-readme-slow-tests.py` | `ReadmeSection.test_slow_means_one_minute_or_more_and_is_measured` (phrase `The harness measures this itself`) | `'The harness measures this itself' not found in "## Slow tests ..."`; Ran 27, FAILED (failures=1) | 1 |
| `test-readme-telemetry.py` | removed ` and records nothing` from `docs/guides/telemetry.md` | `python3 .harness-dev/test-readme-telemetry.py` | `TelemetryReadmeSection.test_optional_and_records_nothing_without_setup` | `no sentence in the section contains all of: ('optional', 'without setup', 'records nothing')`; Ran 18, FAILED (failures=1) | 1 |
| `test-tidy.py` | replaced `In every case, branches are kept: a` with `In every case, a` in `docs/guides/features.md` | `python3 .harness-dev/test-tidy.py` | `TestReadme.test_readme_has_tidy_section_with_required_statements` | `'branches are kept' not found in "## Tidying spare copies: /harness:tidy ..."`; Ran 19, FAILED (failures=1) | 1 |

Every changed existing test file has at least one rule whose removal makes it fail (M47-AC4). The two files that forbid text (`test-archive-milestones.py`, `test-no-project-review.py`) fail when the forbidden text is added to a guide, as the packet asked.

## Section-order checks: each new check fails in a copy (M47-T4)

Method: a clone of this repository was made in a temporary directory outside the tree, and the two changed test files were copied into it. In the clone only, one guide was edited, the two test files were run with `python3 -I`, and the guides were restored from git after each case. The clone was deleted at the end. The unmutated control passes both files.

| Edit in the clone | Check that fails | Command | Exit | Failure excerpt |
|---|---|---|---|---|
| Tidying section moved above Combining in `docs/guides/features.md` | `ReadmeDocumentsFeatures.test_four_new_headings_sit_between_workflow_and_after` (subtest `## Combining features: /harness:combine-features`) | `python3 -I .harness-dev/test-plan-skill.py` | 1 | `AssertionError: 6631 not less than 5250 : '## Combining features: /harness:combine-features' does not come before the Tidying section`; Ran 35, FAILED (failures=1) |
| extra `## Extra heading before planning` section before Planning in `docs/guides/features.md` | `ReadmeDocumentsFeatures.test_four_new_headings_sit_between_workflow_and_after` (first `## ` heading check) | `python3 -I .harness-dev/test-plan-skill.py` | 1 | `AssertionError: '## Extra heading before planning' != '## Planning: /harness:plan'`; Ran 35, FAILED (failures=1) |
| extra `## Extra heading before telemetry` section before the telemetry heading in `docs/guides/telemetry.md` | `TelemetryReadmeSection.test_section_sits_between_browser_suite_and_philosophy` | `python3 -I .harness-dev/test-readme-telemetry.py` | 1 | `expected '## Telemetry and reviewing runs' as the first '## ' heading of telemetry.md (found '## Extra heading before telemetry')`; Ran 18, FAILED (failures=18). The other 17 fail as well, because the section text is empty once the heading check fails. |
| extra `## Extra heading after browser suite` section at the end of `docs/guides/testing.md` | `TelemetryReadmeSection.test_section_sits_between_browser_suite_and_philosophy` | `python3 -I .harness-dev/test-readme-telemetry.py` | 1 | `expected ... as the last '## ' heading of testing.md (found '## Extra heading after browser suite')`; Ran 18, FAILED (failures=18). The same cascade as the row above. |
| none (control) | both files | both commands | 0 | Ran 35, OK; Ran 18, OK |

The full output of every case, including the control, is below.

```
===== MUTATION: Tidying section moved above Combining (features.md)
--- .harness-dev/test-plan-skill.py exit 1
   FAIL: test_four_new_headings_sit_between_workflow_and_after (__main__.ReadmeDocumentsFeatures.test_four_new_headings_sit_between_workflow_and_after) (heading='## Combining features: /harness:combine-features')
   AssertionError: 6631 not less than 5250 : '## Combining features: /harness:combine-features' does not come before the Tidying section
   Ran 35 tests in 0.004s
   FAILED (failures=1)
--- .harness-dev/test-readme-telemetry.py exit 0
   Ran 18 tests in 0.002s
   OK
===== MUTATION: extra '## ' section before Planning (features.md)
--- .harness-dev/test-plan-skill.py exit 1
   FAIL: test_four_new_headings_sit_between_workflow_and_after (__main__.ReadmeDocumentsFeatures.test_four_new_headings_sit_between_workflow_and_after)
   AssertionError: '## Extra heading before planning' != '## Planning: /harness:plan'
   Ran 35 tests in 0.004s
   FAILED (failures=1)
--- .harness-dev/test-readme-telemetry.py exit 0
   Ran 18 tests in 0.002s
   OK
===== MUTATION: extra '## ' section before the telemetry heading (telemetry.md)
--- .harness-dev/test-plan-skill.py exit 0
   Ran 35 tests in 0.004s
   OK
--- .harness-dev/test-readme-telemetry.py exit 1
   FAIL: test_cost_is_list_price_estimate_not_a_bill (__main__.TelemetryReadmeSection.test_cost_is_list_price_estimate_not_a_bill)
   AssertionError: [] is not true : no sentence in the section contains all of: ('list-price estimate', 'not a bill')
   FAIL: test_names_the_six_verdicts (__main__.TelemetryReadmeSection.test_names_the_six_verdicts)
   AssertionError: [] is not true : no sentence in the section contains all of: ('worked', 'partly worked', 'no effect seen', 'made things worse', 'too little data', 'intent unclear')
   FAIL: test_nudge_when_done_with_telemetry_on (__main__.TelemetryReadmeSection.test_nudge_when_done_with_telemetry_on)
   AssertionError: [] is not true : no sentence in the section contains all of: ('DONE', 'telemetry', 'on', '/harness:review-runs')
   FAIL: test_off_and_on_switch_sending (__main__.TelemetryReadmeSection.test_off_and_on_switch_sending)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`off`', 'nothing new is recorded', 'waiting records stay')
   FAIL: test_optional_and_records_nothing_without_setup (__main__.TelemetryReadmeSection.test_optional_and_records_nothing_without_setup)
   AssertionError: [] is not true : no sentence in the section contains all of: ('optional', 'without setup', 'records nothing')
   FAIL: test_outbox_waits_on_disk_and_is_capped (__main__.TelemetryReadmeSection.test_outbox_waits_on_disk_and_is_capped)
   AssertionError: [] is not true : no sentence in the section contains all of: ('outbox', '~/.config/harness/telemetry/', 'Langfuse cannot be reached')
   FAIL: test_reports_are_kept_in_one_folder_for_all_projects (__main__.TelemetryReadmeSection.test_reports_are_kept_in_one_folder_for_all_projects)
   AssertionError: [] is not true : no sentence in the section contains all of: ('~/.config/harness/telemetry/run-reviews/<date>.md', 'all projects')
   FAIL: test_review_changes_nothing_but_the_report_and_review_date (__main__.TelemetryReadmeSection.test_review_changes_nothing_but_the_report_and_review_date)
   AssertionError: [] is not true : no sentence in the section contains all of: ('changes nothing', 'report', 'review date')
   FAIL: test_review_gives_verdict_for_each_change_and_suggestion (__main__.TelemetryReadmeSection.test_review_gives_verdict_for_each_change_and_suggestion)
   AssertionError: [] is not true : no sentence in the section contains all of: ('each harness change', 'each suggestion of the previous report', 'one verdict')
   FAIL: test_review_is_run_by_owner_and_names_what_it_holds (__main__.TelemetryReadmeSection.test_review_is_run_by_owner_and_names_what_it_holds)
   AssertionError: [] is not true : no sentence in the section contains all of: ('/harness:review-runs', 'only by the owner')
   FAIL: test_says_the_model_provider_still_receives_the_calls (__main__.TelemetryReadmeSection.test_says_the_model_provider_still_receives_the_calls)
   AssertionError: [] is not true : no sentence in the section contains all of: ('model provider', 'as any Claude Code session does')
   FAIL: test_section_sits_between_browser_suite_and_philosophy (__main__.TelemetryReadmeSection.test_section_sits_between_browser_suite_and_philosophy)
   AssertionError: False is not true : expected '## Telemetry and reviewing runs' as the first '## ' heading of telemetry.md (found '## Extra heading before telemetry'), '## Running the full browser suite' as the last '## ' heading of testing.md (found '## Running the full browser suite'), '## Measuring a run' after it, and testing.md linked before telemetry.md in the README
   FAIL: test_sends_full_text_unmasked_and_kept_on_this_computer (__main__.TelemetryReadmeSection.test_sends_full_text_unmasked_and_kept_on_this_computer)
   AssertionError: [] is not true : no sentence in the section contains all of: ('full text',)
   FAIL: test_setup_prints_address_and_login_and_default_port (__main__.TelemetryReadmeSection.test_setup_prints_address_and_login_and_default_port)
   AssertionError: [] is not true : no sentence in the section contains all of: ('web address', 'login')
   FAIL: test_setup_starts_with_docker_and_memory_use (__main__.TelemetryReadmeSection.test_setup_starts_with_docker_and_memory_use)
   AssertionError: [] is not true : no sentence in the section contains all of: ('/harness:telemetry start',)
   FAIL: test_status_shows_what_is_running_and_waiting (__main__.TelemetryReadmeSection.test_status_shows_what_is_running_and_waiting)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`status`', 'waiting')
   FAIL: test_stop_and_off_are_told_apart (__main__.TelemetryReadmeSection.test_stop_and_off_are_told_apart)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`off`', 'leaves Langfuse running')
   FAIL: test_stop_keeps_data_and_records_wait (__main__.TelemetryReadmeSection.test_stop_keeps_data_and_records_wait)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`stop`', 'keeps its data', 'wait')
   Ran 18 tests in 0.003s
   FAILED (failures=18)
===== MUTATION: extra '## ' section after the browser-suite section (testing.md)
--- .harness-dev/test-plan-skill.py exit 0
   Ran 35 tests in 0.004s
   OK
--- .harness-dev/test-readme-telemetry.py exit 1
   FAIL: test_cost_is_list_price_estimate_not_a_bill (__main__.TelemetryReadmeSection.test_cost_is_list_price_estimate_not_a_bill)
   AssertionError: [] is not true : no sentence in the section contains all of: ('list-price estimate', 'not a bill')
   FAIL: test_names_the_six_verdicts (__main__.TelemetryReadmeSection.test_names_the_six_verdicts)
   AssertionError: [] is not true : no sentence in the section contains all of: ('worked', 'partly worked', 'no effect seen', 'made things worse', 'too little data', 'intent unclear')
   FAIL: test_nudge_when_done_with_telemetry_on (__main__.TelemetryReadmeSection.test_nudge_when_done_with_telemetry_on)
   AssertionError: [] is not true : no sentence in the section contains all of: ('DONE', 'telemetry', 'on', '/harness:review-runs')
   FAIL: test_off_and_on_switch_sending (__main__.TelemetryReadmeSection.test_off_and_on_switch_sending)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`off`', 'nothing new is recorded', 'waiting records stay')
   FAIL: test_optional_and_records_nothing_without_setup (__main__.TelemetryReadmeSection.test_optional_and_records_nothing_without_setup)
   AssertionError: [] is not true : no sentence in the section contains all of: ('optional', 'without setup', 'records nothing')
   FAIL: test_outbox_waits_on_disk_and_is_capped (__main__.TelemetryReadmeSection.test_outbox_waits_on_disk_and_is_capped)
   AssertionError: [] is not true : no sentence in the section contains all of: ('outbox', '~/.config/harness/telemetry/', 'Langfuse cannot be reached')
   FAIL: test_reports_are_kept_in_one_folder_for_all_projects (__main__.TelemetryReadmeSection.test_reports_are_kept_in_one_folder_for_all_projects)
   AssertionError: [] is not true : no sentence in the section contains all of: ('~/.config/harness/telemetry/run-reviews/<date>.md', 'all projects')
   FAIL: test_review_changes_nothing_but_the_report_and_review_date (__main__.TelemetryReadmeSection.test_review_changes_nothing_but_the_report_and_review_date)
   AssertionError: [] is not true : no sentence in the section contains all of: ('changes nothing', 'report', 'review date')
   FAIL: test_review_gives_verdict_for_each_change_and_suggestion (__main__.TelemetryReadmeSection.test_review_gives_verdict_for_each_change_and_suggestion)
   AssertionError: [] is not true : no sentence in the section contains all of: ('each harness change', 'each suggestion of the previous report', 'one verdict')
   FAIL: test_review_is_run_by_owner_and_names_what_it_holds (__main__.TelemetryReadmeSection.test_review_is_run_by_owner_and_names_what_it_holds)
   AssertionError: [] is not true : no sentence in the section contains all of: ('/harness:review-runs', 'only by the owner')
   FAIL: test_says_the_model_provider_still_receives_the_calls (__main__.TelemetryReadmeSection.test_says_the_model_provider_still_receives_the_calls)
   AssertionError: [] is not true : no sentence in the section contains all of: ('model provider', 'as any Claude Code session does')
   FAIL: test_section_sits_between_browser_suite_and_philosophy (__main__.TelemetryReadmeSection.test_section_sits_between_browser_suite_and_philosophy)
   AssertionError: False is not true : expected '## Telemetry and reviewing runs' as the first '## ' heading of telemetry.md (found '## Telemetry and reviewing runs'), '## Running the full browser suite' as the last '## ' heading of testing.md (found '## Extra heading after browser suite'), '## Measuring a run' after it, and testing.md linked before telemetry.md in the README
   FAIL: test_sends_full_text_unmasked_and_kept_on_this_computer (__main__.TelemetryReadmeSection.test_sends_full_text_unmasked_and_kept_on_this_computer)
   AssertionError: [] is not true : no sentence in the section contains all of: ('full text',)
   FAIL: test_setup_prints_address_and_login_and_default_port (__main__.TelemetryReadmeSection.test_setup_prints_address_and_login_and_default_port)
   AssertionError: [] is not true : no sentence in the section contains all of: ('web address', 'login')
   FAIL: test_setup_starts_with_docker_and_memory_use (__main__.TelemetryReadmeSection.test_setup_starts_with_docker_and_memory_use)
   AssertionError: [] is not true : no sentence in the section contains all of: ('/harness:telemetry start',)
   FAIL: test_status_shows_what_is_running_and_waiting (__main__.TelemetryReadmeSection.test_status_shows_what_is_running_and_waiting)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`status`', 'waiting')
   FAIL: test_stop_and_off_are_told_apart (__main__.TelemetryReadmeSection.test_stop_and_off_are_told_apart)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`off`', 'leaves Langfuse running')
   FAIL: test_stop_keeps_data_and_records_wait (__main__.TelemetryReadmeSection.test_stop_keeps_data_and_records_wait)
   AssertionError: [] is not true : no sentence in the section contains all of: ('`stop`', 'keeps its data', 'wait')
   Ran 18 tests in 0.003s
   FAILED (failures=18)
===== UNMUTATED CONTROL
--- .harness-dev/test-plan-skill.py exit 0: OK
--- .harness-dev/test-readme-telemetry.py exit 0: OK
```

## Notes

- Files read for the removals: `docs/guides/workflow.md`, `features.md`, `testing.md`, `telemetry.md`. Removed text is exact, taken from the clone's copy of each guide.
- The clone was at `/tmp/m47t3-copy.*` and has been deleted. Scratch output under `/tmp` was not kept.
- No file in the repository was edited for this evidence except this file and the worker log.
