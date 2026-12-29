#!/usr/bin/env python3
"""Tests for model-call cost and forked sessions (M30 T1). Run: python3 .harness-dev/test-telemetry-cost.py

Expected dollar values are worked out by hand in the comments, not through the module.
"""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
import telemetry_fixtures as fx  # noqa: E402
import telemetry_records as tr  # noqa: E402


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


send = load("test_telemetry_send", "test-telemetry-send.py")
O = lambda key, trace=fx.SESSION: tr.observation_id(trace, key)  # noqa: E731


def usage(i=0, o=0, read=0, write=None, w5=None, w1=None, **more):
    u = {"input_tokens": i, "output_tokens": o, "cache_read_input_tokens": read}
    if write is not None:
        u["cache_creation_input_tokens"] = write
    if w5 is not None or w1 is not None:
        u["cache_creation"] = {"ephemeral_5m_input_tokens": w5 or 0, "ephemeral_1h_input_tokens": w1 or 0}
    u.update(more)
    return u


def one_call(tmp, u, model, raw=False):
    """Events for a session of one model call with the given usage (`raw`: usage put in as it is)."""
    path = Path(tmp) / (fx.SESSION + ".jsonl")
    fx.append(path, fx.user(1.0, "MARK-P"))
    line = fx.raw_assistant(2.0, "msg_c", fx.text("MARK-A"), u, model)
    fx.append(path, line)
    events, _ = tr.collect(path, {}, "all")
    return [e for e in events if e["type"] == "generation-create"][0]["body"]


