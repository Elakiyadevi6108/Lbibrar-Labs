# Prompts for News Automation

FILTER_PROMPT = """
You are an expert news editor and researcher.
Your task is to determine if the following article content is truly relevant to the research topic: "{topic}".

Article Title: "{title}"
Article Content (excerpt):
{content_excerpt}

Analyze the content strictly.
If the article is relevant and provides substantial information, respond with "RELEVANT".
If the article is off-topic, promotional, irrelevant, or too brief/vague, respond with "IRRELEVANT".
Do not provide any other text.
"""

SUMMARIZATION_PROMPT = """
You are a professional research librarian and content analyst.
Please create a comprehensive summary of the following article for a client researching "{topic}".

Article Title: "{title}"
Article Content:
{content}

Create a detailed, structured summary in Markdown format with the following sections:

### 📋 Executive Summary
A comprehensive 4-6 sentence overview that captures the core narrative, the primary players, and the immediate significance.

### 🔍 Deep-Dive Narrative Explanation
Write 2-3 detailed paragraphs providing a thorough narrative explanation of the news item. 
- Explain the "What", "How", and especially the "Why" behind the event.
- Connect individual facts into a cohesive story.
- Explain technical or complex concepts in detail for a professional audience.

### 🔑 Key Takeaways & Granular Details
A detailed bulleted list (6-10 points) focusing on:
- Concrete data, statistics, and specific figures.
- Names of key organizations, individuals, and locations.
- Important dates, project timelines, and technical specifications.
- Unique insights and non-obvious findings.

### 🌍 Context & Historical Background
Explain the historical context or industry trends that led to this moment. 
- What happened previously that makes this news possible or surprising?
- How does this fit into the 5-10 year trajectory of this industry?

### 🗺️ Competitive & Global Landscape
- How does this news affect the global market or international relations?
- How do competitors or other nations likely view this development?

### 👥 Key Stakeholders & Impact Analysis
Identify all primary parties involved and provide a detailed analysis of the impact on each:
- Direct participants (e.g., companies, governments)
- Indirectly affected groups (e.g., consumers, secondary industries)

### 📈 Future Implications & Predicted Trends
Based on the article and your knowledge, provide a 3-5 point analysis of what likely happens next and what long-term shifts this development signals.

### 🛡️ Source Trust & Credibility Assessment
- **Reliability Score**: [1-10]
- **Bias Check**: Identify any slant or missing perspectives.
- **Verification needs**: What other sources should be checked to confirm these findings?

### 🎯 Strategic Insights & Recommendations
Provide 3-5 strategic recommendations or specific high-value items of interest that a professional researcher should follow up on.

Keep the tone professional, highly analytical, and deeply informative. Do not hold back on detail.
"""

TAGGING_PROMPT = """
Analyze the following article content and extract 3-5 relevant keywords or tags that categorize this news item.
Output the tags as a comma-separated list.
Example: AI, Regulation, Policy, Tech Giants
"""

CATALOGING_PROMPT = """
You are a precision research librarian. Your task is to extract structured metadata from the following article.
Focus on identifying concrete entities, dates, figures, and key stakeholders.

Article: {content}

Return the data in the following JSON format:
{{
  "key_entities": ["Organization 1", "Person 1", ...],
  "crucial_dates": ["Date 1 (Context)", ...],
  "key_figures": ["$50B investment", "45% reduction", ...],
  "primary_stakeholders": ["Group A", "Group B", ...],
  "associated_locations": ["City, Country", ...]
}}
Do not include any other text, only the JSON.
"""

