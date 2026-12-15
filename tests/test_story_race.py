"""Màn "Hai cách chia chạy song song": đồng hồ chi phí cuối ngày phải bằng đúng chi phí chờ của bộ giải."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from tsn_live import engine as E

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "cần Node để chạy race.js")
class RaceSceneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sols = {k: E.solve(k, 12, 1, 1) for k in ("E1", "E2")}
        cls.sols = sols
        r = subprocess.run(["node", str(ROOT / "tests" / "race_harness.mjs")], input=json.dumps(sols),
                           capture_output=True, text=True, encoding="utf-8", check=True)
        cls.out = json.loads(r.stdout)

    def test_clock_ends_at_solver_cost(self):
        for k, o in self.out.items():
            for got, want, at_end in zip(o["endCost"], o["totals"], o["atEnd"]):
                self.assertAlmostEqual(got, want, places=6)
                self.assertAlmostEqual(at_end, want, places=6)      # phát lại đủ tới khi chuyến cuối được nhận

    def test_left_is_emit_right_is_better_comparator(self):
        for k, o in self.out.items():
            m = self.sols[k]["methods"]
            rate, need = m[E.RATE]["metrics"]["Cost_ctl"], m[E.NEED_STAR]["metrics"]["Cost_ctl"]
            self.assertEqual(o["names"][0], "E-MIT")
            self.assertAlmostEqual(o["totals"][0], m[E.EMIT]["metrics"]["Cost_ctl"], places=6)
            self.assertAlmostEqual(o["totals"][1], min(rate, need), places=6)
            self.assertEqual(o["n"], [144, 144])
        self.assertTrue(self.out["E1"]["same"])                    # E1: hai đối chứng cùng lịch
        self.assertEqual(self.out["E2"]["names"][1], "Need-based*")
        self.assertAlmostEqual(self.out["E1"]["gain"], 1 - 392955.966667 / 412106.0, places=4)

    def test_beats_quote_solver_numbers(self):
        o = self.out["E2"]
        texts = [b["text"] for b in o["beats"]]
        self.assertEqual(len(texts), 4)
        q = self.sols["E2"]["methods"][E.EMIT]["quota_plan"][2]
        zeros = [g for g in ("G1", "G2", "G3", "G4", "G5") if q[g] == 0]
        self.assertTrue(zeros and all(g in texts[1] for g in zeros))     # câu 2 nêu đúng luồng bị cắt về 0
        b3 = o["beats"][2]
        m = self.sols["E2"]["methods"]
        held = [sum(1 for f in m[k]["flights"] if f["requested"] <= b3["t"] < f["scheduled"]) for k in (E.EMIT, E.NEED_STAR)]
        self.assertEqual(b3["held"], held)
        self.assertIn(f"còn {held[0]} chuyến chờ", texts[2]); self.assertIn(f"còn {held[1]}", texts[2])
        # cùng cách đếm với Bảng 4.4 của báo cáo: chuyến đã yêu cầu mà chưa được tiếp nhận hết kỳ k
        import re
        k = int(re.search(r"Cuối kỳ (\d+)", texts[2]).group(1)); tau = self.sols["E2"]["scenario_info"]["tau_min"]
        rep = [sum(1 for f in m[key]["flights"] if f["requested"] < k * tau <= f["scheduled"]) for key in (E.EMIT, E.NEED_STAR)]
        self.assertEqual(held, rep)
        self.assertIn("21,4%", texts[3])

    def test_period_end_backlog_matches_report_table_4_4(self):
        """Báo cáo final, Bảng 4.4: E2 cuối kỳ 4 còn 16 (E-MIT) / 17 (Need-based*) / 19 (Rate-based)."""
        m = self.sols["E2"]["methods"]; tau = self.sols["E2"]["scenario_info"]["tau_min"]
        end = lambda key, k: sum(1 for f in m[key]["flights"] if f["requested"] < k * tau <= f["scheduled"])
        self.assertEqual([end(E.EMIT, 4), end(E.NEED_STAR, 4), end(E.RATE, 4)], [16, 17, 19])
        self.assertEqual([end(E.EMIT, 6), end(E.NEED_STAR, 6), end(E.RATE, 6)], [10, 14, 18])


if __name__ == "__main__":
    unittest.main()
