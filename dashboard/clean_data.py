import pandas as pd

def clean(df):
    for col in ['views', 'likes', 'comment_count']: #convert the cols to nums
        df[col] = pd.to_numeric(df[col])

    #clean duration col in iso 8601 standard, will become time delta
    df['duration'] = pd.to_timedelta(df['duration'])
    # in clean, before saving
    df['duration_seconds'] = df['duration'].dt.total_seconds().astype(int)
    df['duration_minutes'] = df['duration'].dt.total_seconds() / 60
    #clean upload time
    # raw API format: YYYY-MM-DDTHH:MM:SSZ (ISO 8601, UTC)
    # upload_time format: YYYY-MM-DD HH:MM:SS+00:00 (UTC) offset from utc(coordinated universal time)
    df['upload_time'] = pd.to_datetime(df['upload_time'])

    #make an upload hour,date col
    df['upload_date'] = df['upload_time'].dt.date
    df['upload_month'] = df['upload_time'].dt.to_period("M").dt.to_timestamp()
    df['upload_hour'] = df['upload_time'].dt.hour

    #make a column for shorts, max length is 3mins, exclude videos
    df['is_short'] = df['duration_seconds'] <= 90
    #clean old videos which are less than 90 secs, montages etc
    shorts_release_date = pd.Timestamp("2021-03-18", tz = "UTC")
    df.loc[(df['is_short'] == True) & (df['upload_time'] < shorts_release_date), 'is_short'] = False

    #rearrange column order
    df = df[['video_id', 'title', 'views', 'likes', 'comment_count', 'duration_seconds','duration_minutes', 'upload_time', 'upload_date','upload_month', 'upload_hour', 'is_short', 'is_vod','thumbnail_url','video_url']]

    #deal with overlap cases where the stream is less than 90s because of some announcement etc, anyway if it is a stream , it cannot be a short
    df.loc[(df['is_short'] == True) & (df['is_vod'] == True), 'is_short'] = False

    return split_types(df)

def split_types(df):
    #get dataframe of only his videos
    #& is normally a bitwise operator but it works in pandas to compare each row against each other like in this case, important to include parenthesis or else the False and is_vod will be grouped together 
    df_videos = df[(df['is_short'] == False) & (df['is_vod'] == False)]
    df_shorts = df[df['is_short'] == True]
    df_vods = df[df['is_vod'] == True]

    all_dfs = {
        'all' : df,
        'videos' : df_videos,
        'shorts' : df_shorts,
        'vods' : df_vods
    }
    return all_dfs

#for the most part less than 90 sec is a good indicator of it being a youtube short but there are some outliers, music videos, old school youtube with shorter videos
#print(df[(df['duration'] <= pd.Timedelta(minutes = 3)) & (df['duration'] > pd.Timedelta(seconds= 90))])