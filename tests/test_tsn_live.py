"""Tests for the live layer. Run: python -B -m unittest tests.test_tsn_live -v

1. Base case reproduces the frozen benchmark CSVs exactly (8 method x scenario cells).
2. An independent scheduler/cost/L recomputation (csv + Fractions only, no tsn_sim)
   agrees with the engine for EVERY method over the whole capacity range.
3. HTTP API: success, validation errors, traversal rejection.
"""
import csv
import json
import threading
import unittest
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

from tsn_live import engine, server

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "E1": dict(flights="data/flights_E1_timing_provisional_144.csv",
               cost="data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
               cohort="data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
               frozen="results/step03_exploratory/STEP03_METHOD_METRICS_EXPLORATORY.csv"),
    "E2": dict(flights="data/e2/flights_E2_EXPLORATORY.csv",
               cost="data/e2/costs_E2_EXPLORATORY.csv",
               cohort="data/e2/control_cohort_E2_EXPLORATORY.csv",
               frozen="results/e2_exploratory/E2_METRICS_EXPLORATORY.csv"),
}
K = {"G1": 5, "G2": 5, "G3": 5, "G4": 4, "G5": 4}
TAU = 60


def rows(rel):
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def independent(scenario, plan):
    """FSFS on Eq.8 slots, cost over the frozen cohort, Eq.12 load. No tsn_sim."""
    fl = rows(FILES[scenario]["flights"])
    rate = {r["flight_id"]: Fraction(r["total_hourly_delay_cost_paper_units"]) / 60
            for r in rows(FILES[scenario]["cost"])}
    cohort = {r["flight_id"] for r in rows(FILES[scenario]["cohort"])}
    delay = {}
    for g in K:
        slots = []
        for j, q in enumerate(plan):
            slots += [Fraction(TAU * j) + Fraction(TAU * k, q[g]) for k in range(q[g])]
        slots.sort()
        mine = sorted((Fraction(r["requested_admission_min"]), r["flight_id"])
                      for r in fl if r["group_id"] == g)
        i = 0
        for a, fid in mine:
            while i < len(slots) and slots[i] < a:
                i += 1
            if i >= len(slots):
                return None
            delay[fid] = slots[i] - a
            i += 1
    cost = sum(rate[f] * delay[f] for f in cohort)
    L = sum((plan[3][g] - plan[2][g]) ** 2 + (K[g] - plan[3][g]) ** 2 for g in K)
    return float(cost), L, float(sum(delay[f] for f in cohort)), {f: delay[f] for f in cohort}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = {sc: engine.solve(sc, 12, 1, 1) for sc in ("E1", "E2")}


class TestFrozenReproduction(Base):
    def test_base_case_matches_frozen_benchmark(self):
        for sc in ("E1", "E2"):
            frozen = {r["method"]: r for r in rows(FILES[sc]["frozen"])}
            self.assertEqual(set(frozen), set(self.res[sc]["methods"]))
            for name, rec in self.res[sc]["methods"].items():
                m, f = rec["metrics"], frozen[name]
                self.assertEqual(m["Cost_ctl"], float(f["Cost_ctl"]), (sc, name))
                self.assertEqual(m["L"], int(f["L"]), (sc, name))
                self.assertEqual(m["J"], float(f["J"]), (sc, name))
                self.assertEqual(m["TD_ctl_min"], float(f["TD_ctl_min"]), (sc, name))

    def test_reference_flag_only_for_base_weights(self):
        self.assertTrue(engine.solve("E1", 12, 1, 1)["is_reference_case"])
        self.assertFalse(engine.solve("E1", 12, 1, 100)["is_reference_case"])
        self.assertFalse(engine.solve("E1", 10, 1, 1)["is_reference_case"])


