# YouTube Channel Dashboard

Pulls a channel's uploads from the YouTube Data API and shows them in a Dash dashboard, to see what makes a video do well from a data point of view.

**Try it without an API key:** the repo includes `dashboard/youtube.db` with 12 channels already fetched. Install the packages (step 1 of Setup), then [run the dashboard](#running-the-dashboard). You only need a key to fetch new channels or refresh the data.

## Pages

Pick a channel from the dropdown at the top; every page switches to it.

- **Overview**: KPI cards against the previous period, monthly totals and medians, uploads per month, typical length, like rate, breakout uploads
- **Compare Years**: one year against another, month by month
- **Top Videos**: best uploads by the chosen metric
- **Miscellaneous Stats**: upload times and days, length and view distributions, views vs likes, views vs length, days between uploads

Every page filters by content type (videos, shorts, VODs) and time period. The header shows the channel's icon, subscribers, total views, upload count and when its data was last fetched.

## Screenshots

### Overview
![Overview page](docs/screenshots/overview.png)

### Compare Years
![Compare Years page](docs/screenshots/compare.png)

### Top Videos
![Top Videos page](docs/screenshots/top_videos.png)

### Miscellaneous Stats
![Miscellaneous Stats page](docs/screenshots/misc.png)

## Setup

1. Create a virtual environment and install the packages:
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. To fetch data, get a YouTube Data API v3 key from the Google Cloud console and put it in a `.env` file at the project root:
   ```
   YOUTUBE_API_KEY=your_key_here
   ```

## Fetching data

List the channels to pull in `dashboard/channels.txt`, one handle per line, exactly as shown on the channel page. Lines starting with `#` are skipped:
```
@ludwig
# @schlattco   (already fetched, skipped this run)
@newchannel
```

Then run from the `dashboard` folder:
```powershell
cd dashboard
python fetch_all.py
```

For each channel this fetches every upload (`data.py`), cleans it (`clean_data.py`) and stores it in `dashboard/youtube.db` (SQLite). Re-running replaces a channel's old data.

To fetch a single channel without touching the list:
```powershell
python -c "from fetch_all import run_one; print(run_one('@newchannel'))"
```

**Quota:** the API allows 10,000 units a day. A channel costs about 1 unit per 25 uploads, so a 3,000-video channel is about 130 units. `fetch_all.py` re-fetches every listed channel, so `#` out the ones you don't need to refresh. If the quota runs out, the run stops and prints which channels were not fetched.

## Running the dashboard

```powershell
cd dashboard
python app.py
```

Then open http://127.0.0.1:8050. Ludwig is shown first; pick another channel from the dropdown. The dropdown is read when the app starts, so restart `app.py` after fetching new channels.

## Project layout

```
dashboard/
  app.py                Dash app: channel dropdown, header and stat cards
  pages/                one file per dashboard page
  fetch_all.py          fetch + clean + save every channel in channels.txt
  channels.txt          the channels to fetch
  data.py               fetch_channel(): YouTube API calls
  clean_data.py         clean() and split_types(): types, shorts/VOD flags
  utils/data_loader.py  SQLite storage: save(), load_data(), load_channel_stats(), data_as_of(), list_channels()
  utils/helpers.py      shared filters and UI pieces
  theme.py              chart styling
  youtube.db            the fetched data
```

## Status

The dashboard works for any channel fetched into the database.

Planned next:
- saving a snapshot on each fetch to track growth over time
- machine learning to model what the algorithm favours: which video traits go with more views
- short summaries of individual videos
