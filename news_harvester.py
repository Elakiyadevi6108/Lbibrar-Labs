import feedparser
import requests
from bs4 import BeautifulSoup
import urllib.parse

def fetch_news(topic, limit=5):
    """
    Fetches news articles from Google News RSS based on a topic.
    """
    encoded_topic = urllib.parse.quote(topic)
    rss_url = f"https://news.google.com/rss/search?q={encoded_topic}&hl=en-US&gl=US&ceid=US:en"
    
    print(f"Fetching news for topic: {topic} from {rss_url}")
    feed = feedparser.parse(rss_url)
    
    articles = []
    for entry in feed.entries[:limit * 2]: # Fetch more to allow better sorting
        articles.append({
            'title': entry.title,
            'link': entry.link,
            'published': entry.published,
            'summary': entry.summary
        })
    
    # Sort by published date descending if possible
    try:
        from time import mktime
        articles.sort(key=lambda x: mktime(feedparser.parse(x['published']).get('published_parsed', (0,0,0,0,0,0,0,0,0))), reverse=True)
    except:
        pass

    return articles[:limit]

def extract_article_data(url):
    """
    Extracts the main text content and lead image from a given URL.
    """
    try:
        response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 1. Extract Lead Image
        image_url = None
        # Try OpenGraph first
        og_image = soup.find("meta", property="og:image")
        if og_image:
            image_url = og_image.get("content")
        
        # Fallback to Twitter cards
        if not image_url:
            tw_image = soup.find("meta", name="twitter:image")
            if tw_image:
                image_url = tw_image.get("content")
                
        # Fallback to first large-ish image if still none
        if not image_url:
            for img in soup.find_all("img"):
                if img.get("src") and (img.get("src").startswith("http") or img.get("src").startswith("//")):
                    # Simple heuristic: skip small icons
                    if img.get("width") and int(img.get("width", 0)) > 200:
                        image_url = img.get("src")
                        break
        
        if image_url and image_url.startswith("//"):
            image_url = "https:" + image_url

        # 2. Extract Video Links (YouTube/Vimeo)
        video_url = None
        # Try finding iframes first
        for iframe in soup.find_all("iframe"):
            src = iframe.get("src", "")
            if "youtube.com/embed/" in src or "player.vimeo.com" in src:
                if src.startswith("//"):
                    video_url = "https:" + src
                else:
                    video_url = src
                break
        
        # Fallback to checking for youtube links in the page
        if not video_url:
            yt_link = soup.find("a", href=lambda x: x and "youtube.com/watch" in x)
            if yt_link:
                video_url = yt_link['href']

        # 3. Extract Text Content
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
            script.decompose()
            
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return {
            "content": text[:15000],
            "image": image_url,
            "video": video_url
        }
        
    except Exception as e:
        print(f"Error extracting data from {url}: {e}")
        return {"content": None, "image": None, "video": None}

if __name__ == "__main__":
    # Test
    topic = "Artificial Intelligence"
    articles = fetch_news(topic, limit=2)
    for article in articles:
        print(f"Title: {article['title']}")
        print(f"Link: {article['link']}")
        data = extract_article_data(article['link'])
        if data['content']:
            print(f"Content Preview: {data['content'][:100]}...")
            print(f"Image: {data['image']}")
            print(f"Video: {data['video']}")
        print("-" * 20)
