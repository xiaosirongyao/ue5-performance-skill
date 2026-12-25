"""Run from the repository root with python -B -m unittest discover -s tests."""
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ue5-performance" / "scripts"))
from frame_stats import read_frames, summarize


class FrameStatsTests(unittest.TestCase):
    def test_sample(self):
        for phase, count, late in [(None, 332, 1), ("interaction", 162, 0), ("transition", 170, 1)]:
            with (ROOT / "examples" / "frames.csv").open(encoding="utf-8-sig") as stream:
                s = summarize(read_frames(stream, phase=phase), 60)
            self.assertEqual((s["n"], s["over"]), (count, late))
            if late:
                self.assertEqual((s["peak_row"], s["peak"]), (22, 25.7737))

    def test_published_action_chart(self):
        expected = {"melee": (11.859, 9.8576), "door": (10.5131, 9.3546),
                    "miss": (10.9773, 11.0493), "pickup": (10.8668, 9.3088)}
        for phase, pair in expected.items():
            for side, value in zip(("before", "after"), pair):
                path = ROOT / "examples" / f"actions-{side}.csv"
                with path.open(encoding="utf-8-sig") as stream:
                    self.assertAlmostEqual(summarize(read_frames(stream, phase=phase), 60)["p95"], value)

    def test_ue_footer_and_quoted_events(self):
        data = 'EVENTS,FrameTime\n"UI,open",8\n,20\nEVENTS,FrameTime\n[HasHeaderRowAtEnd],1\n'
        self.assertEqual(list(read_frames(io.StringIO(data))), [(1, 8), (2, 20)])

    def test_ue_large_event_and_extended_header(self):
        data = "EVENTS,FrameTime\n" + "x" * 200000 + ",7\n,9,1\nEVENTS,FrameTime,Extra\n"
        data += '[HasHeaderRowAtEnd],1,[unused],"a"b\n'
        self.assertEqual(list(read_frames(io.StringIO(data))), [(1, 7), (2, 9)])

    def test_exact_budget_and_percentiles(self):
        s = summarize(enumerate(range(1, 101), 1), 50)
        self.assertEqual((s["median"], s["p95"], s["p99"], s["over"]), (50.5, 95, 99, 80))

    def test_original_indices_and_custom_column(self):
        data = "ms,Phase\n7,A\n14,B\n8,B\n"
        self.assertEqual(list(read_frames(io.StringIO(data), "ms", "B")), [(2, 14), (3, 8)])

    def test_bad_inputs(self):
        for body in ["Other\n8", "FrameTime\n", "FrameTime,FrameTime\n2,3",
                     "FrameTime\nnan", "FrameTime\n0", "FrameTime\n-1",
                     "FrameTime\ninf", "FrameTime\nmissing", "a,FrameTime\n1"]:
            with self.assertRaises(ValueError):
                summarize(read_frames(io.StringIO(body)), 60)
        for fps in [0, -1, float("inf"), float("nan")]:
            with self.assertRaises(ValueError):
                summarize([(1, 8.0)], fps)