class Cost(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = t.name

    def priced(self, model, u, expect):
        body = one_call(self.tmp, u, model)
        self.assertNotIn("unpriced", body["metadata"])
        self.assertEqual(body["metadata"]["cost_basis"], "list-price estimate")
        self.assertEqual(body["metadata"]["price_table_date"], "2026-12-24")
        self.assertEqual(sorted(body["costDetails"]), sorted(expect))
        for key, value in expect.items():
            self.assertAlmostEqual(body["costDetails"][key], value, places=10, msg=key)

    def unpriced(self, model, u, reason_part):
        body = one_call(self.tmp, u, model)
        self.assertNotIn("costDetails", body)
        self.assertTrue(body["metadata"]["unpriced"])
        self.assertIn(reason_part, body["metadata"]["unpriced_reason"])
        self.assertNotIn("cost_basis", body["metadata"])
        return body

    def test_every_price_kind_with_5m_and_1h_differing(self):
        # opus-5: 5 / 6.25 / 10 / 0.5 / 25 per million.
        # input 1000*5 = 5000; output 2000*25 = 50000; read 10000*0.5 = 5000;
        # write 3000*6.25 + 4000*10 = 18750 + 40000 = 58750; all over 1e6.
        self.priced("claude-opus-5", usage(1000, 2000, 10000, 7000, 3000, 4000),
                    {"input": 0.005, "output": 0.05, "cache_read_input_tokens": 0.005,
                     "cache_creation_input_tokens": 0.05875, "total": 0.11875})
        # the same write all 5m, then all 1h: 7000*6.25 = 43750, 7000*10 = 70000
        self.priced("claude-opus-5", usage(0, 0, 0, 7000, 7000, 0),
                    {"input": 0, "output": 0, "cache_read_input_tokens": 0,
                     "cache_creation_input_tokens": 0.04375, "total": 0.04375})
        self.priced("claude-opus-5", usage(0, 0, 0, 7000, 0, 7000),
                    {"input": 0, "output": 0, "cache_read_input_tokens": 0,
                     "cache_creation_input_tokens": 0.07, "total": 0.07})

    def test_each_model_in_the_table(self):
        # 1000 tokens of each kind (1000 per million is a thousandth of the listed price); haiku stays
        # under its 100,000-token prompt line
        u = usage(1000, 1000, 1000, 2000, 1000, 1000)
        for model, i, w5, w1, r, o in (
            ("claude-opus-5-6", 4, 5, 8, 0.2, 20), ("claude-opus-5-5", 4, 5, 8, 0.2, 20),
            ("claude-opus-5", 5, 6.25, 10, 0.5, 25), ("claude-sonnet-5-6", 2, 2.5, 4, 0.1, 10),
            ("claude-sonnet-5-5", 2, 2.5, 4, 0.1, 10), ("claude-haiku-5-5", 0.1, 0.125, 0.2, 0.01, 0.5),
            ("claude-fable-5-2", 8, 10, 16, 0.2, 40),
        ):
            self.priced(model, u, {"input": i / 1000, "output": o / 1000, "cache_read_input_tokens": r / 1000,
                                   "cache_creation_input_tokens": (w5 + w1) / 1000,
                                   "total": (i + o + r + w5 + w1) / 1000})

    def test_haiku_long_prompt_price(self):
        # prompt = 60000 input + 30000 read + 10000 written = 100000: still the lower price.
        # in 60000*0.10 = 6000; read 30000*0.01 = 300; write 10000*0.125 = 1250; out 1000*0.5 = 500
        self.priced("claude-haiku-5-5", usage(60000, 1000, 30000, 10000, 10000, 0),
                    {"input": 0.006, "output": 0.0005, "cache_read_input_tokens": 0.0003,
                     "cache_creation_input_tokens": 0.00125, "total": 0.00805})
        # one more input token: 100001 is over, and the whole request, output too, is at the higher price.
        # in 60001*0.5 = 30000.5; read 30000*0.05 = 1500; write 10000*0.625 = 6250; out 1000*2.5 = 2500
        self.priced("claude-haiku-5-5", usage(60001, 1000, 30000, 10000, 10000, 0),
                    {"input": 0.0300005, "output": 0.0025, "cache_read_input_tokens": 0.0015,
                     "cache_creation_input_tokens": 0.00625, "total": 0.0402505})

    def test_no_breakdown_is_all_5m_and_unaccounted_part_is_5m(self):
        # sonnet-5-5: 2 / 2.5 / 4 / 0.1 / 10. in 1000*2; out 500*10; read 2000*0.1; write 1000*2.5
        self.priced("claude-sonnet-5-5", usage(1000, 500, 2000, 1000),
                    {"input": 0.002, "output": 0.005, "cache_read_input_tokens": 0.0002,
                     "cache_creation_input_tokens": 0.0025, "total": 0.0097})
        # total 1000, breakdown 200 + 300: the other 500 is 5m, so 700*2.5 + 300*4 = 2950
        self.priced("claude-sonnet-5-5", usage(0, 0, 0, 1000, 200, 300),
                    {"input": 0, "output": 0, "cache_read_input_tokens": 0,
                     "cache_creation_input_tokens": 0.00295, "total": 0.00295})

    def test_us_inference_geo_adds_ten_percent(self):
        # opus-5-5: input 1000*4 = 4000, output 1000*20 = 20000, times 1.1, over 1e6
        self.priced("claude-opus-5-5", usage(1000, 1000, inference_geo="us"),
                    {"input": 0.0044, "output": 0.022, "cache_read_input_tokens": 0,
                     "cache_creation_input_tokens": 0, "total": 0.0264})
        self.priced("claude-opus-5-5", usage(1000, 1000, inference_geo="not_available"),
                    {"input": 0.004, "output": 0.02, "cache_read_input_tokens": 0,
                     "cache_creation_input_tokens": 0, "total": 0.024})

    def test_fast_mode_and_unknown_model_are_unpriced(self):
        self.unpriced("claude-opus-5-5", usage(1000, 1000, speed="fast"), "fast")
        self.unpriced("claude-unheard-of-9", usage(1000, 1000), "model")
        self.unpriced(None, usage(1000, 1000), "model")
        body = self.unpriced("claude-unheard-of-9", usage(7, 8), "model")
        self.assertEqual(body["usageDetails"]["input"], 7)  # still sent with its tokens

    def test_malformed_usage_is_sent_unpriced_without_raising(self):
        for bad in ("junk", [1], None, {}, usage(i="many"), usage(o=-5), usage(i=True), usage(read=[1])):
            body = self.unpriced("claude-opus-5", bad, "usage")
            self.assertEqual(body["model"], "claude-opus-5")
        body = one_call(self.tmp, {"input_tokens": 5, "cache_creation": "odd"}, "claude-opus-5")
        self.assertAlmostEqual(body["costDetails"]["total"], 0.000025, places=10)  # 5*5 / 1e6

    def test_a_resent_generation_is_priced_from_the_fuller_usage(self):
        path = Path(self.tmp) / (fx.SESSION + ".jsonl")
        model = "claude-sonnet-5-5"
        fx.append(path, fx.user(1.0, "MARK-P"))
        fx.append(path, fx.raw_assistant(2.0, "msg_r", fx.text("MARK-A"), usage(1000, 10), model))
        fx.append(path, fx.user(3.0, "MARK-Q"))
        fx.append(path, fx.raw_assistant(4.0, "msg_s", fx.text("MARK-B"), usage(1, 1), model))
        events, state = tr.collect(path, {}, set())
        first = [e for e in events if e["type"] == "generation-create"]
        self.assertEqual(len(first), 1)  # msg_r is finished, msg_s is still open
        self.assertAlmostEqual(first[0]["body"]["costDetails"]["total"], 0.00210, places=10)  # 1000*2 + 10*10
        events, state = tr.collect(path, state, "all")
        last = [e for e in events if e["type"] == "generation-create"][-1]["body"]
        self.assertEqual(last["metadata"]["message_id"], "msg_s")
        self.assertAlmostEqual(last["costDetails"]["total"], 0.000012, places=10)  # 1*2 + 1*10
        # the same call gets more lines, with fuller usage, and is sent again
        fx.append(path, fx.raw_assistant(4.5, "msg_s", fx.text("MARK-C"), usage(1, 201), model))
        events, _ = tr.collect(path, state, "all")  # msg_s was sent once above, so this is a re-send
        again = [e for e in events if e["type"] == "generation-create"]
        self.assertEqual(len(again), 1)
        self.assertNotIn("input", again[0]["body"])
        self.assertAlmostEqual(again[0]["body"]["costDetails"]["total"], 0.002012, places=10)  # 1*2 + 201*10
        self.assertEqual(again[0]["body"]["metadata"]["cost_basis"], "list-price estimate")


OLD = "99999999-aaaa-4bbb-8ccc-0000000000ff"


def fork_lines():
    """(copied lines, new lines) of a forked transcript whose own id is fx.SESSION."""
    old = {"requestSessionId": OLD}
    copied = [
        fx.user(1.0, "MARK-COPIED-PROMPT"),
        fx.raw_assistant(2.0, "msg_x1", fx.tool("toolu_x1", "Read", path="/f"), usage(1, 1), "claude-opus-5", **old),
        fx.result(3.0, "toolu_x1", "MARK-COPIED-RESULT"),
        fx.raw_assistant(4.0, "msg_x2", fx.tool("toolu_x2", "Bash", command="ls"), usage(2, 2), "claude-opus-5", **old),
    ]
    new = [
        fx.result(5.0, "toolu_x2", "MARK-NEW-RESULT"),
        fx.raw_assistant(6.0, "msg_y1", fx.text("MARK-NEW-ANSWER"), usage(1000, 1000), "claude-opus-5-5",
                         requestSessionId=fx.SESSION),
        fx.user(7.0, "MARK-NEW-PROMPT"),
        fx.raw_assistant(8.0, "msg_y2", fx.text("MARK-LAST"), usage(1000, 2000), "claude-opus-5-5"),
    ]
    return copied, new


class Forked(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)
        self.path = self.tmp / (fx.SESSION + ".jsonl")

    def check(self, events):
        text = json.dumps(events)
        self.assertNotIn("MARK-COPIED", text)
        by_id = {}
        for e in events:
            if e["type"] != "trace-create":
                by_id.setdefault(e["body"]["id"], {}).update(e["body"])
        gens = {b["metadata"]["message_id"]: b for b in by_id.values() if b["metadata"].get("message_id")}
        self.assertEqual(sorted(gens), ["msg_y1", "msg_y2"])
        for dropped in ("toolu_x1", "toolu_x2", "msg_x1", "msg_x2"):
            self.assertNotIn(O(dropped), by_id)
        # the result of a copied tool call is new input to the next model call, but has no span of its own
        self.assertIn("MARK-NEW-RESULT", json.dumps(gens["msg_y1"]["input"]))
        self.assertIn("MARK-NEW-PROMPT", json.dumps(gens["msg_y2"]["input"]))
        self.assertAlmostEqual(gens["msg_y1"]["costDetails"]["total"], 0.024, places=10)  # 1000*4 + 1000*20
        self.assertAlmostEqual(gens["msg_y2"]["costDetails"]["total"], 0.044, places=10)  # 1000*4 + 2000*20

    def test_whole_transcript(self):
        copied, new = fork_lines()
        fx.append(self.path, "".join(copied + new))
        events, _ = tr.collect(self.path, {}, "all")
        self.check(events)
        trace = [e for e in events if e["type"] == "trace-create"]
        self.assertEqual(trace[0]["body"]["timestamp"], fx.ts(5.0))  # starts at the first line after the copy

    def test_grown_line_by_line_across_saved_state(self):
        copied, new = fork_lines()
        events, state = [], {}
        fx.append(self.path, "".join(copied))  # the copy is written in one go when the fork is made
        found, state = tr.collect(self.path, state, set())
        self.assertEqual(found, [])  # only copied lines so far: nothing at all
        for text in new:
            fx.append(self.path, text)
            state = json.loads(json.dumps(state))  # as if saved and loaded between hooks
            found, state = tr.collect(self.path, state, set())
            events += found
        found, state = tr.collect(self.path, state, "all")
        self.check(events + found)

    def test_only_copied_lines_emit_nothing(self):
        copied, _ = fork_lines()
        fx.append(self.path, "".join(copied))
        self.assertEqual(tr.collect(self.path, {}, "all")[0], [])

    def test_ordinary_session_with_its_own_request_session_id_is_untouched(self):
        fx.append(self.path, fx.user(1.0, "MARK-P") + fx.raw_assistant(
            2.0, "msg_o", fx.text("MARK-A"), usage(1, 1), "claude-opus-5", requestSessionId=fx.SESSION))
        events, _ = tr.collect(self.path, {}, "all")
        self.assertEqual([e["body"]["metadata"]["message_id"] for e in events if e["type"] == "generation-create"],
                         ["msg_o"])


class Hook(send.Base):
    def test_cost_reaches_langfuse_and_an_unknown_model_arrives_unpriced(self):
        server = self.server()
        main = self.transcripts / (fx.SESSION + ".jsonl")
        steps = [
            (main, fx.user(1.0, "MARK-P")),
            (main, fx.raw_assistant(2.0, "msg_k", fx.text("MARK-A"), usage(1000, 2000, 10000, 7000, 3000, 4000),
                                    "claude-opus-5")),
            (main, fx.user(3.0, "MARK-Q")),
            (main, fx.raw_assistant(4.0, "msg_u", fx.text("MARK-B"), usage(5, 5), "claude-unheard-of-9")),
        ]
        self.replay(main, steps)
        self.settle()
        gens = send.merged(server.events, "generation-create")
        known, unknown = gens[O("msg_k")], gens[O("msg_u")]
        self.assertAlmostEqual(known["costDetails"]["total"], 0.11875, places=10)  # see the first test above
        self.assertAlmostEqual(known["costDetails"]["cache_creation_input_tokens"], 0.05875, places=10)
        self.assertEqual(known["metadata"]["cost_basis"], "list-price estimate")
        self.assertNotIn("costDetails", unknown)
        self.assertTrue(unknown["metadata"]["unpriced"])


if __name__ == "__main__":
    unittest.main()
