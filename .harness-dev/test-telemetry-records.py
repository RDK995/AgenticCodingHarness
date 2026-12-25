#!/usr/bin/env python3
"""Tests for scripts/telemetry_records.py (M29). Run: python3 .harness-dev/test-telemetry-records.py"""
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402

spec = importlib.util.spec_from_file_location("telemetry_records", ROOT / "scripts" / "telemetry_records.py")
tr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tr)

O = lambda key: tr.observation_id(fx.SESSION, key)  # noqa: E731
TYPES = ("span-create", "generation-create")


def final(events):
    """{observation id: body} keeping the last version of each, as Langfuse merges them."""
    out = {}
    for e in events:
        if e["type"] in TYPES:
            out.setdefault(e["body"]["id"], {}).update(e["body"])
    return out


def gens(events):
    return [e for e in events if e["type"] == "generation-create"]


def make(tmp):
    main, steps, metas = fx.session(tmp)
    fx.write_metas(metas)
    for _ in fx.replay(steps):
        pass
    return main, steps, metas


class Records(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def whole(self):
        main, steps, metas = make(self.tmp)
        events, state = tr.collect(main, {}, "all")
        return main, events, state

    def test_one_trace_first_with_subagent_spans_nested(self):
        _, events, _ = self.whole()
        traces = [e for e in events if e["type"] == "trace-create"]
        self.assertEqual(len(traces), 1)
        self.assertIs(events[0], traces[0])
        self.assertEqual(traces[0]["body"]["id"], fx.SESSION)
        self.assertEqual(traces[0]["body"]["timestamp"], fx.ts(1.0))
        obs = final(events)
        for agent, kind, parent, start in (
            (fx.AGENT_A, "worker", O("toolu_3"), 6.5), (fx.AGENT_B, "reviewer", O("toolu_5"), 6.6),
            (fx.AGENT_C, "helper", O("toolu_a1"), 7.2),
        ):
            span = obs[O(agent)]
            self.assertEqual((span["name"], span["parentObservationId"], span["traceId"]), (kind, parent, fx.SESSION))
            self.assertEqual(span["startTime"], fx.ts(start))
            self.assertEqual(span["metadata"]["agent_id"], agent)
            self.assertEqual(span["metadata"]["agent_type"], kind)
        self.assertEqual(obs[O(fx.AGENT_A)]["metadata"]["description"], "MARK-DESC-A")
        # the dispatching tool call is a real observation, so the nesting resolves
        self.assertEqual(obs[O("toolu_3")]["name"], "Agent")
        self.assertEqual(obs[O("toolu_a1")]["name"], "Agent")

    def test_model_call_records(self):
        _, events, _ = self.whole()
        obs = final(events)
        m1, m2, m3 = obs[O("msg_1")], obs[O("msg_2")], obs[O("msg_3")]
        self.assertEqual(m1["model"], "claude-test-1")
        self.assertEqual(m1["usageDetails"], {"input": 10, "output": 20, "cache_read_input_tokens": 100,
                                              "cache_creation_input_tokens": 30})
        self.assertEqual(m1["metadata"]["cache_creation"],
                         {"ephemeral_5m_input_tokens": 10, "ephemeral_1h_input_tokens": 20})
        self.assertEqual(m3["usageDetails"]["input"], 12)
        # times: last new input line before the first line, else the first line; end = last line
        self.assertEqual((m1["startTime"], m1["endTime"]), (fx.ts(1.0), fx.ts(2.5)))
        self.assertEqual((m2["startTime"], m2["endTime"]), (fx.ts(3.0), fx.ts(6.1)))
        self.assertEqual((m3["startTime"], m3["endTime"]), (fx.ts(9.5), fx.ts(10.0)))
        # output: blocks in order, thinking kept (text only, no signature), tool_use with its input
        self.assertEqual(m1["output"], [{"type": "thinking", "thinking": "MARK-THINK-1"},
                                        {"type": "tool_use", "id": "toolu_1", "name": "Read", "input": {"path": "/f"}}])
        self.assertEqual([b["id"] for b in m2["output"]], ["toolu_2", "toolu_3", "toolu_5"])
        self.assertNotIn("SIG", json.dumps(events))
        # input: only what is new, interleaved results included
        self.assertEqual(json.dumps(m1["input"]).count("MARK-PROMPT-1"), 1)
        self.assertIn("MARK-PREVIEW-1", json.dumps(m2["input"]))
        self.assertIn("MARK-ERR-2", json.dumps(m3["input"]))
        self.assertIn("MARK-RES-5", json.dumps(m3["input"]))
        self.assertNotIn("MARK-PREVIEW-1", json.dumps(m3["input"]))
        self.assertIsNone(m1.get("parentObservationId"))

    def test_no_marker_in_two_model_calls(self):
        _, events, _ = self.whole()
        calls = [json.dumps({"input": b.get("input"), "output": b["output"]}) for b in final(events).values()
                 if "usageDetails" in b]
        self.assertEqual(len(calls), 7)
        markers = {m for c in calls for m in re.findall(r"MARK-[A-Z0-9-]+", c)}
        self.assertGreater(len(markers), 10)
        for marker in markers:
            self.assertEqual(sum(marker in c for c in calls), 1, marker)

    def test_subagent_calls_are_parented_to_their_span(self):
        _, events, _ = self.whole()
        obs = final(events)
        self.assertEqual(obs[O("msg_a1")]["parentObservationId"], O(fx.AGENT_A))
        self.assertEqual(obs[O("msg_a2")]["parentObservationId"], O(fx.AGENT_A))
        self.assertEqual(obs[O("msg_c1")]["parentObservationId"], O(fx.AGENT_C))
        self.assertEqual(obs[O("msg_b1")]["parentObservationId"], O(fx.AGENT_B))
        self.assertEqual(obs[O("toolu_a1")]["parentObservationId"], O(fx.AGENT_A))
        self.assertNotIn("parentObservationId", obs[O("toolu_3")])
        a2 = obs[O("msg_a2")]
        self.assertEqual((a2["startTime"], a2["endTime"]), (fx.ts(8.0), fx.ts(8.5)))
        self.assertEqual(a2["usageDetails"]["cache_creation_input_tokens"], 34)
        self.assertIn("MARK-SC-RESULT", json.dumps(a2["input"]))

    def test_tool_call_records(self):
        _, events, _ = self.whole()
        obs = final(events)
        t1, t2, t3 = obs[O("toolu_1")], obs[O("toolu_2")], obs[O("toolu_3")]
        self.assertEqual((t1["name"], t1["input"]), ("Read", {"path": "/f"}))
        self.assertEqual((t1["startTime"], t1["endTime"]), (fx.ts(2.5), fx.ts(3.0)))
        self.assertEqual(t1["metadata"], {"kind": "tool", "duration_ms": 500, "is_error": False})
        self.assertNotIn("level", t1)
        # persisted output: the full text from the file, not the preview
        self.assertTrue(t1["output"].startswith("MARK-FULL-OUTPUT-1 xxx"))
        self.assertEqual(t2["metadata"], {"kind": "tool", "duration_ms": 400, "is_error": True})
        self.assertEqual((t2["level"], t2["statusMessage"], t2["output"]), ("ERROR", "MARK-ERR-2", "MARK-ERR-2"))
        self.assertEqual(t2["input"], {"command": "false"})
        self.assertEqual(t3["metadata"]["duration_ms"], 3000)
        self.assertEqual(t3["output"], "MARK-RES-3")

    def test_persisted_output_unreadable_falls_back(self):
        main, steps, metas = make(self.tmp)
        (self.tmp / "persisted-1.txt").unlink()
        events, _ = tr.collect(main, {}, "all")
        self.assertEqual(final(events)[O("toolu_1")]["output"], "MARK-PREVIEW-1")

    def test_synthetic_and_other_lines_skipped(self):
        _, events, _ = self.whole()
        blob = json.dumps(events)
        self.assertNotIn("MARK-SYNTH-IGNORED", blob)
        self.assertNotIn("MARK-SYSTEM-IGNORED", blob)

    def test_partial_last_line_and_invalid_line(self):
        main, steps, metas = fx.session(self.tmp)
        fx.write_metas(metas)
        main_steps = [s for s in steps if s[0] == main]
        for path, text in main_steps[:-1]:
            fx.append(path, text)
        fx.append(main, "this is not json\n")
        last = main_steps[-1][1]
        fx.append(main, last[:40])
        events, state = tr.collect(main, {}, "all")
        self.assertNotIn(O("msg_3"), final(events))
        self.assertIn(O("msg_2"), final(events))
        fx.append(main, last[40:])
        more, _ = tr.collect(main, state, "all")
        self.assertIn(O("msg_3"), final(more))

    def test_missing_meta_is_held_until_it_appears_or_closed(self):
        main, steps, metas = fx.session(self.tmp)
        for _ in fx.replay(steps):
            pass
        events, state = tr.collect(main, {}, set())
        self.assertNotIn(O(fx.AGENT_B), final(events))
        self.assertNotIn(O("msg_b1"), final(events))
        self.assertIn(O("msg_1"), final(events))
        fx.write_metas({p: m for p, m in metas.items() if fx.AGENT_B in p.name})
        more, state = tr.collect(main, state, set())
        self.assertEqual(final(more)[O(fx.AGENT_B)]["name"], "reviewer")
        self.assertNotIn(O("msg_b1"), final(more))  # its only message is still open
        # closing releases the others with an unknown dispatch
        last, _ = tr.collect(main, state, "all")
        span = final(last)[O(fx.AGENT_A)]
        self.assertEqual(span["metadata"]["dispatch"], "unknown")
        self.assertNotIn("parentObservationId", span)
        self.assertIn(O("msg_a2"), final(last))
        self.assertIn(O("msg_b1"), final(last))

    def test_meta_without_tool_use_id(self):
        main, steps, metas = make(self.tmp)
        meta = self.tmp / fx.SESSION / "subagents" / ("agent-%s.meta.json" % fx.AGENT_B)
        meta.write_text(json.dumps({"agentType": "reviewer", "description": "d"}))
        events, _ = tr.collect(main, {}, "all")
        span = final(events)[O(fx.AGENT_B)]
        self.assertEqual(span["metadata"]["dispatch"], "unknown")
        self.assertNotIn("parentObservationId", span)

    def test_ids_are_deterministic(self):
        main, events, _ = self.whole()
        again, _ = tr.collect(main, {}, "all")
        self.assertEqual(events, again)
        ids = [e["id"] for e in events]
        self.assertEqual(len(ids), len(set(ids)))

    def test_state_not_mutated_and_small(self):
        main, steps, metas = fx.session(self.tmp)
        fx.write_metas(metas)
        for step in steps[:12]:
            fx.append(*step)
        _, state = tr.collect(main, {}, set())
        before = json.dumps(state, sort_keys=True)
        tr.collect(main, state, "all")
        self.assertEqual(json.dumps(state, sort_keys=True), before)
        self.assertLess(len(before), 3000)

    def test_unchanged_file_is_not_read_again(self):
        main, events, state = self.whole()
        again, state2 = tr.collect(main, state, "all")
        self.assertEqual(again, [])
        self.assertEqual(state2, state)

    def test_late_lines_resend_same_observation(self):
        main, steps, metas = fx.session(self.tmp)
        fx.write_metas(metas)
        main_steps = [s for s in steps if s[0] == main]
        for step in main_steps[:4]:  # system, prompt, thinking line, tool_use line of msg_1
            fx.append(*step)
        first, state = tr.collect(main, {}, "all")  # closed: msg_1 is emitted with 2 lines
        g1 = gens(first)
        self.assertEqual(len(g1), 1)
        fx.append(main, fx.assistant(2.7, "msg_1", fx.text("MARK-LATE"), "m1"))
        second, state = tr.collect(main, state, "all")
        g2 = gens(second)
        self.assertEqual(len(g2), 1)
        self.assertEqual(g2[0]["body"]["id"], g1[0]["body"]["id"])
        self.assertNotEqual(g2[0]["id"], g1[0]["id"])
        self.assertEqual(g2[0]["body"]["endTime"], fx.ts(2.7))
        self.assertEqual(len(g2[0]["body"]["output"]), 3)
        self.assertEqual(g2[0]["body"]["startTime"], fx.ts(1.0))
        third, _ = tr.collect(main, state, "all")
        self.assertEqual(third, [])

    def test_pending_tool_survives_the_offset_moving_on(self):
        main, steps, metas = fx.session(self.tmp)
        fx.write_metas(metas)
        fx.append(main, fx.user(1.0, "MARK-P"))
        fx.append(main, fx.assistant(2.0, "msg_1", fx.tool("toolu_1", "Read", path="/f"), "m1"))
        fx.append(main, fx.assistant(3.0, "msg_2", fx.text("MARK-X"), "m2"))
        fx.append(main, fx.assistant(4.0, "msg_3", fx.text("MARK-Y"), "m3"))
        _, state = tr.collect(main, {}, set())
        fx.append(main, fx.assistant(5.0, "msg_4", fx.text("MARK-Z"), "m3"))
        _, state = tr.collect(main, state, set())
        fx.append(main, fx.result(6.0, "toolu_1", "MARK-LATE-RESULT"))
        events, _ = tr.collect(main, state, set())
        tool = final(events)[O("toolu_1")]
        self.assertEqual((tool["output"], tool["metadata"]["duration_ms"]), ("MARK-LATE-RESULT", 4000))

    def test_incremental_equals_whole(self):
        main, steps, metas = fx.session(self.tmp)
        fx.write_metas(metas)
        events, state = [], {}
        for _ in fx.replay(steps):
            more, state = tr.collect(main, state, set())
            events += more
        more, state = tr.collect(main, state, "all")
        events += more
        whole_dir = self.tmp / "whole"
        wmain, wsteps, wmetas = fx.session(whole_dir)
        fx.write_metas(wmetas)
        for _ in fx.replay(wsteps):
            pass
        whole, _ = tr.collect(wmain, {}, "all")
        self.assertEqual(final(events), final(whole))
        self.assertEqual(len({e["body"]["id"] for e in events if e["type"] == "trace-create"}), 1)  # labels may resend it
        # no event id is sent twice with different content
        seen = {}
        for e in events:
            self.assertEqual(seen.setdefault(e["id"], e), e)

    def test_one_bad_transcript_does_not_stop_the_others(self):
        main, steps, metas = make(self.tmp)
        (self.tmp / fx.SESSION / "subagents" / ("agent-%s.jsonl" % fx.AGENT_B)).write_bytes(b"\xff\xfe\n")
        events, _ = tr.collect(main, {}, "all")
        self.assertIn(O("msg_a2"), final(events))
        self.assertIn(O("msg_3"), final(events))

    def test_file_smaller_than_offset_is_read_from_start(self):
        main, events, state = self.whole()
        main.write_text(fx.user(1.0, "MARK-NEW-P") + fx.assistant(2.0, "msg_n", fx.text("MARK-NEW"), "m1"))
        again, _ = tr.collect(main, state, "all")
        self.assertIn(O("msg_n"), final(again))


if __name__ == "__main__":
    unittest.main()
