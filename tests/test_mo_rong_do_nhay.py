"""Kiểm thử cho mo_rong.do_nhay_gio_yeu_cau (hướng 3)."""
import unittest
from collections import Counter
from dataclasses import replace
from fractions import Fraction

from mo_rong import do_nhay_gio_yeu_cau as H
from tsn_live import engine as E


def _key(f):
    return (f.flight_id, f.group_id, int(Fraction(str(f.requested_min)) // 60))


class TestSampling(unittest.TestCase):
    def test_sample_zero_is_original(self):
        for s in H.SCENARIOS:
            base = E._static(s)["bundle"].flights
            for v in H.VARIANTS:
                self.assertEqual(H.sample_flights(base, v, s, 0), tuple(base))

    def test_keeps_id_group_period(self):
        for s in H.SCENARIOS:
            base = E._static(s)["bundle"].flights
            for v in H.VARIANTS:
                for i in (1, 7):
                    smp = H.sample_flights(base, v, s, i)
                    self.assertEqual([_key(f) for f in smp], [_key(f) for f in base])
                    self.assertNotEqual([f.requested_min for f in smp], [f.requested_min for f in base])

    def test_deterministic_and_distinct(self):
        base = E._static("E1")["bundle"].flights
        a = H.sample_flights(base, "A_DEU_TRONG_KY", "E1", 3)
        self.assertEqual(a, H.sample_flights(base, "A_DEU_TRONG_KY", "E1", 3))
        self.assertNotEqual(a, H.sample_flights(base, "A_DEU_TRONG_KY", "E1", 4))
        self.assertEqual(a, H.sample_flights(base, "AT_DEU_TRONG_KY_XAO_TAU", "E1", 3))

    def test_cost_shuffle_within_group(self):
        for s in H.SCENARIOS:
            st = E._static(s)
            base = st["bundle"].flights
            new = H.sample_costs(base, st["costs"], "AT_DEU_TRONG_KY_XAO_TAU", s, 5)
            self.assertNotEqual(new, st["costs"])
            for g in {f.group_id for f in base}:
                ids = [f.flight_id for f in base if f.group_id == g]
                self.assertEqual(Counter(repr(st["costs"][x]) for x in ids), Counter(repr(new[x]) for x in ids))
            self.assertEqual(H.sample_costs(base, st["costs"], "A_DEU_TRONG_KY", s, 5), st["costs"])


class TestCohortAndBase(unittest.TestCase):
    def test_cohort_rule_reproduces_frozen(self):
        for s, n in (("E1", 113), ("E2", 112)):
            st = E._static(s)
            c = H.cohort_rule(st["bundle"])
            self.assertEqual(c, st["cohort"])
            self.assertEqual(len(c), n)

    def test_original_matches_engine(self):
        for s in H.SCENARIOS:
            st = E._static(s)
            r = H.evaluate(s, 12, st["bundle"].flights, st["costs"], st["cohort"])
            ref = E.solve(s, 12, 1, 1)["methods"]
            self.assertAlmostEqual(r["cost_emit"], ref[E.EMIT]["metrics"]["Cost_ctl"], places=6)
            self.assertAlmostEqual(r["cost_rate"], ref[H.RATE]["metrics"]["Cost_ctl"], places=6)
            self.assertAlmostEqual(r["cost_need_star"], ref[H.NEED_STAR]["metrics"]["Cost_ctl"], places=6)
        self.assertAlmostEqual(H.evaluate("E1", 12, E._static("E1")["bundle"].flights,
                                          E._static("E1")["costs"], E._static("E1")["cohort"])["cost_emit"],
                               392955.966667, places=3)

    def test_small_chunk_complete(self):
        rows = H.run_chunk("E2", "B_DICH_PHA_NHOM", 2, capacities=(12,))
        self.assertEqual([r["sample"] for r in rows], [0, 1, 2])
        self.assertTrue(all(r["status"] == "COMPLETE" for r in rows))

    def test_engine_code_unchanged(self):
        self.assertEqual(E.code_sha256(), "137d03e78f0e03cf43339385d0db778085f9f67b74539f6bec2bbe049e3cb31f")


if __name__ == "__main__":
    unittest.main()
