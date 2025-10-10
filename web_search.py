"""
Web Search Module - Search the web to verify brand/page information
"""

import requests
from typing import Optional, Dict
import os
from dotenv import load_dotenv

load_dotenv()

def web_search(query: str, explanation: str = "") -> Optional[str]:
    """
    Search the web for information about a brand or page.
    
    Args:
        query: Search query
        explanation: Explanation of why we're searching
        
    Returns:
        Search results as text or None
    """
    
    try:
        # Option 1: Use Google Custom Search API (requires API key)
        google_api_key = os.getenv("GOOGLE_API_KEY")
        google_cx = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        
        if google_api_key and google_cx:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": google_api_key,
                "cx": google_cx,
                "q": query,
                "num": 3  # Get top 3 results
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract search results
                results = []
                for item in data.get("items", [])[:3]:
                    title = item.get("title", "")
                    snippet = item.get("snippet", "")
                    results.append(f"{title}: {snippet}")
                
                return "\n".join(results) if results else None
            else:
                print(f"⚠️ Google Search API error: {response.status_code}")
                return None
        
        else:
            # Fallback: Use DuckDuckGo (no API key needed)
            print("⚠️ No Google API key found, using DuckDuckGo fallback")
            
            try:
                from duckduckgo_search import DDGS
                
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=3))
                    
                    search_text = []
                    for result in results:
                        title = result.get("title", "")
                        body = result.get("body", "")
                        search_text.append(f"{title}: {body}")
                    
                    return "\n".join(search_text) if search_text else None
                    
            except ImportError:
                print("⚠️ Installing duckduckgo-search...")
                import subprocess
                subprocess.check_call(["pip", "install", "duckduckgo-search"])
                
                # Try again
                from duckduckgo_search import DDGS
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=3))
                    search_text = []
                    for result in results:
                        search_text.append(f"{result.get('title', '')}: {result.get('body', '')}")
                    return "\n".join(search_text) if search_text else None
    
    except Exception as e:
        print(f"❌ Web search error: {e}")
        return None

