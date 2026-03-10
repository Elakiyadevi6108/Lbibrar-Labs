import os
import argparse
from news_harvester import fetch_news, extract_article_data
from librarian_brain import filter_article, summarize_article
from prompts import FILTER_PROMPT, SUMMARIZATION_PROMPT

def main():
    parser = argparse.ArgumentParser(description="Librar Labs News Automation Tool")
    parser.add_argument("topic", type=str, help="The topic to research (e.g., 'Artificial Intelligence')")
    parser.add_argument("--limit", type=int, default=3, help="Number of articles to fetch")
    args = parser.parse_args()

    topic = args.topic
    print(f"Starting research on topic: {topic}...")

    articles = fetch_news(topic + " when:7d", limit=args.limit)
    
    if not articles:
        print("No articles found.")
        return

    report_content = f"# Research Report: {topic}\n\n"

    for i, article in enumerate(articles):
        print(f"\nProcessing article {i+1}/{len(articles)}: {article['title']}")
        
        # 1. Fetch Content
        article_data = extract_article_data(article['link'])
        content = article_data['content']
        if not content:
            print("  - Could not extract content. Skipping.")
            continue
            
        # 2. Filter Relevance
        print("  - Checking relevance...")
        relevance = filter_article(topic, article['title'], content[:1000], FILTER_PROMPT)
        
        if "IRRELEVANT" in relevance.upper():
            print(f"  - Article deemed irrelevant. Skipping.")
            continue
        
        print("  - Article is relevant. Summarizing...")

        # 3. Summarize
        summary_text = summarize_article(topic, article['title'], content[:3000], SUMMARIZATION_PROMPT)
        
        report_content += f"## {article['title']}\n"
        report_content += f"**Source:** {article['link']}\n\n"
        report_content += f"{summary_text}\n\n"
        report_content += "---\n\n"

    # Save Report
    filename = f"report_{topic.replace(' ', '_')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report_content)
    
    print(f"\nResearch complete! Report saved to {filename}")

if __name__ == "__main__":
    main()
