from news_harvester import fetch_news

def get_headlines(topic="Top Stories", limit=10):
    print(f"--- Fetching Headlines for: {topic} ---")
    articles = fetch_news(topic, limit=limit)
    if not articles:
        print("No headlines found.")
        return
    
    with open("headlines.txt", "w", encoding="utf-8") as f:
        for i, article in enumerate(articles):
            f.write(f"{i+1}. {article['title']}\n")
    print("Done writing to headlines.txt")

if __name__ == "__main__":
    get_headlines()
