# Baghdad Data Pipeline

An automated ETL pipeline that records the weather in Baghdad every hour, with no server and no manual work. A GitHub Actions "robot" calls the Open-Meteo API, cleans the response with pandas and appends it to a CSV that lives in this repository. It has been collecting since 5 March 2026.

![Baghdad temperature, March to November 2026](weather_graph.png)

## How it works

```mermaid
flowchart LR
    A[GitHub Actions<br/>cron, every hour] --> B[extract.py]
    B -->|HTTP GET| C[(Open-Meteo<br/>current weather)]
    C -->|JSON| B
    B -->|pandas: flatten,<br/>add location, dedupe| D[baghdad_weather.csv]
    D -->|git commit + push| E[This repository]
    D --> F[visualize.py] --> G[weather_graph.png]
```

| Step | File | What happens |
|---|---|---|
| **Extract** | `extract.py` | Requests the current conditions for central Baghdad (33.3152 N, 44.3661 E) from Open-Meteo. |
| **Transform** | `extract.py` | Turns the JSON into a one-row pandas DataFrame and adds latitude, longitude and timezone so every row says where it came from. |
| **Load** | `extract.py` | Appends the row to `baghdad_weather.csv`, skipping it if that timestamp is already saved. |
| **Schedule** | `.github/workflows/weather_robot.yml` | Runs the script at minute 17 of every hour and commits the updated CSV back to the repo. |
| **Visualise** | `visualize.py` | Groups the readings by day (min, mean, max) and draws the chart above with a 7-day average. |

## The data so far

2,850 readings from 5 March to 18 November 2026 (259 days with data). Collection stopped there and started again on 31 December (see the lessons below).

| Month (2026) | Readings | Average °C | Highest °C | Lowest °C |
|---|---:|---:|---:|---:|
| March (from the 5th) | 447 | 17.5 | 24.8 | 7.7 |
| April | 494 | 21.9 | 33.2 | 12.1 |
| May | 368 | 28.1 | 43.4 | 16.0 |
| June | 254 | 35.7 | 48.4 | 25.3 |
| July | 371 | 38.1 | 48.2 | 29.9 |
| August | 514 | 39.1 | **48.9** | 28.3 |
| September | 184 | 34.1 | 45.3 | 25.1 |
| October | 157 | 28.0 | 40.2 | 20.5 |
| November (to the 18th) | 61 | 19.3 | 28.6 | 7.5 |

- Hottest reading: **48.9 °C at 14:30 on 12 August 2026**.
- About 60% of readings report a clear sky (WMO weather code 0).
- Averages are of the readings taken, not true daily means: the robot doesn't run at exactly the same hours every day (see below).

### Columns in `baghdad_weather.csv`

| Column | Meaning |
|---|---|
| `time` | Local time of the reading (Asia/Baghdad), ISO 8601 |
| `interval` | Seconds the reading covers (Open-Meteo updates current weather every 900 s) |
| `temperature` | Air temperature at 2 m, °C |
| `windspeed` | Wind speed at 10 m, km/h |
| `winddirection` | Wind direction, degrees |
| `is_day` | 1 during daylight, 0 at night |
| `weathercode` | WMO weather code (0 = clear, 1–3 = partly cloudy to overcast, 80+ = showers) |
| `latitude`, `longitude`, `timezone` | Where the reading is for |

## Run it yourself

```bash
pip install pandas requests matplotlib
python extract.py     # adds one reading to baghdad_weather.csv
python visualize.py   # redraws weather_graph.png from the whole CSV
```

To run the robot on demand, open **Actions → Hourly Weather ETL → Run workflow**.

## Lessons from eight months of running it

- **Scheduled GitHub Actions are best-effort.** "Every hour" turned into a median gap of 1.75 hours, with 97 gaps longer than 6 hours (the longest was 28 hours) and fewer runs per month from September on. For exact hourly data you would need a server or a paid scheduler; for a free pipeline, the gaps are the trade-off. The job now runs at minute 17, away from the start of the hour when GitHub is busiest.
- **Pinned versions expire.** On 18 November 2026 GitHub moved `ubuntu-latest` to Ubuntu 26.04, which has no build of Python 3.9, so every run failed at "Set up Python" and nothing was saved from 19 November to 30 December. The workflow now uses Python 3.13 and current versions of the checkout and setup-python actions.
- **Snapshots can repeat.** Two runs inside the same 15-minute window get the same reading; the loader now checks the timestamp before appending.

## Ideas for next steps

- Save the full hourly history from Open-Meteo's archive API alongside the live snapshots, to compare the two.
- Add air quality (PM2.5), which matters in Baghdad during dust storms.
- Publish the chart and a monthly summary on a small web page that rebuilds itself after each run.

---

Built by Fahed Alhanawi in Baghdad. Data: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0).
