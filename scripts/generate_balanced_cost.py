"""Generate an explicit, synthetic 128 A320 / 16 ATR72 TSN cost table.

Research-only assignment: 2 ATR72 per demand period with group totals
G1=4, G2=G3=G4=G5=3. Preserve all frozen E1 flight IDs and requests.
Do not edit the original mixed-cost file or source flight roster.
"""
from collections import Counter, defaultdict
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/research_cost_MIXED_A320_ATR72_144_V1_REVIEW.csv"
TARGET = ROOT / "data/research_cost_BALANCED_A320_ATR72_144_V2_REVIEW.csv"
# Declared research design: each period has two ATR72s. Rotated over groups.
PAIR_BY_PERIOD = {
    0: ("G1", "G2"),
    1: ("G3", "G4"),
    2: ("G5", "G1"),
    3: ("G2", "G3"),
    4: ("G4", "G5"),
    5: ("G1", "G2"),
    6: ("G3", "G4"),
    7: ("G5", "G1"),
}
GROUPS = ("G1", "G2", "G3", "G4", "G5")
EXPECTED_D = {"G1": 4, "G2": 4, "G3": 4, "G4": 3, "G5": 3}


def build():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns, rows = list(reader.fieldnames), list(reader)
    if len(rows) != 144 or len({r["flight_id"] for r in rows}) != 144:
        raise ValueError("Cannot assign costs to unexpected roster")
    by_period_group = defaultdict(list)
    for r in rows:
        by_period_group[(int(r["period_id"]), r["group_id"])].append(r)
    for p in range(8):
        for g in GROUPS:
            bucket = by_period_group[(p, g)]
            if len(bucket) != EXPECTED_D[g]:
                raise ValueError(f"Unexpected source demand in period {p} group {g}")
            bucket.sort(key=lambda row: (float(row["requested_admission_min"]), row["flight_id"]))
    chosen = set()
    occurrences = Counter()
    for p in sorted(PAIR_BY_PERIOD):
        for g in PAIR_BY_PERIOD[p]:
            # Rotate through demand positions across occurrences, not arbitrarily
            # assign all ATR72 to the first flight of each group/period.
            offset = GROUPS.index(g)
            rank = (occurrences[g] + offset) % EXPECTED_D[g]
            chosen.add(by_period_group[(p, g)][rank]["flight_id"])
            occurrences[g] += 1
    expect_group = {"G1": 4, "G2": 3, "G3": 3, "G4": 3, "G5": 3}
    if dict(occurrences) != expect_group or len(chosen) != 16:
        raise AssertionError("Synthetic group distribution incorrect")
    for r in rows:
        atr = r["flight_id"] in chosen
        r.update({
            "physical_type_assumed": "ATR72" if atr else "A320",
            "economic_cost_class_proxy": "L_ECONOMIC_PROXY_NOT_WAKE" if atr else "M_ECONOMIC_PROXY_NOT_WAKE",
            "aircraft_cost_per_hour_paper_units": "208" if atr else "2916",
            "passenger_count_assumed": "30" if atr else "150",
            "passenger_category_assumed": "ORDINARY_SYNTHETIC",
            "passenger_cost_per_person_hour_paper_units": "50",
            "total_hourly_delay_cost_paper_units": "1708" if atr else "10416",
            "cost_paper_units_per_delay_min": str(1708/60 if atr else 10416/60),
            "source_evidence": "Huang2019_Table3_Eq11_COST_PROXIES; researcher_approved_BALANCED_4_3_3_3_3; deterministic_ID_selection_synthetic",
            "approval_status": "BALANCED_GROUP_DISTRIBUTION_USER_APPROVED; ID_ALLOCATION_DETERMINISTIC_RESEARCH_RULE",
        })
    counts = Counter((r["group_id"],r["physical_type_assumed"]) for r in rows)
    for g in GROUPS:
        if counts[(g, "ATR72")] != expect_group[g]:
            raise AssertionError("Wrong group split")
    for p in range(8):
        if sum(r["physical_type_assumed"] == "ATR72" for r in rows if int(r["period_id"]) == p) != 2:
            raise AssertionError("Wrong period split")
    with TARGET.open("w", encoding="utf-8", newline="") as stream:
        wr = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    return TARGET


if __name__ == "__main__":
    print(build())
