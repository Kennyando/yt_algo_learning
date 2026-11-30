from pathlib import Path

from googleapiclient.errors import HttpError

from data import fetch_channel
from clean_data import clean
from utils.data_loader import save

#text file with one channel handle per line, # lines are comments
channel_file = Path(__file__).resolve().parent/"channels.txt"

def read_channels():
    #opens the txt file and returns the handles, skipping blank lines and comments
    res = []
    with open(channel_file) as f:
        for line in f:
            line = line.strip() #drop the trailing \n
            if line and not line.startswith("#"):
                res.append(line)

    return res

def run_one(handle):
    #getting the data for a single channel
    stats, raw_df = fetch_channel(handle)
    dfs = clean(raw_df)
    save(stats, dfs['all']) # videos/shorts/vods are rebuilt from 'all' when loading

    return f"saved {len(raw_df)} videos for {handle}"

def main():
    handles = read_channels()
    done, failed = [], []

    for handle in handles:
        try:
            print(run_one(handle))
            done.append(handle)
        except HttpError as e:
            if "quotaExceeded" in str(e):
                print(f"quota used up, stopped before {handle}")
                break

            #catch other errors
            failed.append(handle)
            print(f"failed {handle}: {e}")
        except ValueError as e:
            #for not found
            failed.append(handle)
            print(f"unable to find {handle}: {e}")

    not_run = handles[len(done) + len(failed):]
    print(f"success: {len(done)}, failed: {failed}, not run: {not_run}")

if __name__ == "__main__":
    main()
