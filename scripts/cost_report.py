"""What Claude has cost so far, per task, with a monthly estimate for SUBMISSION.md section 4.

Run: uv run python -m scripts.cost_report --runs-per-month 120
Reads logs/api_usage.csv, which gateway.ask() writes on every call. Replays cost nothing
and are left out of the averages.
"""

import argparse
import csv
from collections import defaultdict

import gateway

parser = argparse.ArgumentParser()
parser.add_argument("--runs-per-month", type=int, default=120)
args = parser.parse_args()

if not gateway.USAGE_LOG.exists():
    raise SystemExit("No calls logged yet on this laptop.")

per_task = defaultdict(list)
with gateway.USAGE_LOG.open(newline="") as f:
    for row in csv.DictReader(f):
        if row["mode"] == "live":
            per_task[(row["task"], row["model"])].append(row)

print(f"{'task':<24}{'model':<20}{'calls':>6}{'avg in':>9}{'avg out':>9}{'avg $':>11}")
run_cost = 0.0
for (task, model), rows in sorted(per_task.items()):
    avg_in = sum(int(r["input_tokens"]) for r in rows) / len(rows)
    avg_out = sum(int(r["output_tokens"]) for r in rows) / len(rows)
    avg_cost = sum(float(r["cost_usd"]) for r in rows) / len(rows)
    run_cost += avg_cost
    print(f"{task:<24}{model:<20}{len(rows):>6}{avg_in:>9.0f}{avg_out:>9.0f}{avg_cost:>11.6f}")
total = gateway.usage_totals()["cost_usd"]
print(f"\nTotal logged on this laptop: ${total:.4f}")
print(f"One run of every task once: about ${run_cost:.4f}")
print(
    f"Estimate at {args.runs_per_month} runs a month: about "
    f"${run_cost * args.runs_per_month:.2f} (a planning estimate from measured tokens)"
)
