# Input data

## Supplied workbook

`input_validation.xlsx` is a byte-for-byte copy of the uploaded **Final Project-Input Validation.xlsx**. Its two sheets, `Rent ` (with a trailing space) and `Return`, contain sorted interarrival durations, log-likelihood calculations, fitted parameters, empirical/distribution cumulative probabilities, and charts. The report attributes the underlying trips to March 2023 Citi Bike data for Stevens - River Ter & 6th St.

## CSV export

`interarrival_times.csv` exports only numeric values in column A, starting at row 2, from each worksheet. It uses cached spreadsheet values (`data_only=True` in openpyxl); no formulas are recomputed. It does not export fitted values or charts.

| Column | Meaning |
| --- | --- |
| `arrival_type` | `rental` or `return` |
| `interarrival_minutes` | Observed interval in minutes, as recorded in the workbook |

| Arrival type | Exported intervals | Empirical mean (minutes) | Model default (minutes) |
| --- | --- | --- | --- |
| Rental | 784 | 56.922193877551024 | 56.92 |
| Return | 788 | 56.27157360406091 | 56.27 |

The observations are sorted and contain zero-minute intervals. They cannot reconstruct chronological demand or original timestamp precision. Do not treat the CSV row order as a trip sequence.

The report describes 785 historical rentals and 790 returns. An interarrival series normally has one fewer interval than events: the rental count is consistent with that relationship, while the supplied 788 return intervals do not fully explain 790 reported returns. The reason is not documented in the provided files. No missing records were invented or added.

The workbook labels its exponential fitted parameter “Lambda,” but the value near 56 minutes is a **mean/scale**, not an arrival rate per minute. The revised model uses this mean interpretation, matching NumPy's exponential scale convention.

## Reproduction boundaries

The complete original trip dataset, timestamp filtering steps, and data preparation code were not supplied. They are not required to run the revised simulation, which uses the rounded mean durations above. The CSV supports inspection of the supplied evidence; it is not a live input to the default simulation.

To reproduce the CSV export using Python, install `openpyxl` in addition to the simulation dependencies and run this from the repository root:

```python
import csv
from openpyxl import load_workbook

workbook = load_workbook("data/input_validation.xlsx", read_only=True, data_only=True)
with open("data/interarrival_times.csv", "w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["arrival_type", "interarrival_minutes"])
    for sheet_name, label in [("Rent ", "rental"), ("Return", "return")]:
        sheet = workbook[sheet_name]
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if isinstance(row[0], (int, float)):
                writer.writerow([label, row[0]])
```

See the original report for the course project's data attribution. Source data remain subject to their provider's terms.
