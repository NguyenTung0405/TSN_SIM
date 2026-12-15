"""Màn kể chuyện chỉ đọc lại số liệu của bộ giải. Kiểm bằng cách so mọi con số hiển thị với số tính độc lập từ cùng kết quả."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from beijing_emit import huang_experiments as hx
from beijing_emit.scenarios import get_scenarios
from beijing_emit.server import PAPER
from beijing_emit.solver import run
from emit_site import server as site
from tsn_live import engine as tsn_engine

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tests" / "story_derive_harness.mjs"


@unittest.skipUnless(shutil.which("node"), "cần node")
class StoryDeriveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scn = next(s for s in get_scenarios() if s["id"] == "recovery")
        cls.res = run(cls.scn)
        sc = {s["id"]: s for s in get_scenarios()}
        cls.proof_in = {"hand": {"scn": sc["hand"], "run": run(sc["hand"])},
                        "baffle": {"scn": sc["baffle-empty"], "run": run(sc["baffle-empty"])},
                        "huang": {"scn": sc["huang"], "run": run(sc["huang"])},
                        "paper": PAPER,
                        "oracle": site.oracle_summary(),
                        "tsn": json.loads(json.dumps(tsn_engine.solve("E1", 12, 1, 1))),
                        "tsnE2": json.loads(json.dumps(tsn_engine.solve("E2", 12, 1, 1))),
                        "inputs": json.loads(json.dumps(site.inputs_summary())),
                        "sens": site.sensitivity_summary(),
                        "s06": [hx.summarize_case(hx.run_case(s, i), s, i) for s, i in (
                            ("main", "main-24-28"), ("capacity", "capacity-25"), ("capacity", "capacity-28"),
                            ("capacity", "capacity-31"), ("duration", "duration-2"))],
                        "s06Bench": {"benchmark": {"status": "pass", "best": 200.0, "gap": 3.0, "matrices": 10, "complete": True,
                                                   "emit_globally_optimal": False}}}
        payload = {**cls.proof_in, "s06": json.loads(json.dumps(cls.proof_in["s06"]))}
        proc = subprocess.run(["node", str(HARNESS)], input=json.dumps({"scn": cls.scn, "run": cls.res, "proof": payload}),
                              capture_output=True, text=True, timeout=120, cwd=ROOT)
        assert proc.returncode == 0, proc.stderr
        cls.out = json.loads(proc.stdout)

    def m(self, name):
        return next(r for r in self.res["results"] if r["name"] == name)

    def test_headline_uses_the_solver_numbers(self):
        e, r = self.m("E-MIT")["metrics"], self.m("Rate-based")["metrics"]
        cost = round(abs(e["cost"] - r["cost"]) / r["cost"] * 100, 1)
        td = round(abs(e["td"] - r["td"]) / r["td"] * 100, 1)
        fmt = lambda v: str(v).replace(".", ",")
        self.assertIn(fmt(cost) + "%", self.out["headline"])
        self.assertIn(fmt(td) + "%", self.out["headline"])
        # chiều thay đổi phải đúng với dấu của số liệu
        self.assertEqual("giảm chi phí điều tiết" in self.out["headline"], e["cost"] < r["cost"])
        self.assertEqual("tăng tổng độ chậm" in self.out["headline"], e["td"] > r["td"])

    def test_allocation_matches_phase1(self):
        self.assertEqual(self.out["alloc"], self.m("E-MIT")["trace"][0]["allocations"])

    def test_candidate_grid_matches_phase2_counts(self):
        for g, c in zip(self.out["grids"], self.m("E-MIT")["trace"][1]["corridors"]):
            self.assertEqual(g["n"], c["raw_combinations"])
            self.assertEqual(g["feasible"], c["feasible_candidates"])

    def test_pruned_edges_match_phase3_statistics(self):
        g = self.out["graph"]
        self.assertTrue(g["match"])
        self.assertEqual(g["over"], self.m("E-MIT")["trace"][2]["stats"]["capacity_prunes"])
        self.assertEqual(g["chosen"], [s["candidate_index"] for s in self.m("E-MIT")["trace"][2]["chosen_path"]])

    def test_hour_counts_come_from_the_flights(self):
        tau = self.scn["tau"]
        for p, h in enumerate(self.out["hoursBad"]):
            n = sum(1 for f in self.scn["flights"] if f["etot"] // tau == p)
            self.assertEqual(h["n"], n)
            self.assertEqual(h["over"], max(0, n - h["cap"]))
        self.assertEqual([h["cap"] for h in self.out["hoursBad"]][:len(self.scn["capacities"])], self.scn["capacities"])
        self.assertTrue(all(h["cap"] == self.scn["normal_capacity"] for h in self.out["hoursGood"]))

    def test_delayed_count_matches_af_and_axis_covers_schedule(self):
        self.assertEqual(self.out["delayed"], self.m("E-MIT")["metrics"]["af"])
        last = max(f["ctot"] for r in self.res["results"] for f in r["flights"])
        self.assertGreater(self.out["axis"]["tmax"], last)

    def test_clock(self):
        self.assertEqual(self.out["clock"], ["20:00", "21:15"])

    # ───── chặng "Chứng minh" ─────
    def test_hand_splits_are_the_dp_value_tables(self):
        run_h = self.proof_in["hand"]["run"]
        sp = self.out["proof"]["splits"]
        vt = [t["values"] for t in run_h["results"][0]["trace"][0]["value_tables"]]
        for row in sp["rows"]:
            a, b = row["alloc"]
            self.assertEqual(a + b, sp["SC"])
            self.assertAlmostEqual(row["total"], vt[0][a] + vt[1][b], places=9)
        chosen = [r for r in sp["rows"] if r["chosen"]]
        self.assertEqual(len(chosen), 1)
        self.assertEqual(chosen[0]["alloc"], run_h["results"][0]["trace"][0]["allocations"])
        self.assertTrue(sp["consistent"])
        # số cách đúng bằng số ma trận quota mà máy kiểm độc lập đã liệt kê
        self.assertEqual(len(sp["rows"]), run_h["verification"]["global"]["matrices"])
        self.assertEqual(sp["chosenIsBest"], run_h["verification"]["global"]["emit_globally_optimal"])
        self.assertEqual(self.out["proof"]["handOracle"]["optimal"], run_h["verification"]["global"]["emit_globally_optimal"])

    def test_empty_candidate_case_reports_the_solver_status(self):
        e = self.out["proof"]["empty"]
        res = self.proof_in["baffle"]["run"]["results"][0]
        self.assertEqual(e["status"], res["status"])
        self.assertNotEqual(e["status"], "ok")
        want = [c["corridor"] for c in res["trace"][1]["corridors"] if c["feasible_candidates"] == 0]
        self.assertEqual(e["empties"], want)
        self.assertNotIn(3, e["phases"])          # pha 3 không chạy

    def test_paper_comparison_uses_table5_and_solver_numbers(self):
        c = self.out["proof"]["paper"]
        paper, res = self.proof_in["paper"], self.proof_in["huang"]["run"]
        for r in c["rows"]:
            m = next(x for x in res["results"] if x["name"] == r["key"])
            self.assertEqual(r["ourCost"], m["metrics"]["cost"])
            self.assertEqual(r["paperCost"], paper["table5"][r["key"]]["cost"])
            self.assertAlmostEqual(r["relDiff"], m["metrics"]["cost"] / paper["table5"][r["key"]]["cost"] - 1, places=12)
        self.assertEqual(c["matches"], all(abs(r["relDiff"]) < 0.005 for r in c["rows"]))
        self.assertAlmostEqual(c["maxAbsDiff"], max(abs(r["relDiff"]) for r in c["rows"]), places=12)
        worst = max(c["rows"], key=lambda r: abs(r["relDiff"]))
        self.assertEqual(c["maxAbsKey"], worst["key"])   # tên phương pháp trong phần Chi tiết
        # tổng số lượt mỗi giờ phải đúng bằng năng lực (24, 28) ở cả hai bên
        for r in c["rows"]:
            for q in (r["paperQuota"], r["ourQuota"]):
                self.assertEqual([sum(row[t] for row in q) for t in range(2)], paper["capacity"])
        self.assertTrue(c["capOk"])

    def test_huang_simulation_rows_are_the_solver_periods(self):
        sim = self.out["proof"]["sim"]
        scn, res = self.proof_in["huang"]["scn"], self.proof_in["huang"]["run"]
        self.assertEqual(sim["total"], len(scn["flights"]))
        self.assertEqual(sim["arrivalsTotal"], len(scn["flights"]))     # mọi chuyến được đếm đúng một giờ
        self.assertEqual(len(sim["methods"]), 3)
        for m in sim["methods"]:
            r = next(x for x in res["results"] if x["name"] == m["key"])
            self.assertTrue(m["costMatches"], m["key"])                 # cộng chi phí từng chuyến = chi phí bộ giải
            self.assertAlmostEqual(m["cum"][-1], r["metrics"]["cost"], places=3)
            self.assertEqual(sum(row["total"] for row in m["rows"]), r["metrics"]["served"])
            for row, per in zip(m["rows"], r["periods"]):
                self.assertEqual(row["backlog"], per["backlog"])
                self.assertEqual(row["cap"], per["capacity"])
                self.assertLessEqual(row["total"], row["cap"])           # không giờ nào vượt năng lực
            self.assertEqual(m["cum"], sorted(m["cum"]))                 # tích lũy không giảm

    def test_s06_rows_are_the_job_metrics(self):
        s06, cases = self.out["proof"]["s06"], self.proof_in["s06"]
        by = {c["id"]: c for c in cases}
        cost = lambda cid, name: next(m for m in by[cid]["methods"] if m["name"] == name)["metrics"]["cost"]
        self.assertEqual([r["id"] for r in s06["rows"]], ["capacity-25", "capacity-28", "capacity-31"])   # sắp theo trục x
        for r in s06["rows"]:
            for name in ("E-MIT", "Rate-based", "Need-based"):
                self.assertEqual(r["vals"][name], cost(r["id"], name))
            best = min(cost(r["id"], "Rate-based"), cost(r["id"], "Need-based"))
            self.assertAlmostEqual(r["gap"], cost(r["id"], "E-MIT") / best - 1, places=12)
        self.assertEqual(s06["summary"]["counted"], 3)
        self.assertEqual(s06["summary"]["lower"] + s06["summary"]["equal"] + s06["summary"]["higher"], 3)
        self.assertEqual(s06["summaryL"]["higher"], 3)             # quota của E-MIT biến động nhiều hơn: phải hiện, không giấu
        self.assertEqual(len(s06["mainRows"]), 1)
        self.assertEqual(len(s06["chart"]["series"]), 3)
        self.assertLess(s06["chart"]["lo"], min(r["vals"]["E-MIT"] for r in s06["rows"]))
        self.assertGreater(s06["chart"]["hi"], max(r["vals"]["Rate-based"] for r in s06["rows"]))

    def test_s06_tradeoff_is_the_job_metrics_not_invented(self):
        s06, cases = self.out["proof"]["s06"], self.proof_in["s06"]
        main = next(c for c in cases if c["id"] == "main-24-28")
        met = {m["name"]: m["metrics"] for m in main["methods"]}
        self.assertEqual([t["key"] for t in s06["tradeoff"]], ["cost", "af", "td", "ad", "load", "objective"])
        for t in s06["tradeoff"]:
            best = min(met["Rate-based"][t["key"]], met["Need-based"][t["key"]])
            self.assertEqual(t["emit"], met["E-MIT"][t["key"]])
            self.assertEqual(t["best"], best)
            if best > 0:
                self.assertAlmostEqual(t["gap"], met["E-MIT"][t["key"]] / best - 1, places=12)
            else:
                self.assertIsNone(t["gap"])
        gap = {t["key"]: t["gap"] for t in s06["tradeoff"]}
        self.assertLess(gap["cost"], 0)                              # E-MIT rẻ hơn về chi phí điều tiết
        self.assertGreater(gap["load"], 1)                           # nhưng quota biến động hơn gấp nhiều lần: phải hiện, không giấu
        self.assertTrue(all(t["gap"] is None for t in s06["tradeoffBroken"] if t["key"] == "cost"))   # thiếu lịch E-MIT -> chỗ trống, không phải 0

    def test_s06_missing_result_is_a_gap_not_zero(self):
        row = self.out["proof"]["s06"]["broken"][0]
        self.assertIsNone(row["vals"]["E-MIT"])
        self.assertIsNone(row["gap"])
        self.assertFalse(row["all"])
        self.assertIn("giới hạn", row["emitStatus"])

    def test_s06_csv_and_oracle(self):
        s06, cases = self.out["proof"]["s06"], self.proof_in["s06"]
        lines = s06["csv"].lstrip("\ufeff").split("\r\n")
        self.assertEqual(len(lines), 1 + 3 * len(cases))             # một dòng mỗi ca × phương pháp
        o = s06["oracle"]
        self.assertEqual((o["best"], o["gap"], o["emitJ"]), (200.0, 3.0, 203.0))
        self.assertAlmostEqual(o["gapPct"], 0.015, places=12)
        self.assertIs(o["emitOptimal"], False)

    def test_tsn_simulation_rows_are_the_engine_periods(self):
        sim, sol = self.out["proof"]["tsnSim"], self.proof_in["tsn"]
        self.assertEqual(sim["flights"], 144)
        self.assertEqual(len(sim["groups"]), 5)
        self.assertEqual(sum(sum(a) for a in sim["arrivals"]), sim["flights"])    # mọi chuyến đến trong các kỳ được vẽ
        self.assertEqual(sim["cap"][:sim["P"]], sol["scenario_info"]["capacities"][:sim["P"]])
        self.assertEqual(len(sim["methods"]), 3)
        for m in sim["methods"]:
            self.assertTrue(m["costMatches"], m["key"])                          # cộng chi phí từng chuyến = Cost_ctl của engine
            self.assertEqual(m["admittedTotal"], 144)
            for row in m["rows"]:
                self.assertLessEqual(row["total"], row["cap"])
                self.assertEqual(sum(row["admittedBy"]), row["total"])
            self.assertEqual(m["cum"], sorted(m["cum"]))
            key = {"E-MIT": "EMIT_HUANG_THREE_STAGE_RESTRICTED", "Rate-based": "RATE_HUANG_INTEGERIZED", "Need-based*": "NEED_SECTOR_SHARE_TSN_STAR"}[m["key"]]
            self.assertEqual(m["zeroAt"], sol["methods"][key]["metrics"]["backlog_zero_period"])   # kỳ hết tồn đọng (đếm từ 0) trùng engine; hình ghi +1
        self.assertGreaterEqual(sim["P"], 8)                                    # không cắt bớt kỳ còn hoạt động

    def test_tsn_compare_uses_engine_metrics(self):
        c, sol = self.out["proof"]["tsnCompare"], self.proof_in["tsn"]
        mm = {k: sol["methods"][k]["metrics"] for k in ("EMIT_HUANG_THREE_STAGE_RESTRICTED", "RATE_HUANG_INTEGERIZED", "NEED_SECTOR_SHARE_TSN_STAR")}
        e, r, n = mm["EMIT_HUANG_THREE_STAGE_RESTRICTED"], mm["RATE_HUANG_INTEGERIZED"], mm["NEED_SECTOR_SHARE_TSN_STAR"]
        self.assertAlmostEqual(c["costChange"], e["Cost_ctl"] / min(r["Cost_ctl"], n["Cost_ctl"]) - 1, places=12)
        self.assertAlmostEqual(c["jChange"], e["J"] / min(r["J"], n["J"]) - 1, places=12)
        self.assertEqual(c["lEmit"], e["L"])
        self.assertLess(c["costChange"], 0)                                      # cấu hình mặc định: E-MIT thấp hơn

    def test_tsn_sweep_matches_csv(self):
        import csv
        s = self.out["proof"]["tsnSweep"]
        with (ROOT / "tsn_live" / "outputs" / "SENSITIVITY_CAPACITY_E1_E2.csv").open(encoding="utf-8") as fh:
            raw = list(csv.DictReader(fh))
        by = {(r["scenario"], int(r["reduced_capacity"]), r["method"]): r for r in raw}
        self.assertEqual(s["n"] + s["skipped"], len({(a, b) for a, b, _ in by}))
        for r in s["rows"]:
            e, ra, ne = (by[(r["scenario"], r["capacity"], k)] for k in ("EMIT", "RATE", "NEED_STAR"))
            best = min(float(ra["Cost_ctl"]), float(ne["Cost_ctl"]))
            self.assertAlmostEqual(r["costChange"], float(e["Cost_ctl"]) / best - 1, places=12)
        self.assertEqual(s["lower"] + s["equal"] + s["higher"], s["n"])
        self.assertFalse(s["stale"])

    def test_oracle_rows_match_stored_files(self):
        o = self.out["proof"]["oracle"]
        files = sorted((ROOT / "tsn_live" / "outputs").glob("ORACLE_E*_cap*.json"))
        self.assertEqual(len(o["rows"]), len(files))
        by = {(r["scenario"], r["capacity"]): r for r in o["rows"]}
        for f in files:
            d = json.loads(f.read_text(encoding="utf-8"))
            r = by[(d["scenario"], d["capacity"])]
            self.assertAlmostEqual(r["emitGap"], d["emit_J"] / d["global_min_J"] - 1, places=12)
            self.assertAlmostEqual(r["emitGap"] * 100, d["emit_gap_pct"], places=6)
            self.assertAlmostEqual(r["baseGap"], min(d["rate_J"], d["need_star_J"]) / d["global_min_J"] - 1, places=12)
            self.assertEqual(r["plans"], d["plans_enumerated"])
            for k, src in (("optJ", "global_min_J"), ("emitJ", "emit_J"), ("rateJ", "rate_J"), ("needJ", "need_star_J")):
                self.assertEqual(r[k], d[src])   # bảng số 12 ca dùng đúng số trong file vét cạn
        self.assertEqual(o["exact"], sum(1 for r in o["rows"] if abs(r["emitGap"]) < 1e-9))
        self.assertAlmostEqual(o["maxEmit"], max(r["emitGap"] for r in o["rows"]), places=12)
        self.assertTrue(o["allComplete"])

    # ───── Tân Sơn Nhất: ai chịu cái giá, nguồn gốc đầu vào, kết quả chính ─────
    def _group_stats(self, sol):
        out = {}
        for key, m in sol["methods"].items():
            by = {}
            for f in m["flights"]:
                by.setdefault(f["group"], []).append(f["delay"])
            out[key] = {g: (sum(v) / len(v), max(v), len(v)) for g, v in by.items()}
        return out

    def test_tsn_groups_are_the_engine_flights(self):
        keys = ("EMIT_HUANG_THREE_STAGE_RESTRICTED", "RATE_HUANG_INTEGERIZED", "NEED_SECTOR_SHARE_TSN_STAR")
        for name, sol in (("tsnGroupsE1", self.proof_in["tsn"]), ("tsnGroups", self.proof_in["tsnE2"])):
            g, st = self.out["proof"][name], self._group_stats(sol)
            red = sol["scenario_info"]["reduced_periods"]
            self.assertEqual(g["scenario"], sol["request"]["scenario"])
            self.assertEqual(len(g["methods"]), 3)
            for m, key in zip(g["methods"], keys):
                for b in m["by"]:
                    mean, mx, n = st[key][b["g"]]
                    self.assertAlmostEqual(b["mean"], mean, places=9)
                    self.assertEqual(b["max"], mx)
                    self.assertEqual(b["n"], n)
                    self.assertEqual(b["quota"], [sol["methods"][key]["quota_plan"][p][b["g"]] for p in red])
                self.assertEqual(sum(b["n"] for b in m["by"]), sol["scenario_info"]["flight_count"])   # mọi chuyến, như mục 4.2.1 của báo cáo
            # nhóm "chịu thiệt nhất" đúng là nhóm có phần chờ thêm lớn nhất so với cách đối chứng tốt nhất của nhóm đó
            excess = {r["g"]: st[keys[0]][r["g"]][0] - min(st[k][r["g"]][0] for k in keys[1:]) for r in g["rows"]}
            self.assertEqual(g["worst"]["g"], max(excess, key=excess.get))
            zero = [b["g"] for b in g["methods"][0]["by"] if all(q == 0 for q in b["quota"])]
            self.assertEqual(g["zeroGroups"], zero)
            best = min(sol["methods"][k]["metrics"]["Cost_ctl"] for k in keys[1:])
            self.assertAlmostEqual(g["costChange"], sol["methods"][keys[0]]["metrics"]["Cost_ctl"] / best - 1, places=12)
        e2 = self.out["proof"]["tsnGroups"]
        self.assertTrue(e2["zeroGroups"])                    # E2: có nhóm bị hạn ngạch 0 ở kỳ suy giảm (phải hiện, không giấu)
        self.assertGreater(e2["worst"]["excess"], 0)

    def test_input_ledger_reads_the_input_files(self):
        import csv
        led, inp = self.out["proof"]["ledger"], self.proof_in["inputs"]
        self.assertEqual(led["unknown"], 0)
        self.assertEqual([c["kind"] for c in led["cols"]], ["paper", "assumed", "derived"])
        self.assertEqual(sum(len(c["items"]) for c in led["cols"]), len(inp["items"]))
        self.assertTrue(led["formulaOk"])
        item = {i["what"]: {v["label"]: v["value"] for v in i["values"]} for i in inp["items"]}
        info1, info2 = self.proof_in["tsn"]["scenario_info"], self.proof_in["tsnE2"]["scenario_info"]
        self.assertEqual(item["Năng lực phân khu ARR"]["bình thường"], info1["normal_capacity"])
        self.assertIn(12, item["Năng lực phân khu ARR"].values())
        self.assertEqual({k: v for k, v in item["Hạn ngạch tối đa mỗi nhóm (K)"].items()}, info1["group_caps"])
        self.assertEqual(item["Cầu mỗi kỳ theo nhóm (E1)"]["tổng"], info1["flight_count"])
        self.assertEqual(item["Kịch bản E2: cầu lệch"], info2["demand_by_group"])
        self.assertEqual(item["Nhóm chuyến dùng để tính chi phí"], {"E1": info1["cohort_count"], "E2": info2["cohort_count"]})
        contract = json.loads((ROOT / tsn_engine.CONTRACT_V2).read_text(encoding="utf-8"))["aircraft_proxy"]
        self.assertEqual(item["Cơ cấu tàu bay và số khách"], contract["counts"])
        self.assertEqual(item["Chi phí tàu bay mỗi giờ chậm"], {k: v["cost_per_hour"] for k, v in contract["physical_types"].items()})
        # đơn giá mỗi phút của từng chuyến trong engine trùng bảng nguồn gốc (theo loại tàu)
        per_min = set(item["Đơn giá chi phí chậm chuyến mỗi phút của từng chuyến"].values())
        self.assertEqual({round(f["rate_per_min"], 9) for f in self.proof_in["tsn"]["methods"]["EMIT_HUANG_THREE_STAGE_RESTRICTED"]["flights"]},
                         {round(v, 9) for v in per_min})
        # nhãn nguồn gốc lấy từ chính file
        with (ROOT / "data" / "capacity_by_period.csv").open(encoding="utf-8-sig") as fh:
            tags = {r["provenance"] for r in csv.DictReader(fh)}
        cap_item = next(i for i in inp["items"] if i["what"] == "Năng lực phân khu ARR")
        self.assertEqual(cap_item["tag"], " / ".join(sorted(tags)))
        self.assertEqual(cap_item["kind"], "assumed")
        self.assertTrue(all("Huang" in i["basis"] for i in inp["items"] if i["kind"] == "paper"))

    def test_key_findings_use_the_same_numbers_as_the_evidence_screens(self):
        f = {c["id"]: c for c in self.out["proof"]["findings"]}
        self.assertEqual(list(f), ["correct", "gain", "always", "price"])
        fmt = lambda v, d: f"{v:.{d}f}".replace(".", ",")
        c = self.out["proof"]["tsnCompare"]
        self.assertEqual(f["gain"]["big"], ("−" if c["costChange"] < 0 else "+") + fmt(abs(c["costChange"]) * 100, 1) + "%")
        w = self.out["proof"]["tsnSweep"]
        self.assertEqual(f["always"]["big"], f"{w['lower']}/{w['n']}")
        o = self.out["proof"]["oracle"]
        self.assertIn(f"đúng tối ưu ở {o['exact']}", " ".join(f["always"]["facts"]))
        g = self.out["proof"]["tsnGroups"]
        self.assertEqual(f["price"]["big"], f"{g['worst']['g']}: {round(g['worst']['emitMean'])} phút")
        sp = self.out["proof"]["splits"]
        self.assertEqual(f["correct"]["big"] == "Khớp", sp["chosenIsBest"] and sp["consistent"])
        self.assertIn(fmt(self.out["proof"]["paper"]["maxAbsDiff"] * 100, 0) + "%", " ".join(f["correct"]["facts"]))   # không giấu ca chưa tái lập
        for card in f.values():                                             # mỗi thẻ trỏ tới một màn bằng chứng có thật
            self.assertTrue(card["to"])
        self.assertEqual(len(self.out["proof"]["limits"]), 3)


class StoryWordingTests(unittest.TestCase):
    def test_scope_wording_stays_in_titles_and_captions(self):
        web = ROOT / "emit_site" / "web" / "story"
        proof = (web / "proof.js").read_text(encoding="utf-8")
        app = (web / "app.js").read_text(encoding="utf-8")
        self.assertIn("theo chi phí pha 1", proof)
        self.assertIn("tập ứng viên của thuật toán rỗng", proof)
        self.assertIn("chưa thể kết luận sai số tái lập", proof)
        self.assertIn("mô phỏng phân khu ARR Tân Sơn Nhất", app)
        tsn = (web / "tsn.js").read_text(encoding="utf-8")
        self.assertIn("không phải dữ liệu vận hành thực tế", tsn)       # luôn hiện ở màn đầu vào TSN
        self.assertIn("E-MIT biết thông tin từng chuyến", tsn)           # giới hạn đi kèm màn kết quả
        self.assertNotIn("trên dữ liệu Tân Sơn Nhất", app)
        summary = (web / "summary.js").read_text(encoding="utf-8")
        derive = (web / "derive.js").read_text(encoding="utf-8")
        self.assertIn("Phạm vi kết luận", summary)                       # giới hạn luôn đi cùng bốn thẻ kết quả
        self.assertIn("không phải số vận hành", derive)
        self.assertIn("không có ràng buộc công bằng", tsn)                # màn "ai chịu cái giá" nói rõ đây là tính chất của mô hình
        self.assertIn("không phải năng lực công bố", (ROOT / "emit_site" / "server.py").read_text(encoding="utf-8"))
        ids = set(re.findall(r"id: '([a-z-]+)'", tsn + (web / "proof.js").read_text(encoding="utf-8") + summary))
        self.assertTrue({"proof-hand", "tsn-result", "tsn-sweep", "tsn-groups"} <= ids)   # đích của các thẻ kết quả chính

    def test_tsn_keeps_short_legends_when_notes_are_off(self):
        html = (ROOT / "tsn_live" / "web" / "index.html").read_text(encoding="utf-8")
        css = (ROOT / "tsn_live" / "web" / "styles.css").read_text(encoding="utf-8")
        self.assertIn('class="legend-keep"', html)
        self.assertNotIn("legend-keep", css.split("Chú thích tắt")[1].split("@media")[0])  # không bị ẩn


if __name__ == "__main__":
    unittest.main()
