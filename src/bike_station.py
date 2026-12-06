"""A finite-capacity, open bike-sharing station. All times are minutes."""

from dataclasses import dataclass
import math

import numpy as np
import simpy
from scipy import stats


@dataclass(frozen=True)
class SimulationConfig:
    num_docks: int = 16
    initial_bikes: int | None = None  # None starts the station full.
    rental_mean_minutes: float = 56.92
    return_mean_minutes: float = 56.27
    horizon_minutes: float = 44640.0  # 31 days
    rental_patience_minutes: float = 5.0
    observation_interval_minutes: float = 10.0

    def __post_init__(self):
        if not isinstance(self.num_docks, int) or isinstance(self.num_docks, bool) or self.num_docks < 1:
            raise ValueError("num_docks must be a positive integer")
        if self.initial_bikes is not None and (
            not isinstance(self.initial_bikes, int)
            or isinstance(self.initial_bikes, bool)
            or not 0 <= self.initial_bikes <= self.num_docks
        ):
            raise ValueError("initial_bikes must be an integer between zero and num_docks")
        for name in ("rental_mean_minutes", "return_mean_minutes", "horizon_minutes",
                     "observation_interval_minutes"):
            value = getattr(self, name)
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be positive and finite")
        if not math.isfinite(self.rental_patience_minutes) or self.rental_patience_minutes < 0:
            raise ValueError("rental_patience_minutes must be nonnegative and finite")

    @property
    def starting_bikes(self):
        return self.num_docks if self.initial_bikes is None else self.initial_bikes


@dataclass
class SimulationResult:
    metrics: dict
    observations: list[dict]


class _Station:
    def __init__(self, env, config):
        self.env = env
        self.config = config
        self.bikes = simpy.Store(env, capacity=config.num_docks)
        for _ in range(config.starting_bikes):
            self.bikes.put(1)
        self.rental_arrivals = 0
        self.return_arrivals = 0
        self.rented = 0
        self.returned = 0
        self.abandoned = 0
        self.rental_waits = []
        self.return_waits = []
        self.observations = []

    def rent(self):
        self.rental_arrivals += 1
        arrived = self.env.now
        # The context manager cancels a get request when patience expires.
        with self.bikes.get() as request:
            result = yield request | self.env.timeout(self.config.rental_patience_minutes)
            if request in result:
                self.rented += 1
                self.rental_waits.append(self.env.now - arrived)
            else:
                self.abandoned += 1

    def return_bike(self):
        self.return_arrivals += 1
        arrived = self.env.now
        # A full Store queues this put until a rental frees a dock.
        yield self.bikes.put(1)
        self.returned += 1
        self.return_waits.append(self.env.now - arrived)

    def arrivals(self, rng, mean, process):
        while True:
            yield self.env.timeout(rng.exponential(mean))
            self.env.process(process())

    def observe(self):
        while True:
            self.observations.append({
                "time_minutes": self.env.now,
                "available_bikes": len(self.bikes.items),
                "dock_occupancy": len(self.bikes.items) / self.config.num_docks,
                "rental_queue": len(self.bikes.get_queue),
                "return_queue": len(self.bikes.put_queue),
                "rented": self.rented,
                "returned": self.returned,
                "abandoned_rentals": self.abandoned,
            })
            yield self.env.timeout(self.config.observation_interval_minutes)

    def metrics(self):
        def mean_or_none(values):
            return float(np.mean(values)) if values else None

        return {
            "rental_arrivals": self.rental_arrivals,
            "return_arrivals": self.return_arrivals,
            "completed_rentals": self.rented,
            "completed_returns": self.returned,
            "abandoned_rentals": self.abandoned,
            "pending_rentals": self.rental_arrivals - self.rented - self.abandoned,
            "pending_returns": self.return_arrivals - self.returned,
            "final_bikes": len(self.bikes.items),
            "rental_service_fraction": (
                self.rented / self.rental_arrivals if self.rental_arrivals else None
            ),
            "mean_rental_wait_minutes": mean_or_none(self.rental_waits),
            "mean_return_wait_minutes": mean_or_none(self.return_waits),
            "sampled_mean_dock_occupancy": mean_or_none(
                [o["dock_occupancy"] for o in self.observations]
            ),
            "sampled_mean_rental_queue": mean_or_none(
                [o["rental_queue"] for o in self.observations]
            ),
            "sampled_mean_return_queue": mean_or_none(
                [o["return_queue"] for o in self.observations]
            ),
        }


def simulate(config=SimulationConfig(), seed=42):
    """Run [0, horizon), leaving unfinished customers pending at the cutoff."""
    rental_seed, return_seed = np.random.SeedSequence(seed).spawn(2)
    env = simpy.Environment()
    station = _Station(env, config)
    env.process(station.arrivals(np.random.default_rng(rental_seed),
                                config.rental_mean_minutes, station.rent))
    env.process(station.arrivals(np.random.default_rng(return_seed),
                                config.return_mean_minutes, station.return_bike))
    env.process(station.observe())
    env.run(until=config.horizon_minutes)
    return SimulationResult(station.metrics(), station.observations)


def run_experiment(dock_counts=range(14, 21), replications=100, seed=42, **config_overrides):
    """Compare capacities with matched arrival streams and independent replicates.

    A replication's seed is reused across capacities (common random numbers).
    Confidence intervals summarize run-level means separately for each capacity.
    """
    dock_counts = list(dock_counts)
    if not dock_counts or len(set(dock_counts)) != len(dock_counts):
        raise ValueError("dock_counts must be nonempty and unique")
    if not isinstance(replications, int) or isinstance(replications, bool) or replications < 2:
        raise ValueError("Use at least two replications for confidence intervals")
    configs = [SimulationConfig(num_docks=d, **config_overrides) for d in dock_counts]
    seeds = [int(s.generate_state(1)[0])
             for s in np.random.SeedSequence(seed).spawn(replications)]
    runs = []
    for config in configs:
        for i, trial_seed in enumerate(seeds, 1):
            result = simulate(config, seed=trial_seed)
            runs.append({"num_docks": config.num_docks, "replication": i,
                         "seed": trial_seed, **result.metrics})
    summary = []
    metric_names = [k for k in runs[0] if k not in ("num_docks", "replication", "seed")]
    for docks in dock_counts:
        selected = [r for r in runs if r["num_docks"] == docks]
        for name in metric_names:
            values = [r[name] for r in selected if r[name] is not None]
            mean = float(np.mean(values)) if values else None
            half_width = (float(stats.t.ppf(0.995, len(values) - 1) * stats.sem(values))
                          if len(values) > 1 else None)
            summary.append({
                "num_docks": docks, "metric": name, "n": len(values), "mean": mean,
                "ci99_low": mean - half_width if half_width is not None else None,
                "ci99_high": mean + half_width if half_width is not None else None,
            })
    return runs, summary
