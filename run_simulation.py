"""Run the capacity experiment: python run_simulation.py --help."""

import argparse
import csv
from dataclasses import asdict
import importlib.metadata
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.bike_station import SimulationConfig, run_experiment, simulate


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def comparison_figure(summary, destination):
    panels = [
        ("sampled_mean_dock_occupancy", "Occupied fraction of docks"),
        ("abandoned_rentals", "Rental customers leaving after 5 minutes"),
        ("mean_rental_wait_minutes", "Mean wait: served renters (minutes)"),
        ("mean_return_wait_minutes", "Mean wait: completed returns (minutes)"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    for ax, (metric, title) in zip(axes.flat, panels):
        rows = [r for r in summary if r["metric"] == metric and r["n"] > 1]
        ax.errorbar([r["num_docks"] for r in rows], [r["mean"] for r in rows],
                    yerr=[r["ci99_high"] - r["mean"] for r in rows],
                    marker="o", capsize=4, color="#245b78")
        ax.set(title=title, xlabel="Number of docks")
        ax.set_xticks(sorted({r["num_docks"] for r in summary}))
        ax.grid(alpha=0.2)
    fig.suptitle("Bike station capacity comparison | means and 99% confidence intervals")
    fig.savefig(destination, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docks", nargs="+", type=int, default=list(range(14, 21)))
    parser.add_argument("--replications", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--minutes", type=float, default=44640)
    parser.add_argument("--rental-mean", type=float, default=56.92,
                        help="Mean minutes between rental arrivals; not customers/minute")
    parser.add_argument("--return-mean", type=float, default=56.27)
    parser.add_argument("--output", type=Path, default=Path("results/local"))
    args = parser.parse_args()
    overrides = dict(horizon_minutes=args.minutes, rental_mean_minutes=args.rental_mean,
                     return_mean_minutes=args.return_mean)
    try:
        runs, summary = run_experiment(args.docks, args.replications, args.seed, **overrides)
    except ValueError as error:
        parser.error(str(error))
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "replications.csv", runs)
    write_csv(args.output / "capacity_summary.csv", summary)
    config = SimulationConfig(num_docks=args.docks[0], **overrides)
    single_run = simulate(config, seed=args.seed)
    write_csv(args.output / "sample_trajectory.csv", single_run.observations)
    manifest = {
        "implementation": "Revised model; see docs/MODEL_REVIEW.md",
        "base_seed": args.seed,
        "replications_per_capacity": args.replications,
        "dock_counts": args.docks,
        "base_config": asdict(config),
        "initialization": "Each station starts full; initial_bikes=None means num_docks.",
        "confidence_level": 0.99,
        "trajectory": {"num_docks": args.docks[0], "seed": args.seed,
                       "metrics": single_run.metrics},
        "python": platform.python_version(),
        "dependencies": {p: importlib.metadata.version(p)
                         for p in ("simpy", "numpy", "scipy", "matplotlib")},
    }
    (args.output / "run_metadata.json").write_text(json.dumps(manifest, indent=2) + "\n")
    comparison_figure(summary, args.output / "capacity_comparison.png")
    fig, ax = plt.subplots(figsize=(10, 3.5), constrained_layout=True)
    ax.step([r["time_minutes"] / 1440 for r in single_run.observations],
            [r["available_bikes"] for r in single_run.observations], where="post")
    ax.set(xlabel="Simulation day", ylabel="Available bikes",
           title=f"One seeded run with {config.num_docks} docks", ylim=(-0.5, config.num_docks + 0.5))
    fig.savefig(args.output / "sample_trajectory.png", dpi=170)
    plt.close(fig)
    print(f"Completed {len(runs)} runs. Results: {args.output.resolve()}")
    print("The original report's 16-dock recommendation has not been revalidated.")


if __name__ == "__main__":
    main()
