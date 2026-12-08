# YouTube Channel Dashboard

Pulls a channel's uploads from the YouTube Data API and shows them in a Dash dashboard, to see what makes a video do well from a data point of view.

## Pages

- **Overview**: KPI cards against the previous period, monthly totals and medians, uploads per month, typical length, like rate, breakout uploads
- **Top Videos**: best uploads by the chosen metric
- **Miscellaneous Stats**: upload times and days, length and view distributions, views vs likes, views vs length, days between uploads
- **Compare Years**: one year against another, month by month

Every page filters by content type (videos, shorts, VODs) and time period.

## Screenshots

![Overview page](docs/screenshots/overview.png)
![Top Videos page](docs/screenshots/top_videos.png)
![Miscellaneous Stats page](docs/screenshots/misc.png)
![Compare Years page](docs/screenshots/compare.png)

## Setup

1. Create a virtual environment and install the packages:
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   pip install dash plotly pandas python-dotenv google-api-python-client
   ```
2. Get a YouTube Data API v3 key from the Google Cloud console and put it in a `.env` file at the project root:
   ```
   YOUTUBE_API_KEY=your_key_here
   ```

## Fetching data

List the channels to pull in `dashboard/channels.txt`, one handle per line (`#` lines are comments):
```
@ludwig
```

Then run from the `dashboard` folder:
```powershell
cd dashboard
python fetch_all.py
```

For each channel this fetches every upload (`data.py`), cleans it (`clean_data.py`) and stores it in `dashboard/youtube.db` (SQLite). Re-running replaces a channel's old data.

**Quota:** the API allows 10,000 units a day. A channel costs about 1 unit per 25 uploads, so a 3,000-video channel is about 130 units. If the quota runs out, the run stops and prints which channels were not fetched.

## Running the dashboard

```powershell
cd dashboard
python app.py
```

Then open http://127.0.0.1:8050. It currently shows `@ludwig` (the default in `utils/data_loader.py`).

## Project layout

```
dashboard/
  app.py              Dash app, navbar and channel stat cards
  pages/              one file per dashboard page
  fetch_all.py        fetch + clean + save every channel in channels.txt
  data.py             fetch_channel(): YouTube API calls
  clean_data.py       clean() and split_types(): types, shorts/VOD flags
  utils/data_loader.py  save() and load_data(): SQLite storage
  utils/helpers.py    shared filters and UI pieces
  theme.py            chart styling
```

## Status

Moving from per-channel pickle files to one SQLite database.

Planned next:
- a channel picker in the dashboard
- saving a snapshot on each fetch to track growth over time
- machine learning to model what the algorithm favours: which video traits go with more views
- short summaries of individual videos
