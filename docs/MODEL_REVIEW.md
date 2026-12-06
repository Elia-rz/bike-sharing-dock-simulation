# Model review and changes

This document distinguishes the submitted SYS 611 work from the revised implementation added while preparing the repository. The original notebook, Excel workbook, and PDF are unchanged.

## Issues addressed in the revised implementation

| Area | Submitted notebook | Revised implementation |
| --- | --- | --- |
| Full-station returns | Acquires a separate dock resource, then calls `bike_store.put(1)` without yielding it. Returns can be counted before the bike enters the station. | Yields the finite-capacity Store's put event. A return completes only when space is available. |
| Return queue measurement | Observes `dock_resource.queue`, which does not capture the Store's pending puts. | Observes `Store.put_queue`, where full-station returns actually wait. |
| Monte Carlo averages | Overwrites scalar run metrics in each iteration and appends only the final iteration's values for each dock count. | Retains every replication and calculates per-capacity means across all runs. |
| Confidence intervals | Pools completed-bike counts across different capacities. The return interval also uses the rental sample's standard error and a rental label. | Computes each metric's interval separately for each capacity, using that metric's replicate values. |
| Waiting-time summaries | Averages snapshots of cumulative mean waits, which weights earlier customers repeatedly. | Calculates each run's mean directly from completed customer waits, then summarizes across replications. |
| Reproducibility | Uses unseeded, global NumPy randomness and shared state. Some observation lists are not reset in the Monte Carlo loop. | Uses isolated state, explicit seeds, and separate rental/return random streams per run. |
| Parameter names | `rent_rate` and `return_rate` are passed as exponential scale values. | Names explicitly state **mean interarrival minutes** to avoid confusing duration with arrival rate. |
| Horizon cutoff | Does not report unresolved requests explicitly. | Reports pending rental and return customers as well as completed and abandoned customers. |

The original arrival generator draws two independent exponentials, advances by the minimum, and resamples both. For memoryless exponential arrivals this is a valid competing-clock construction. Splitting it into independent rental and return generators is a clarity and reproducibility change, not a correction of the underlying exponential-arrival assumption.

## Findings that require re-evaluation

The PDF recommends 16 docks, reports near-full dock occupancy and no mean return queue, and quotes historical validation intervals. Those statements belong to the submitted analysis. Incorrect return handling and per-capacity averaging can materially affect these results. The revised outputs are new simulation results and do not reproduce or validate the report's recommendation.

In addition, a confidence interval for the expected simulated count is not a prediction interval for an observed monthly count. A historical value falling in a mean confidence interval is not, on its own, sufficient model validation. Raw timestamps, filtering code, and independent station occupancy measurements were not supplied, so the full input and output validation cannot be repeated here.

## Statistical conventions in the revised model

- Each capacity is evaluated using independent replication seeds. Within a replication, capacities share rental and return arrival streams (common random numbers).
- Intervals are two-sided, marginal 99% Student's t intervals for the **mean of run-level metrics**. No adjustment for multiple comparisons is applied. They are not simultaneous bounds, prediction intervals, or intervals for a paired difference between capacities.
- Nonnegative metrics can have a negative t-interval lower endpoint. Intervals are left untruncated so their calculation is transparent.
- Waiting-time averages exclude uncompleted waits and customers who abandon. An unavailable average is `None` in Python, `null` in JSON, and blank in CSV. The summary's `n` counts runs with a defined metric.
- Inventory, occupancy, and queue snapshots are collected every 10 minutes on `[0, horizon)`. Queue and occupancy means are sampled approximations, not event-integrated time averages.
- Customers still waiting at the horizon are not drained. Return waits can therefore be censored, especially at a station that starts full. Always consider pending returns alongside completed-return waits.
- With zero patience, immediately available inventory can still be served. If a return and a patience deadline occur at exactly the same time, SimPy's event order determines the outcome; continuous random arrival times make such ties probability zero in the default model.

## Modeling limits

1. Exponential arrivals use constant monthly mean durations. They omit daily patterns, bursts, seasonal effects, and parameter uncertainty. The workbook's distribution comparison is preserved as course work, not treated as a fresh goodness-of-fit validation.
2. Every station starts full. Larger capacity therefore comes with more starting bikes, which confounds dock and inventory effects. There is no warm-up period.
3. Incoming rentals and returns are external independent processes; there is no closed network, trip time, maintenance, or rebalancing model.
4. Returning riders wait indefinitely when a station is full rather than choosing another station. This can produce long return waits and growing queues.
5. Renting and docking take no modeled service time. Queue sizes have no upper limit.
6. The original code calls customers who wait and leave “balked.” More precisely, leaving after joining a queue is **reneging**. The revised code calls this **rental abandonment** while documenting the legacy terminology.
7. High dock occupancy means docks are occupied by parked bikes. It is not bike utilization and is not by itself a measure of good service: it can make returns difficult.
8. No objective function or operating cost is supplied. Capacity plots describe tradeoffs and do not automatically identify an optimum.

## Checks performed

Behavioral checks cover a returning rider waiting at a full station, rental abandonment and request cancellation, service before a patience deadline, bike conservation, inventory bounds, arrival accounting, repeatability, and aggregation across replications. An executed 100-replication-per-capacity experiment and an executed revised notebook are included. See `results/example/VALIDATION.md` for the recorded run.
