import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def get_completion(prompt, model="gemini-1.5-flash"):
    """
    Sends a prompt to the Gemini API and returns the completion.
    """
    try:
        if not os.getenv("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY") == "your_gemini_api_key_here":
            print("Warning: GEMINI_API_KEY not found or is default. Using mock response.")
            return "Mock response: This is a placeholder for the AI's output because the API key is missing."

        # Initialize the model
        gemini_model = genai.GenerativeModel(model)
        
        # Generate content
        response = gemini_model.generate_content(prompt)
        
        return response.text.strip()
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return "Mock Response (Fallback): This is a placeholder summary because the API call failed. The article is likely interesting and relevant to the topic."

def filter_article(topic, title, content_excerpt, filter_prompt_template):
    """
    Determines if an article is relevant using the LLM.
    """
    prompt = filter_prompt_template.format(topic=topic, title=title, content_excerpt=content_excerpt)
    response = get_completion(prompt)
    return response

def summarize_article(topic, title, content, summarization_prompt_template):
    """
    Summarizes an article using the LLM.
    """
    prompt = summarization_prompt_template.format(topic=topic, title=title, content=content)
    response = get_completion(prompt)
    return response

def catalog_article(content, catalog_prompt_template):
    """
    Extracts structured catalog metadata from an article.
    """
    prompt = catalog_prompt_template.format(content=content)
    response = get_completion(prompt)
    return response

