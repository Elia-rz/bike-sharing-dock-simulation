"""Behavioral checks: full/empty station queues and experiment accounting."""

import unittest

import simpy

from src.bike_station import SimulationConfig, _Station, run_experiment, simulate


class StationBehaviorTests(unittest.TestCase):
    def test_full_station_return_waits_until_rental(self):
        env = simpy.Environment()
        station = _Station(env, SimulationConfig(num_docks=1))
        env.process(station.return_bike())
        env.run(until=2)
        self.assertEqual(station.returned, 0)
        self.assertEqual(len(station.bikes.put_queue), 1)
        env.process(station.rent())
        env.run(until=3)
        self.assertEqual(station.returned, 1)
        self.assertEqual(station.return_waits, [2])
        self.assertEqual(len(station.bikes.items), 1)

    def test_empty_station_rental_times_out_and_is_cancelled(self):
        env = simpy.Environment()
        station = _Station(env, SimulationConfig(num_docks=1, initial_bikes=0))
        env.process(station.rent())
        env.run(until=6)
        self.assertEqual(station.abandoned, 1)
        self.assertEqual(len(station.bikes.get_queue), 0)
        env.process(station.return_bike())
        env.run(until=7)
        self.assertEqual(station.rented, 0)
        self.assertEqual(len(station.bikes.items), 1)

    def test_waiting_renter_served_before_deadline(self):
        env = simpy.Environment()
        station = _Station(env, SimulationConfig(num_docks=1, initial_bikes=0))
        env.process(station.rent())
        env.run(until=3)
        env.process(station.return_bike())
        env.run(until=6)
        self.assertEqual(station.rental_waits, [3])
        self.assertEqual(station.abandoned, 0)

    def test_conservation_reproducibility_and_bounds(self):
        for seed in range(6):
            config = SimulationConfig(num_docks=3, horizon_minutes=3000)
            result = simulate(config, seed)
            self.assertEqual(result, simulate(config, seed))
            m = result.metrics
            self.assertEqual(m["final_bikes"], 3 + m["completed_returns"] - m["completed_rentals"])
            self.assertEqual(m["rental_arrivals"], m["completed_rentals"] +
                             m["abandoned_rentals"] + m["pending_rentals"])
            self.assertEqual(m["return_arrivals"], m["completed_returns"] + m["pending_returns"])
            for row in result.observations:
                self.assertTrue(0 <= row["available_bikes"] <= 3)
                self.assertTrue(0 <= row["dock_occupancy"] <= 1)

    def test_capacity_summary_averages_every_replication(self):
        runs, summary = run_experiment([2, 4], replications=4, seed=9,
                                       horizon_minutes=3000)
        for row in summary:
            values = [r[row["metric"]] for r in runs
                      if r["num_docks"] == row["num_docks"] and r[row["metric"]] is not None]
            self.assertEqual(row["n"], len(values))
            if values:
                self.assertAlmostEqual(row["mean"], sum(values) / len(values))
                self.assertLessEqual(row["ci99_low"], row["mean"])
                self.assertGreaterEqual(row["ci99_high"], row["mean"])
        # Arrival schedules are matched across capacities, irrespective of queues.
        for i in range(4):
            self.assertEqual(runs[i]["rental_arrivals"], runs[i + 4]["rental_arrivals"])
            self.assertEqual(runs[i]["return_arrivals"], runs[i + 4]["return_arrivals"])

    def test_invalid_configuration_is_rejected(self):
        for kwargs in ({"num_docks": 0}, {"initial_bikes": 17},
                       {"rental_mean_minutes": 0}, {"horizon_minutes": float("nan")},
                       {"rental_patience_minutes": -1}):
            with self.assertRaises(ValueError):
                SimulationConfig(**kwargs)
        with self.assertRaises(ValueError):
            run_experiment(replications=1)


if __name__ == "__main__":
    unittest.main()
