# Builtin Packages
import random
import re # Import regex for cleaning titles
from urllib3.util.retry import Retry
import time
# Third-Party Libraries
try:
    import feedparser
    import requests
    from requests.adapters import HTTPAdapter
# Use 'ImportError' for compatibility; it is the parent of 'ModuleNotFoundError'
except ImportError as error:
    # Corrected f-string usage and message formatting
    print(
        f"Oops! I'm missing a few programs that I need in order to work properly. "
        f"Could you please try typing 'python3 -m pip install feedparser requests' "
        f"to install the programs I need?\n\n"
        f"Here's the error log to help you troubleshoot:\n\n{error}"
    )

log = open("log.txt", "w")

class Podcast():
    def __init__(self, url):
        self.url = url
        self.feed = feedparser.parse(self.url)
        # FIX: Removed extra parenthesis and used self.feed
        self.title = self.feed['feed']['title'] 
        self.episodes = self.get_episode_urls()

    def get_episode_urls(self):
        """Gets the list of the five most recent episode URLs."""
        print("Getting Podcast Data...")
        feeds = []
        for entry in self.feed.entries: # [:5] means select five items in the list
            entry_title = entry.title
            # FIX: Removed extra parenthesis from entry.enclosures[0].href
            entry_url = entry.enclosures[0].href 
            log.write(f"Title: {entry_title}\nURL: {entry_url}\n")
            # FIX: Appending a single tuple (title, url)
            feeds.append((entry_title, entry_url)) 
        return feeds

    def download_episodes(self):
        # Create a session
        session = requests.Session()

        # Define a retry strategy
        retry_strategy = Retry(
            total=3,            # Retry up to 3 times
            backoff_factor=1,   # Wait 1s, then 2s, then 4s...
            status_forcelist=[429, 500, 502, 503, 504],  # Retry on these HTTP codes
        )

        # Mount the strategy for both HTTP and HTTPS
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        for episode in self.episodes:
            audio_title = episode[0]
            audio_url = episode[1]
            # Joined the list of characters into a single string
            audio_suffix = "".join(random.choices("0123456789", k = 8))
            # Clean the title for safe use in a filename
            clean_title = re.sub(r'[\\/:*?"<>|]', '_', audio_title)
            
            filename = f"{clean_title}_{audio_suffix}.mp3"
            print(f"Downloading {filename}")
            log.write(f"Downloading: {filename}\n") # Added newline for clarity
            
            try:
                with session.get(audio_url, stream=True) as response:
                    response.raise_for_status() # Raise exception for bad status codes
                    with open(filename, "wb") as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                time.sleep(20)
            except requests.exceptions.RequestException as e:
                log.write(f"Error downloading {audio_title}: {e}\n")

def get_urls_from_file():
    """Gets the URLs from the file ffeeds.txt. If there is no feeds.txt, then create a blank one."""
    pass
def main(urls):
    try:
        for url in urls:
            podcast = Podcast(url)
            podcast.download_episodes()
    finally:
        log.close()