class TestIndependentRecomputation(unittest.TestCase):
    def test_every_method_over_full_capacity_range(self):
        lo, hi = engine.CAPACITY_RANGE
        checked = 0
        for sc in ("E1", "E2"):
            for cap in range(lo, hi + 1):
                r = engine.solve(sc, cap, 1, 1)
                self.assertTrue(r["methods"][engine.EMIT]["status"] == "COMPLETE", (sc, cap))
                for name, rec in r["methods"].items():
                    if rec["metrics"] is None:      # invalid literal-Need plan: never scored
                        self.assertEqual(rec["status"], "INVALID_PLAN")
                        continue
                    plan = rec["quota_plan"]
                    for j in (2, 3):                # capacity is respected in reduced periods
                        self.assertLessEqual(sum(plan[j].values()), cap)
                    got = independent(sc, plan)
                    self.assertIsNotNone(got, (sc, cap, name))
                    m = rec["metrics"]
                    self.assertAlmostEqual(m["Cost_ctl"], got[0], places=6, msg=(sc, cap, name))
                    self.assertEqual(m["L"], got[1], (sc, cap, name))
                    self.assertAlmostEqual(m["TD_ctl_min"], got[2], places=9, msg=(sc, cap, name))
                    # excess vs the all-normal schedule of the same requests (replaces AF, decision 27/10)
                    normal = independent(sc, [dict(K) for _ in range(12)])[3]
                    ex = {f: got[3][f] - normal[f] for f in got[3]}
                    self.assertAlmostEqual(m["TD_excess_ctl_min"], float(sum(ex.values())), places=9, msg=(sc, cap, name))
                    self.assertEqual(m["AF_excess_ctl_count"], sum(v > 0 for v in ex.values()), (sc, cap, name))
                    self.assertEqual(m["cohort_size"], len(got[3]))
                    checked += 1
        self.assertGreater(checked, 100)

    def test_slots_account_for_every_scheduled_flight(self):
        for sc in ("E1", "E2"):
            rec = engine.solve(sc, 9, 1, 1)["methods"][engine.EMIT]
            used = [s["flight"] for s in rec["slots"] if s["flight"]]
            self.assertEqual(len(used), len(set(used)))
            self.assertEqual(len(used), sum(f["scheduled"] is not None for f in rec["flights"]))
            for f in rec["flights"]:       # per-flight cost = rate x delay (what the front end accrues)
                self.assertAlmostEqual(f["cost"], f["rate_per_min"] * f["delay"], places=6)

    def test_beta_changes_objective_not_scheduler(self):
        a = engine.solve("E1", 12, 1, 1)["methods"][engine.EMIT]
        b = engine.solve("E1", 12, 1, 1000)["methods"][engine.EMIT]
        self.assertLessEqual(b["metrics"]["L"], a["metrics"]["L"])    # larger beta never raises L
        self.assertGreaterEqual(b["metrics"]["Cost_ctl"], a["metrics"]["Cost_ctl"] - 1e-9)

    def test_snapshot_is_current_and_equals_live(self):
        snap_file = ROOT / "tsn_live" / "web" / "snapshot.js"
        text = snap_file.read_text(encoding="utf-8")
        snap = json.loads(text[text.index("=") + 1:].rstrip().rstrip(";"))
        for key in ("E1|12|1", "E2|8|1", "E1|20|1", "E2|12|300"):
            scn, cap, beta = key.split("|")
            live = engine.solve(scn, int(cap), 1, int(beta))
            rec = snap["full"][key]
            self.assertEqual(rec["provenance"]["code_sha256"], engine.code_sha256(), "snapshot is stale: rerun export_snapshot")
            self.assertNotIn("timing_ms", rec)
            for m in live["methods"]:
                self.assertEqual(rec["methods"][m].get("metrics"), live["methods"][m].get("metrics"), (key, m))
        for key in ("E1|4|1", "E2|22|1000", "E1|12|30"):
            scn, cap, beta = key.split("|")
            live = engine.solve(scn, int(cap), 1, int(beta))
            for m, v in snap["light"][key]["methods"].items():
                lm = live["methods"][m]["metrics"]
                self.assertEqual(v["metrics"], {k: lm[k] for k in ("Cost_ctl", "L", "J")}, (key, m))

    def test_cache_hit_is_reported(self):
        engine.solve("E2", 13, 1, 1)
        self.assertTrue(engine.solve("E2", 13, 1, 1)["cache_hit"])

    def test_bad_inputs(self):
        for args in (("E3", 12, 1, 1), ("E1", 3, 1, 1), ("E1", 23, 1, 1), ("E1", 12.5, 1, 1),
                     ("E1", 12, -1, 1), ("E1", 12, 1, 10 ** 6), ("E1", True, 1, 1)):
            with self.assertRaises(ValueError, msg=str(args)):
                engine.solve(*args)


class TestApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.make_server(0)
        cls.port = cls.srv.server_address[1]
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def get(self, path):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as r:
                return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers

    def test_solve_ok(self):
        code, body, _ = self.get("/api/solve?scenario=E2&capacity=10&beta=300")
        self.assertEqual(code, 200)
        d = json.loads(body)
        self.assertEqual(d["mode"], "LIVE_RECOMPUTED")
        self.assertEqual(d["request"], {"scenario": "E2", "reduced_capacity": 10, "alpha": 1, "beta": 300})
        self.assertIn(engine.EMIT, d["methods"])

    def test_validation_errors_are_400_json(self):
        for q in ("capacity=99", "capacity=abc", "scenario=X", "foo=1", "beta=nan"):
            code, body, _ = self.get("/api/solve?" + q)
            self.assertEqual(code, 400, q)
            self.assertIn("error", json.loads(body))

    def test_traversal_and_unknown(self):
        for p in ("/../engine.py", "/%2e%2e/engine.py", "/..%2f..%2ftsn_sim/emit.py", "/api/nope"):
            self.assertEqual(self.get(p)[0], 404, p)

    def test_meta(self):
        d = json.loads(self.get("/api/meta")[1])
        self.assertEqual(d["capacity"]["min"], engine.CAPACITY_RANGE[0])


if __name__ == "__main__":
    unittest.main()
