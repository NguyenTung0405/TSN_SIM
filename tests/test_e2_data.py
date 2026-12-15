"""EXPLORATORY_NOT_FINAL: frozen E2 design and tamper-rejection tests."""
import csv
import importlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]
LABEL = "EXPLORATORY_NOT_FINAL"
FILES = (
    "config/E2_SKEW_EXPLORATORY.json",
    "data/e2/flights_E2_EXPLORATORY.csv",
    "data/e2/costs_E2_EXPLORATORY.csv",
    "data/e2/control_cohort_E2_EXPLORATORY.csv",
    "data/e2/INPUT_MANIFEST.json",
)
SOURCES = (
    "config/scenario.json", "data/groups.csv", "data/capacity_by_period.csv",
    "data/flights_E1_timing_provisional_144.csv", "docs/STEP01_INPUT_HASH_LOCK.json",
    "config/research_contract_v1_REVIEW.json",
    "config/research_contract_v2_BALANCED_REVIEW.json",
    "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv",
    "data/control_cohort_TSNR3_FIXED113_REVIEW.csv",
)


def rows(blob):
    return list(csv.DictReader(io.StringIO(blob.decode("utf-8"))))


def remove_scratch(path):
    parent = (ROOT / "tmp/test_scratch").resolve()
    resolved = path.resolve()
    if resolved == parent or not resolved.is_relative_to(parent):
        raise ValueError("test cleanup target escaped its scratch parent")
    shutil.rmtree(path)


