#!/usr/bin/env python3
"""Headless-browser check of the sample /harness:design options page.

Opens .harness-dev/fixtures/design-options-page/index.html in installed Chrome
(standard library only) in a viewport of exactly 390x844 and 1280x900 and proves the phone jump bar,
box height, Top, the option buttons, and the unchanged wide layout (FR44-FR46).
Page contract: #jump-bar holding buttons; .option[data-opt] each with
.option-header and .option-box.
"""

import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / ".harness-dev" / "fixtures" / "design-options-page"
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# The page under test is loaded in an iframe of exactly the requested size, so
# its viewport is exact (headless Chrome clamps its own window to ~500 px wide
# and takes height for window chrome). The probe runs in the outer harness page
# and measures inside the iframe via `window`/`document` bound to the frame.
HARNESS = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body style="margin:0">
<iframe id="frame" src="site/index.html" width="__W__" height="__H__"
        style="border:0;display:block"></iframe>
<script>
function probe(window, document) {
  var getComputedStyle = window.getComputedStyle.bind(window);
  var out = {};
  try {
    document.documentElement.style.scrollBehavior = 'auto';
    var bar = document.getElementById('jump-bar');
    var rect = function (el) {
      var r = el.getBoundingClientRect();
      return {top: r.top, bottom: r.bottom, left: r.left, right: r.right,
              width: r.width, height: r.height};
    };
    var opts = {};
    document.querySelectorAll('.option').forEach(function (o) {
      opts[o.dataset.opt] = o;
    });
    var maxY = function () {
      return document.documentElement.scrollHeight - window.innerHeight;
    };
    out.innerWidth = window.innerWidth;
    out.innerHeight = window.innerHeight;
    out.optionOrder = Object.keys(opts);
    var barStyle = bar ? getComputedStyle(bar) : null;
    out.bar = bar ? {display: barStyle.display, rect: rect(bar),
      buttons: Array.prototype.map.call(bar.querySelectorAll('button'),
        function (b) { return b.textContent.trim(); })} : null;
    out.headers = {}; out.boxes = {};
    Object.keys(opts).forEach(function (k) {
      out.headers[k] = rect(opts[k].querySelector('.option-header'));
      out.boxes[k] = rect(opts[k].querySelector('.option-box'));
    });
    if (window.innerWidth <= 600) {
      out.boxChecks = {};
      Object.keys(opts).forEach(function (k) {
        var b = opts[k].querySelector('.option-box');
        out.boxChecks[k] = {scrolls: b.scrollHeight > b.clientHeight,
                            height: b.getBoundingClientRect().height,
                            scrollHeight: b.scrollHeight,
                            clientHeight: b.clientHeight};
      });
      var barH = bar.getBoundingClientRect().height;
      out.barHeight = barH;
      // Bar stays in view after B's box and the page are scrolled to the bottom.
      opts.b.scrollIntoView({block: 'center', inline: 'center'});
      var bb = opts.b.querySelector('.option-box');
      bb.scrollTop = bb.scrollHeight;
      out.bScrollTop = bb.scrollTop;
      window.scrollTo(window.scrollX, maxY());
      out.barAfterScroll = rect(bar);
      out.scrollYAtBottom = window.scrollY;
      // Top from a scrolled state.
      window.scrollTo(0, maxY());
      out.scrollYBeforeTop = window.scrollY;
      var buttons = {};
      bar.querySelectorAll('button').forEach(function (b) {
        buttons[b.textContent.trim()] = b;
      });
      buttons['Top'].click();
      out.scrollYAfterTop = window.scrollY;
      // Each option button from a scrolled state.
      var names = {Current: 'current', A: 'a', B: 'b', C: 'c'};
      out.jumps = {};
      Object.keys(names).forEach(function (label) {
        window.scrollTo(0, maxY());
        buttons['Top'].click();
        window.scrollTo(0, maxY());
        var before = window.scrollY;
        buttons[label].click();
        var h = rect(opts[names[label]].querySelector('.option-header'));
        var br = rect(bar);
        out.jumps[label] = {scrollYBefore: before, scrollYAfter: window.scrollY,
          header: h, barBottom: br.bottom, gap: h.top - br.bottom,
          innerWidth: window.innerWidth, innerHeight: window.innerHeight};
      });
    }
    out.ok = true;
  } catch (e) {
    out.ok = false; out.error = String(e && e.stack || e);
  }
  return out;
}
window.addEventListener('load', function () {
  var f = document.getElementById('frame');
  var out;
  try {
    out = probe(f.contentWindow, f.contentDocument);
  } catch (e) {
    out = {ok: false, error: 'cannot reach the page in the frame: ' + String(e)};
  }
  var pre = document.createElement('pre');
  pre.id = 'probe-result';
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
});
</script>
</body></html>
"""


def find_chrome():
    env = os.environ.get("CHROME")
    if env and Path(env).exists():
        return env
    if Path(MAC_CHROME).exists():
        return MAC_CHROME
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


CHROME = find_chrome()


def run_probe(width, height):
    """Load the sample page in a width x height iframe and return the probe JSON."""
    page = FIXTURE / "index.html"
    if not page.exists():
        raise AssertionError(f"sample page missing: {page}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(FIXTURE, tmp / "site")
        harness = tmp / "harness.html"
        harness.write_text(HARNESS.replace("__W__", str(width)).replace("__H__", str(height)))
        proc = subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--no-first-run",
             "--no-default-browser-check", f"--user-data-dir={tmp / 'profile'}",
             "--allow-file-access-from-files", "--hide-scrollbars",
             f"--window-size={width + 100},{height + 300}",
             "--virtual-time-budget=5000", "--dump-dom", harness.as_uri()],
            capture_output=True, text=True, timeout=60)
    m = re.search(r'<pre id="probe-result">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        raise AssertionError(f"no probe result at {width}x{height}; chrome stderr:\n{proc.stderr}")
    return json.loads(html.unescape(m.group(1)))


class DesignOptionsPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if CHROME is None:
            reason = "no Chrome found: set CHROME to a Chrome/Chromium binary"
            print(f"SKIPPED browser checks: {reason}")
            raise unittest.SkipTest(reason)
        cls.narrow = run_probe(390, 844)
        cls.wide = run_probe(1280, 900)
        sizes = " and ".join(f"{r['innerWidth']}x{r['innerHeight']}"
                             for r in (cls.narrow, cls.wide))
        print(f"browser checks ran: {CHROME} at {sizes} (measured inner viewport)")

    def test_probes_ran_without_error(self):
        for r in (self.narrow, self.wide):
            self.assertTrue(r.get("ok"), r)

    def test_narrow_bar_shown_with_buttons_in_order(self):
        r = self.narrow
        self.assertEqual((r["innerWidth"], r["innerHeight"]), (390, 844), r)
        self.assertEqual(r["optionOrder"], ["current", "a", "b", "c"], r)
        bar = r["bar"]
        self.assertIsNotNone(bar, "no #jump-bar")
        self.assertNotEqual(bar["display"], "none", bar)
        self.assertGreater(bar["rect"]["width"], 0, bar)
        self.assertGreater(bar["rect"]["height"], 0, bar)
        self.assertEqual(bar["buttons"], ["Top", "Current", "A", "B", "C"], bar)

    def test_narrow_scrolling_boxes_shorter_than_screen_minus_bar(self):
        r = self.narrow
        limit = min(844, r["innerHeight"]) - r["barHeight"]
        scrolling = [k for k, v in r["boxChecks"].items() if v["scrolls"]]
        self.assertTrue(scrolling, f"no option box scrolls inside: {r['boxChecks']}")
        for k in scrolling:
            self.assertLess(r["boxChecks"][k]["height"], limit, (k, r["boxChecks"][k], limit))

    def test_narrow_bar_stays_in_view_after_scrolling_box_and_page(self):
        r = self.narrow
        self.assertGreater(r["bScrollTop"], 0, "B's box did not scroll inside")
        bar = r["barAfterScroll"]
        self.assertGreaterEqual(bar["top"], 0, r["barAfterScroll"])
        self.assertLessEqual(bar["bottom"], r["innerHeight"], r["barAfterScroll"])
        self.assertGreater(r["scrollYAtBottom"], 0, "page did not scroll")

    def test_narrow_top_returns_to_zero(self):
        r = self.narrow
        self.assertGreater(r["scrollYBeforeTop"], 0, r)
        self.assertEqual(r["scrollYAfterTop"], 0, r)

    def test_narrow_each_option_button_shows_header_below_bar(self):
        r = self.narrow
        self.assertEqual(sorted(r["jumps"]), ["A", "B", "C", "Current"], r["jumps"])
        for label, j in r["jumps"].items():
            h = j["header"]
            self.assertGreater(j["scrollYBefore"], 0, (label, j))
            self.assertGreaterEqual(h["left"], 0, (label, j))
            self.assertLessEqual(h["right"], j["innerWidth"], (label, j))
            self.assertLessEqual(h["bottom"], j["innerHeight"], (label, j))
            self.assertGreaterEqual(h["top"], j["barBottom"] - 0.5, (label, j))
            self.assertLessEqual(j["gap"], 40, (label, j))

    def test_wide_no_bar_and_options_side_by_side(self):
        r = self.wide
        self.assertEqual((r["innerWidth"], r["innerHeight"]), (1280, 900), r)
        bar = r["bar"]
        if bar is not None:
            self.assertTrue(bar["display"] == "none" or
                            bar["rect"]["width"] == 0 or bar["rect"]["height"] == 0, bar)
        self.assertEqual(r["optionOrder"], ["current", "a", "b", "c"], r)
        keys = r["optionOrder"]
        tops = [r["headers"][k]["top"] for k in keys]
        lefts = [r["headers"][k]["left"] for k in keys]
        box_tops = [r["boxes"][k]["top"] for k in keys]
        self.assertLessEqual(max(tops) - min(tops), 1, r["headers"])
        self.assertLessEqual(max(box_tops) - min(box_tops), 1, r["boxes"])
        self.assertEqual(lefts, sorted(set(lefts)), r["headers"])


if __name__ == "__main__":
    unittest.main()
