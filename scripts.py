import os
from googleapiclient.discovery import build

youtube = build("youtube", "v3", developerKey=os.getenv("YOUTUBE_API_KEY"))
response = youtube.channels().list(part = "statistics", forHandle="@ludwig").execute()

print("Ludwig's subscribers:", response["items"][0]["statistics"]["subscriberCount"])