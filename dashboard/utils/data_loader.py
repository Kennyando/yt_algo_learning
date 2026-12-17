from functools import lru_cache
from pathlib import Path

import pandas as pd
import sqlite3
# resolve next to the dashboard folder so the app works no matter where it is launched from
DATA_DIR = Path(__file__).resolve().parent.parent

DB = DATA_DIR / "youtube.db" #path for the sql db

def save(stats, df):
    stats = {**stats, "fetched_at": pd.Timestamp.now(tz = "UTC")} #new dict
    df = df.assign(channel_id = stats['channel_id'])
    df = df.drop(columns="upload_date")
    with sqlite3.connect(DB) as con:
        #clear the memory for the old channel info
        try:
            con.execute("DELETE from videos WHERE channel_id = ?", (stats['channel_id'],)) #? is the placeholder for sql
            con.execute("DELETE from channels WHERE channel_id = ?", (stats['channel_id'],))
        except sqlite3.OperationalError:
            pass
        #now you can save into the sql table

        pd.DataFrame([stats]).to_sql(name = "channels", con = con, if_exists = "append", index = False)
        df.to_sql(name = "videos", con = con, if_exists = "append", index = False)
        


@lru_cache(maxsize=8)
def load_data(handle = "@ludwig"):
    """
    rebuilds the data from the sql table and reimplements the date time impacted cols
    """

    with sqlite3.connect(DB) as con:
        df = pd.read_sql("""SELECT v.* FROM videos v 
        JOIN channels c USING (channel_id)
        WHERE c.handle = ?""",
        con = con,params=(handle,))

        df["upload_time"] = pd.to_datetime(df["upload_time"], utc = True)
        df["upload_date"] = df["upload_time"].dt.date
        df["upload_month"] = pd.to_datetime(df["upload_month"])
        df["is_short"] = df["is_short"].astype(bool)


    return df


@lru_cache(maxsize=1)
def load_channel_stats(handle = "@ludwig"):
    """
    loads the general channel stats, total subs, views and upload counter
    """
    return pd.read_pickle(DATA_DIR / "ludwig_channel_stats.pkl")


@lru_cache(maxsize=1)
def data_as_of(handle = "@ludwig"):
    """
    when the data was last pulled from the API (pickle's modified time).
    used to hide the current, still-incomplete month from the monthly charts
    """
    return pd.Timestamp((DATA_DIR / "ludwig_data.pkl").stat().st_mtime, unit="s", tz="UTC")
