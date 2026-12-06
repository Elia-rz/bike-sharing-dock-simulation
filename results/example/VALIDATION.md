# Executed example and validation

This directory contains the revised model's executed capacity experiment: 100 replications for each of 14-20 docks, with a 31-day horizon and base seed 42. These outputs are separate from the course report's original results.

Reproduce from the repository root:

```bash
python run_simulation.py --output results/example
```

The command intentionally overwrites this example directory. Use the default command without `--output` to keep new runs in the ignored `results/local/` directory.

## Checks completed

- Six behavioral test cases passed using `python -m unittest discover -s tests -v`.
- The full CLI experiment completed 700 replications and wrote tables, figures, and metadata.
- All 700 rows satisfied bike conservation, capacity bounds, and rental/return customer accounting.
- Every capacity-summary metric had 100 defined replication values in this example.
- All six code cells in the revised notebook were executed sequentially in-process using Python, with real text outputs and Matplotlib figures captured into the notebook. The notebook passed nbformat validation. A live Jupyter kernel was unavailable in the preparation environment, so an interactive Jupyter session was not verified here.
- Local Markdown file/image links resolved successfully.
- The archived notebook, original report, and Excel workbook matched the supplied originals byte for byte.

These checks verify implementation behavior under the stated assumptions. They do not establish empirical model validity or confirm the original 16-dock recommendation.

## Selected results

Values below are means across 100 runs, rounded for readability. Full intervals and all measures are in `capacity_summary.csv`.

| Docks | Completed rentals | Abandoned rentals | Completed-return wait (minutes) | Pending returns at cutoff |
| --- | --- | --- | --- | --- |
| 14 | 766.85 | 15.19 | 760.94 | 25.95 |
| 15 | 767.51 | 14.53 | 747.24 | 25.49 |
| 16 | 768.15 | 13.89 | 734.92 | 25.06 |
| 17 | 768.79 | 13.25 | 723.31 | 24.66 |
| 18 | 769.43 | 12.61 | 712.35 | 24.26 |
| 19 | 770.05 | 11.99 | 702.72 | 23.88 |
| 20 | 770.63 | 11.41 | 695.12 | 23.53 |

Long return waits reflect the full initial inventory and unlimited patience for external returning riders. Completed waits omit unfinished waits. This is a modeling assumption to reconsider before using the model for operational decisions.

The example's illustrative trajectory uses **14 docks**, the first requested capacity, with seed 42. The revised notebook separately illustrates **16 docks** with seed 42. Both use the same model, but their trajectories differ because their capacities differ. The notebook's capacity comparison uses 10 replications per capacity by default, so its summary also differs from this 100-replication example.

## Runtime

Python 3.12.16; simpy 4.1.2, numpy 2.3.5, scipy 1.17.0, matplotlib 3.10.8.
