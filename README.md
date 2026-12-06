# Bike-Sharing Station Capacity Simulation

**Discrete-event simulation and Monte Carlo experiments for bike-sharing dock capacity.**

Developed by **Elia Rezaeian** for **SYS 611: Systems Modeling and Simulation**, Stevens Institute of Technology.

This project studies bike rentals and returns at the **Stevens - River Ter & 6th St** station in Hoboken, New Jersey. A finite-capacity station is modeled in Python with SimPy, then evaluated across **14-20 docks** using repeated stochastic simulations. Measures include rental abandonment, customer waiting times, queue lengths, and the fraction of docks occupied by bikes.

The repository includes the original course submission and a revised, reproducible implementation. The report recommends **16 docks**, but several issues in the submitted code affect that conclusion. The revised model corrects those issues; it does **not** establish a new optimal capacity. See [model review](docs/MODEL_REVIEW.md) for the changes and limitations.

![Revised capacity experiment with 100 replications per capacity](results/example/capacity_comparison.png)

*Example results from the revised implementation, using seed 42. Error bars are 99% confidence intervals for mean run-level performance, calculated separately for each capacity.*

## What is included

| Path | Purpose |
| --- | --- |
| [run_simulation.py](run_simulation.py) | Command-line entry point that saves tables and figures |
| [src/bike_station.py](src/bike_station.py) | Station model and Monte Carlo experiment |
| [notebooks/bike_station_analysis.ipynb](notebooks/bike_station_analysis.ipynb) | Guided, executed analysis using the revised model |
| [archive/original_final_project.ipynb](archive/original_final_project.ipynb) | Unmodified submitted notebook for reference |
| [docs/final_project_report.pdf](docs/final_project_report.pdf) | Unmodified course report |
| [data/input_validation.xlsx](data/input_validation.xlsx) | Original Excel distribution-fitting workbook |
| [data/interarrival_times.csv](data/interarrival_times.csv) | Portable export of observed interarrival durations |
| [results/example/](results/example/) | Executed 700-run experiment, figures, and configuration |
| [tests/test_simulation.py](tests/test_simulation.py) | Queue behavior, conservation, and reproducibility checks |

## Run locally

Use **Python 3.10 or newer**. Open Terminal inside this repository folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_simulation.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. The default experiment runs 100 replications for each capacity from 14 through 20 docks and saves outputs in `results/local/`. This directory is ignored by Git so your runs do not replace the shipped example.

For a smaller experiment with the same 31-day horizon:

```bash
python run_simulation.py --replications 10 --seed 42
```

To change the experiment:

```bash
python run_simulation.py --docks 16 18 20 --replications 100 --seed 123 --output results/my_experiment
python run_simulation.py --help
```

Parameters are supplied as command-line options, so you do not need to edit a configuration file. At least two replications are required to calculate confidence intervals.

### Open the notebook

```bash
python -m pip install -r requirements-notebook.txt
jupyter lab notebooks/bike_station_analysis.ipynb
```

The revised notebook uses 10 replications per capacity to keep exploration short. Change `REPLICATIONS` to 100 to match the shipped example. It imports the local model, so run it from a downloaded or cloned copy of the whole repository. The archived notebook is independent and retains its original installation cell and original behavior.

### Run checks

```bash
python -m unittest discover -s tests -v
```

## Model assumptions

| Parameter | Default | Meaning |
| --- | --- | --- |
| Dock capacities | 14-20 | Maximum number of bikes stored at the station |
| Initial inventory | Equal to dock capacity | Every run starts with a full station |
| Mean rental interarrival time | 56.92 minutes | Exponential mean, **not** arrivals per minute |
| Mean return interarrival time | 56.27 minutes | Exponential mean, **not** arrivals per minute |
| Simulation horizon | 44,640 minutes | 31 days |
| Rental patience | 5 minutes | An unserved renter leaves after waiting |
| Return patience | Unlimited | Riders wait for an empty dock |
| Observation interval | 10 minutes | Spacing of inventory and queue snapshots |
| Replications | 100 per capacity | Independent runs within each capacity |
| Base seed | 42 | Controls reproducible random arrival streams |

Rental and return arrivals are independent. A rental removes one bike; a return adds one bike only when space is available. This is an **open station model**: incoming returns are external demand and are not paired to trips originating at this station. Service is instantaneous once a bike or dock is available. There is no rebalancing, trip-duration model, weather effect, or time-of-day variation.

The same arrival streams are reused across dock capacities within each replication, enabling a matched comparison. Initial inventory also increases with capacity, so this experiment changes both dock count and starting bike count. It does not isolate the effect of adding empty docks.

## Outputs and interpretation

Each command-line experiment writes:

| File | Contents |
| --- | --- |
| `replications.csv` | One row per run, with capacity, replication seed, and performance measures |
| `capacity_summary.csv` | Mean and 99% Student's t confidence interval for each metric and capacity |
| `sample_trajectory.csv` | Ten-minute snapshots from one illustrative run at the first requested capacity |
| `run_metadata.json` | Parameters, seed, Python version, dependency versions, and illustrative-run metrics |
| `capacity_comparison.png` | Capacity comparison with confidence intervals |
| `sample_trajectory.png` | Bike inventory over time in the illustrative run |

Waiting-time means include **completed transactions only**. Customers still waiting at the horizon are counted as pending; their unfinished waits are excluded. Rental abandonment is reported separately. An empty CSV field means no completed observations were available for that metric. Queue and occupancy means use periodic snapshots; they are approximate time averages. Confidence intervals describe simulation uncertainty under these assumptions, not uncertainty in the estimated input distributions.

The JSON file records what was used for a run; it is not a file you need to configure. Supported dependency ranges are in `requirements.txt`, while `results/example/requirements-tested.txt` records the exact numerical and plotting package versions used for the shipped run.

## Input data and original findings

The report attributes its input data to March 2023 Citi Bike trip records. The supplied workbook contains sorted interarrival durations and distribution-fitting calculations; it does not include the raw trip records or timestamps. The simulation uses the rounded mean durations in the original notebook rather than reading Excel at runtime. See [data notes](data/README.md) for provenance, export details, and sample counts.

The report's 16-dock recommendation and historical validation intervals are retained as **original course findings**. They should be interpreted alongside the [review of the original implementation](docs/MODEL_REVIEW.md). No cost function, service target, or formal optimization criterion is imposed by the revised implementation.

## Author and reuse

Elia Rezaeian — Stevens Institute of Technology.

The original notebook, spreadsheet, and report are preserved for attribution and comparison. No open-source license has been selected for this repository; choose one before granting broader reuse rights. Source data retain their original provider's terms.

For upload instructions and suggested repository text, see [GITHUB_SETUP.md](GITHUB_SETUP.md).
