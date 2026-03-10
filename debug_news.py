import feedparser
import urllib.parse

def debug_fetch(topic):
    encoded_topic = urllib.parse.quote(topic)
    rss_url = f"https://news.google.com/rss/search?q={encoded_topic}&hl=en-US&gl=US&ceid=US:en"
    print(f"URL: {rss_url}")
    feed = feedparser.parse(rss_url)
    print(f"Total entries: {len(feed.entries)}")
    for i, entry in enumerate(feed.entries[:5]):
        print(f"{i+1}. {entry.title}")
        print(f"   Published: {entry.published}")
        print(f"   Link: {entry.link[:50]}...")

if __name__ == "__main__":
    print("--- Testing 'Tech News' ---")
    debug_fetch("Tech News")
    print("\n--- Testing 'Tech News when:1d' ---")
    debug_fetch("Tech News when:1d")
