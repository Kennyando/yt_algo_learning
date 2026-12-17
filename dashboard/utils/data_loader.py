from functools import lru_cache
from pathlib import Path
from clean_data import split_types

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
def load_data(handle):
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
        df["is_vod"] = df["is_vod"].astype(bool)

    return split_types(df)


@lru_cache(maxsize=8)
def load_channel_stats(handle):
    """
    loads the general channel stats, total subs, views and upload counter from channels table
    """
    with sqlite3.connect(DB) as con:
        #use triple "" to do multi line queries
        df = pd.read_sql("""SELECT * FROM channels WHERE handle = ?""", con = con, params = (handle,))
        stats = df.iloc[0].to_dict() #only one row in the df after filtering to that channel
        if pd.isna(stats["subscriber_count"]):
            stats["subscriber_count"] = None

    return stats


@lru_cache(maxsize=8)
def data_as_of(handle):
    """
    when the data was last pulled from the API (from when fetch_all was used).
    used to hide the current, still-incomplete month from the monthly charts
    """
    with sqlite3.connect(DB) as con:
        df = pd.read_sql("""SELECT * FROM channels WHERE handle = ?""", con = con, params = (handle,))

    return pd.to_datetime(df.iloc[0]["fetched_at"], utc = True) #we use pd datetime in the app.py

def list_channels():
    """function that lists what channels we have in the db, so misqueries do not occur"""
    with sqlite3.connect(DB) as con:
        cursor = con.execute("SELECT handle, channel_title FROM channels ORDER BY channel_title")
        rows = cursor.fetchall()

    return [{"label": title, "value": handle} for handle,title in rows]

    #need a list of dictionaries for python dash

