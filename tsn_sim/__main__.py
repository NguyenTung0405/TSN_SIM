"""Run with python -B -m tsn_sim; writes are restricted to TSN_SIM."""
import argparse
import json
import sys

from .io import check_output_file, export_schedule, inside_project, json_text, load_inputs, optimizer_readiness, read_quota_plan
from .scheduler import schedule


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scheduler = commands.add_parser("schedule", help="schedule an explicit quota JSON (engineering only)")
    scheduler.add_argument("--root", default=".")
    scheduler.add_argument("--quotas", required=True)
    scheduler.add_argument("--output", required=True)
    readiness = commands.add_parser("optimize", help="report E1 research-objective readiness; no surrogate optimization")
    readiness.add_argument("--root", default=".")
    readiness.add_argument("--output")
    args = parser.parse_args(argv)
    try:
        if args.command == "optimize":
            result = optimizer_readiness(load_root=args.root)
            if args.output:
                path = check_output_file(args.output)
                if not path.is_relative_to(inside_project(args.root) / "results/engineering_smoke"):
                    raise ValueError("optimizer status output must be under TSN_SIM/results/engineering_smoke")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json_text(result), encoding="utf-8", newline="\n")
            print(json_text(result), end="")
            return 2  # NOT_READY is deliberate, not a successful optimization.
        bundle = load_inputs(args.root)
        plan = read_quota_plan(args.quotas, bundle.config)
        metadata = json.loads(inside_project(args.quotas).read_text(encoding="utf-8"))
        result = schedule(bundle.config, bundle.flights, plan)
        data = export_schedule(bundle, plan, result, args.output, plan_id=metadata["plan_id"])
        print(json_text({k: data[k] for k in ("status", "research_status", "objective_status", "unfinished_count", "metrics")}), end="")
        return 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"INVALID_INPUT: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
