#this will be where i get and store the data from youtube
from dotenv import load_dotenv
import os
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
from pprint import pprint

load_dotenv()
api_key = os.getenv("YOUTUBE_API_KEY")

#construct object to interact with the youtube api
youtube = build("youtube",'v3', developerKey = api_key)

#use youtube object to do function calls or class methods
#youtube.<resource>().<method>(<parameters>).execute()
#channels list
def fetch_channel(handle):
    response =youtube.channels().list(part = 'statistics,contentDetails,snippet',
                                  forHandle = handle,
                                  ).execute()
    if not response.get("items"):
        raise ValueError (f"no channel found for {handle}")
    
    #relatedPlaylists, uploads , items is a list with one item 
    upload_playlist_id = response['items'][0]['contentDetails']['relatedPlaylists']['uploads']

    next_page_token = None
    all_video_ids = []

    #raw channel stats for youtube card in the dashboard
    channel_stats_raw = response['items'][0]['statistics']
    channel_stats = {
        'channel_id': response['items'][0]['id'],
        'handle': handle,
        'channel_title': response['items'][0]['snippet']['title'],
        'channel_icon': response['items'][0]['snippet']['thumbnails']['default']['url'], #profile picture for the navbar
        'subscriber_count': int(channel_stats_raw['subscriberCount']) if 'subscriberCount' in channel_stats_raw else None,
        'total_view_count': int(channel_stats_raw['viewCount']),
        'video_count': int(channel_stats_raw['videoCount']),
    }

    #use while to parse through all uploads
    while True:
        playlist_items_request = youtube.playlistItems().list(
            part = 'snippet,contentDetails',
            playlistId = upload_playlist_id,
            maxResults = 50, #edit to 50 after the rest of the stuff works
            pageToken = next_page_token
        ) #http request object , when printed is giving the memory location in computer, need to execute to get the response

        playlist_items_response = playlist_items_request.execute() #this one actually returns the videos 

        #index into the video stats from this video is under id
        #storing video id and position into dictionary
        #api docs for playlist structure https://developers.google.com/youtube/v3/docs/playlistItems#resource
        #append the 50 into the list
        for item in playlist_items_response['items']:
            all_video_ids.append(item['contentDetails']['videoId'])

        #get next page token, get to get a dictionary value, if no next page token None is return
        next_page_token = playlist_items_response.get('nextPageToken')

        #break if no more page token not None = True
        if not next_page_token:
            break

    # need to batch the video id list to 50 each because the api will only take in 50 per call
    #need to get the video using video function, construct the object first
    #dict will give you the key, so id in this case will give the number and you need to index into the dictionary
    rows_data = [] #initialize list to store dict and then subsequently pass that as a pandas dataframe

    for i in range(0, len(all_video_ids), 50):
        chunk = all_video_ids[i:i+50]
        id_string = ','.join(chunk) #convert to string so can pass as a parameter

        video_stats = youtube.videos().list(
            part = 'snippet,statistics,contentDetails,LiveStreamingDetails',
            id = id_string
        )

        video_stats_response = video_stats.execute() #contains the batch of 50 videos

        for video in video_stats_response['items']:
            #items is a list with only one entry
            video_id = video['id']
            title = video['snippet']['localized']['title']
            views = video['statistics'].get('viewCount')
            likes = video['statistics'].get('likeCount')
            comment_count = video['statistics'].get('commentCount')
            duration = video['contentDetails']['duration']
            upload_time = video['snippet']['publishedAt']
            is_vod = 'liveStreamingDetails' in video
            thumbs = video['snippet']['thumbnails']
            thumbnail_url = (thumbs.get('high') or thumbs['default'])['url']

            #append to dictionary
            rows_data.append({
                'video_id': video_id,
                'title': title,
                'views': views,
                'likes': likes,
                'comment_count': comment_count,
                'duration': duration,
                'upload_time': upload_time,
                'is_vod': is_vod,
                'thumbnail_url': thumbnail_url,
                'video_url': f"https://www.youtube.com/watch?v={video_id}"
            })

    #convert to pd dataframe
    df = pd.DataFrame(rows_data)

    return channel_stats, df