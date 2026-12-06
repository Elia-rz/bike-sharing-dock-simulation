# Upload this project to GitHub

## Suggested repository details

**Name:** `bike-sharing-dock-simulation`

**Description:**

> SimPy discrete-event simulation and Monte Carlo analysis of bike-sharing station capacity, customer waiting times, queues, and rental abandonment. SYS 611 final project at Stevens Institute of Technology.

**Suggested topics:** `simulation`, `simpy`, `monte-carlo`, `discrete-event-simulation`, `bike-sharing`, `operations-research`, `python`.

## Browser upload

1. Extract the ZIP. Open the `bike-sharing-dock-simulation` folder.
2. Create a GitHub repository using the name and description above. Leave the automatic README, license, and gitignore options empty because the prepared folder already includes the relevant project files; no license has been selected.
3. Open the repository's upload-files page. Drag the **contents inside** the extracted project folder into the upload area, keeping its subfolders intact. The root `README.md` should appear directly at the repository root.
4. Use a commit message such as `Add SYS 611 bike-sharing simulation project`, then commit the upload.
5. Confirm that the README displays its example figure and that its notebook, report, and data links open.

The hidden `.gitignore` file may not be selected by a browser drag. On a Mac, press **Command + Shift + .** (period) inside the folder to show it, then include it in the upload. You can also use Git below, which includes it automatically.

Upload the extracted files, rather than the ZIP itself, so GitHub can display the README, code, and folders.

## Optional: upload with Git

Open Terminal inside the extracted project folder. Replace `YOUR_USERNAME` below with your GitHub username and create an empty repository on GitHub first.

```bash
git init
git add .
git commit -m "Add SYS 611 bike-sharing simulation project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/bike-sharing-dock-simulation.git
git push -u origin main
```

GitHub may request authentication. This folder has not been published and contains no embedded credentials or Git history.

## Which notebook should a visitor open?

Point visitors to `notebooks/bike_station_analysis.ipynb`, which uses the revised model and includes executed outputs. The submission in `archive/` is kept as a historical reference. Its original issues are explained in `docs/MODEL_REVIEW.md`.