class TestE2Data(unittest.TestCase):
    def setUp(self):
        # Missing production support must be an explicit red assertion.
        self.assertIsNotNone(importlib.util.find_spec("tsn_sim.e2_data"),
                             "frozen E2 data layer is not implemented")
        self.e2 = importlib.import_module("tsn_sim.e2_data")
        parent = ROOT / "tmp/test_scratch"
        parent.mkdir(parents=True, exist_ok=True)
        self.scratch = parent / ("e2_data_" + uuid.uuid4().hex)
        self.scratch.mkdir()
        for relative in SOURCES:
            destination = self.scratch / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, destination)
        self.addCleanup(remove_scratch, self.scratch)

    def test_build_has_exact_skew_counts_and_unique_sorted_ids(self):
        artifacts = self.e2.build_inputs(self.scratch)
        self.assertEqual(set(artifacts), set(FILES))
        flights = rows(artifacts[FILES[1]])
        self.assertEqual([r["flight_id"] for r in flights],
                         [f"E2F{i:03}" for i in range(1, 145)])
        for j in range(8):
            self.assertEqual({g: sum(r["group_id"] == g and int(r["period_id"]) == j
                                    for r in flights) for g in ("G1", "G2", "G3", "G4", "G5")},
                             {"G1": 5, "G2": 5, "G3": 5, "G4": 2, "G5": 1})
        self.assertEqual([r["flight_id"] for r in flights
                          if r["group_id"] == "G1" and r["period_id"] == "0"],
                         ["E2F001", "E2F004", "E2F008", "E2F012", "E2F016"])
        self.assertEqual(artifacts, self.e2.build_inputs(self.scratch))
        self.assertFalse((self.scratch / FILES[0]).exists())

    def test_midpoint_offsets_ties_and_left_closed_period_boundaries(self):
        flights = rows(self.e2.build_inputs(self.scratch)[FILES[1]])
        self.assertEqual([(r["flight_id"], r["group_id"], float(r["requested_admission_min"]))
                          for r in flights[:7]],
                         [("E2F001", "G1", 4), ("E2F002", "G2", 5), ("E2F003", "G3", 6),
                          ("E2F004", "G1", 16), ("E2F005", "G4", 16),
                          ("E2F006", "G2", 17), ("E2F007", "G3", 18)])
        self.assertEqual(float(flights[-1]["requested_admission_min"]), 474)
        for r in flights:
            j = int(r["period_id"])
            self.assertTrue(j * 60 <= float(r["requested_admission_min"]) < (j + 1) * 60)
            self.assertEqual(r["timing_approval_status"], LABEL)

    def test_cost_assignment_matches_declared_rotation_and_economic_rates(self):
        data = self.e2.generate_e2(self.scratch)
        costs = rows((self.scratch / FILES[2]).read_bytes())
        selected = {r["flight_id"] for r in costs if r["physical_type_assumed"] == "ATR72"}
        self.assertEqual(selected, {"E2F001", "E2F006", "E2F022", "E2F028", "E2F045", "E2F050",
                                    "E2F062", "E2F069", "E2F085", "E2F090", "E2F101", "E2F102",
                                    "E2F113", "E2F125", "E2F129", "E2F142"})
        self.assertEqual(len(data.attributes), 144)
        for r in costs:
            atr = r["flight_id"] in selected
            attr = data.attributes[r["flight_id"]]
            self.assertEqual(attr.aircraft_per_hour, 208 if atr else 2916)
            self.assertEqual(attr.passenger_cohorts, ((30 if atr else 150, 50),))
            self.assertEqual(int(r["total_hourly_delay_cost_paper_units"]), 1708 if atr else 10416)
            self.assertIn("ECONOMIC_PROXY_NOT_WAKE", r["economic_cost_class_proxy"])
            self.assertEqual(r["approval_status"], LABEL)
        self.assertEqual({g: sum(r["group_id"] == g and r["physical_type_assumed"] == "ATR72"
                                for r in costs) for g in ("G1", "G2", "G3", "G4", "G5")},
                         {"G1": 5, "G2": 4, "G3": 4, "G4": 2, "G5": 1})
        for j in range(8):
            self.assertEqual(sum(int(r["period_id"]) == j and r["physical_type_assumed"] == "ATR72"
                                 for r in costs), 2)

    def test_cohort_uses_same_e2_normal_scheduler_and_hand_checked_carry_in(self):
        from tsn_sim.research_trial import freeze_cost_control_cohort
        data = self.e2.generate_e2(self.scratch)
        self.assertEqual(len(data.cohort), 112)
        self.assertEqual(data.cohort, frozenset(freeze_cost_control_cohort(data.bundle, 120)))
        pre = {f.flight_id for f in data.bundle.flights
               if f.flight_id in data.cohort and f.requested_min < 120}
        self.assertEqual(pre, {"E2F033", "E2F034", "E2F035", "E2F036"})
        self.assertEqual(data.contract["control_cohort"]["frozen_count"], 112)

    def test_e2_changes_demand_only_and_retains_normal_caps_horizon_weights(self):
        from tsn_sim.io import load_inputs
        source = load_inputs(self.scratch)
        data = self.e2.generate_e2(self.scratch)
        self.assertEqual(data.bundle.config, source.config)
        self.assertEqual(data.bundle.scenario["normal_sector_capacity_per_period"], 23)
        self.assertEqual(data.bundle.scenario["reduced_periods_zero_based"], [2, 3])
        self.assertEqual(data.bundle.scenario["total_evaluation_periods"], 12)
        self.assertEqual(data.contract["weights"]["alpha"], 1)
        self.assertEqual(data.contract["weights"]["beta"], 1)
        self.assertEqual(data.contract["research_status"], LABEL)
        self.assertNotIn("USER_APPROVED", (self.scratch / FILES[0]).read_text(encoding="utf-8"))

    def test_two_generations_preserve_every_frozen_byte_and_source_byte(self):
        before = {p: (self.scratch / p).read_bytes() for p in SOURCES}
        first = self.e2.generate_e2(self.scratch)
        frozen = {p: (self.scratch / p).read_bytes() for p in FILES}
        second = self.e2.generate_e2(self.scratch)
        self.assertEqual(first, second)
        self.assertEqual(frozen, {p: (self.scratch / p).read_bytes() for p in FILES})
        self.assertEqual(before, {p: (self.scratch / p).read_bytes() for p in SOURCES})
        self.assertEqual(first, self.e2.load_e2(self.scratch))

    def test_generate_rejects_differing_existing_input_before_writing_any_other(self):
        path = self.scratch / FILES[0]
        path.write_bytes(b"different\n")
        with self.assertRaises(ValueError):
            self.e2.generate_e2(self.scratch)
        self.assertEqual(path.read_bytes(), b"different\n")
        self.assertFalse((self.scratch / FILES[1]).exists())

    def test_load_does_not_regenerate_missing_frozen_data(self):
        with self.assertRaises(ValueError):
            self.e2.load_e2(self.scratch)
        self.assertFalse((self.scratch / FILES[0]).exists())

    def test_loader_rejects_modified_timing_cost_mapping_cohort_and_configuration(self):
        self.e2.generate_e2(self.scratch)
        for relative in FILES:
            with self.subTest(relative=relative):
                path = self.scratch / relative
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                try:
                    with self.assertRaises(ValueError):
                        self.e2.load_e2(self.scratch)
                finally:
                    path.write_bytes(original)

    def test_loader_rejects_tamper_even_if_manifest_hash_is_recomputed(self):
        import hashlib
        self.e2.generate_e2(self.scratch)
        manifest_path = self.scratch / FILES[4]
        original_manifest = manifest_path.read_bytes()
        replacements = {
            FILES[0]: (b'"G1": 5', b'"G1": 4'),
            FILES[1]: (b",4.0,", b",4.5,"),
            FILES[2]: (b"E2F001,G1", b"E2F004,G1"),
            FILES[3]: (b"E2F033", b"E2F032"),
        }
        for relative, (old, new) in replacements.items():
            with self.subTest(relative=relative):
                path = self.scratch / relative
                original = path.read_bytes()
                changed = original.replace(old, new, 1)
                self.assertNotEqual(original, changed)
                manifest = json.loads(original_manifest)
                manifest["artifact_sha256"][relative] = hashlib.sha256(changed).hexdigest()
                path.write_bytes(changed)
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                                                    indent=2) + "\n", encoding="utf-8", newline="\n")
                try:
                    with self.assertRaises(ValueError):
                        self.e2.load_e2(self.scratch)
                finally:
                    path.write_bytes(original)
                    manifest_path.write_bytes(original_manifest)

    def test_loader_rejects_same_group_period_economic_swap_with_updated_hash(self):
        import hashlib
        self.e2.generate_e2(self.scratch)
        path = self.scratch / FILES[2]
        records = rows(path.read_bytes())
        a, b = records[0], records[3]  # G1 period 0; one ATR and one A320.
        for column in records[0]:
            if column not in {"flight_id", "group_id", "period_id", "requested_admission_min"}:
                a[column], b[column] = b[column], a[column]
        target = io.StringIO(newline="")
        writer = csv.DictWriter(target, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
        changed = target.getvalue().encode("utf-8")
        path.write_bytes(changed)
        manifest_path = self.scratch / FILES[4]
        manifest = json.loads(manifest_path.read_bytes())
        manifest["artifact_sha256"][FILES[2]] = hashlib.sha256(changed).hexdigest()
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                                            indent=2) + "\n", encoding="utf-8", newline="\n")
        with self.assertRaises(ValueError):
            self.e2.load_e2(self.scratch)

    def test_loader_rejects_changed_caps_with_updated_config_hash(self):
        import hashlib
        self.e2.generate_e2(self.scratch)
        path = self.scratch / FILES[0]
        config = json.loads(path.read_bytes())
        config["scenario"]["normal_group_caps"]["G1"] = 4
        changed = (json.dumps(config, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
        path.write_bytes(changed)
        manifest_path = self.scratch / FILES[4]
        manifest = json.loads(manifest_path.read_bytes())
        manifest["artifact_sha256"][FILES[0]] = hashlib.sha256(changed).hexdigest()
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True,
                                            indent=2) + "\n", encoding="utf-8", newline="\n")
        with self.assertRaises(ValueError):
            self.e2.load_e2(self.scratch)

    def test_loader_rejects_source_hash_drift(self):
        self.e2.generate_e2(self.scratch)
        path = self.scratch / "config/research_contract_v2_BALANCED_REVIEW.json"
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaises(ValueError):
            self.e2.load_e2(self.scratch)

    def test_output_hardlinks_rejected_for_generate_and_load(self):
        self.e2.generate_e2(self.scratch)
        path = self.scratch / FILES[1]
        linked = self.scratch / "linked.csv"
        os.link(path, linked)
        for operation in (self.e2.generate_e2, self.e2.load_e2):
            with self.subTest(operation=operation.__name__), self.assertRaises(ValueError):
                operation(self.scratch)

    def test_symlink_parent_cannot_redirect_frozen_data(self):
        other = self.scratch / "redirected"
        other.mkdir()
        try:
            (self.scratch / "data/e2").symlink_to(other, target_is_directory=True)
        except OSError as exc:
            if os.name != "nt":
                raise
            # Directory junctions do not need Windows's symlink privilege.
            result = subprocess.run(["cmd", "/c", "mklink", "/J", str(self.scratch / "data/e2"), str(other)],
                                    capture_output=True)
            if result.returncode:
                self.skipTest("Windows symlink/junction unavailable: " + str(exc))
        with self.assertRaises(ValueError):
            self.e2.generate_e2(self.scratch)
        self.assertEqual(list(other.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
