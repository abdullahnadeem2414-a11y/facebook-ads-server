"""
Intelligent Keyword Generator for Cross-Platform Video Search
Converts Facebook Ad metadata into searchable keywords for YouTube/TikTok
"""

import re
from collections import Counter
from typing import List, Dict, Set
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag

def clean_text(text: str) -> str:
    """Remove URLs, special characters, and normalize text."""
    # Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    # Remove special characters but keep spaces and basic punctuation
    text = re.sub(r'[^a-zA-Z0-9\s\-\'#]', ' ', text)
    # Normalize whitespace
    text = ' '.join(text.split())
    return text.strip()

def extract_hashtags(text: str) -> List[str]:
    """Extract hashtags from text."""
    hashtags = re.findall(r'#(\w+)', text)
    return [tag.lower() for tag in hashtags]

def extract_phrases(text: str, min_words: int = 2, max_words: int = 4) -> List[str]:
    """Extract meaningful phrases (n-grams) from text."""
    words = text.lower().split()
    phrases = []
    
    for n in range(min_words, max_words + 1):
        for i in range(len(words) - n + 1):
            phrase = ' '.join(words[i:i+n])
            # Filter out phrases with only stopwords
            if any(word not in get_stopwords() for word in phrase.split()):
                phrases.append(phrase)
    
    return phrases

def get_stopwords() -> Set[str]:
    """Get extended stopword list."""
    try:
        stop_words = set(stopwords.words('english'))
    except LookupError:
        nltk.download('stopwords', quiet=True)
        stop_words = set(stopwords.words('english'))
    
    # Add common ad-specific stopwords
    ad_stopwords = {
        'click', 'here', 'now', 'today', 'get', 'free', 'see', 'more',
        'learn', 'shop', 'buy', 'try', 'join', 'subscribe', 'follow',
        'like', 'share', 'comment', 'available', 'order', 'visit'
    }
    
    return stop_words.union(ad_stopwords)

def extract_keywords_nlp(text: str, top_n: int = 15) -> List[str]:
    """Extract keywords using NLP (nouns, adjectives, verbs)."""
    try:
        try:
            nltk.data.find('tokenizers/punkt_tab')
        except LookupError:
            nltk.download('punkt_tab', quiet=True)
        
        try:
            nltk.data.find('taggers/averaged_perceptron_tagger')
        except LookupError:
            nltk.download('averaged_perceptron_tagger', quiet=True)
        
        tokens = word_tokenize(text.lower())
        pos_tags = pos_tag(tokens)
        
        stop_words = get_stopwords()
        
        # Extract meaningful words (nouns, adjectives, verbs)
        meaningful_words = []
        for word, pos in pos_tags:
            if (word not in stop_words and 
                len(word) > 2 and 
                word.isalpha() and
                pos in ['NN', 'NNS', 'NNP', 'NNPS', 'JJ', 'JJR', 'JJS', 'VB', 'VBG', 'VBN']):
                meaningful_words.append(word)
        
        # Count frequency
        counter = Counter(meaningful_words)
        return [word for word, _ in counter.most_common(top_n)]
        
    except Exception as e:
        print(f"NLP keyword extraction failed: {e}")
        return []

def generate_search_keywords(fb_metadata: Dict, transcript: str = "", video_keywords: List[str] = None) -> Dict[str, List[str]]:
    """
    Generate comprehensive search keywords from Facebook ad metadata.
    
    Returns organized keyword categories for cross-platform search.
    """
    
    all_keywords = {
        "brand_keywords": [],          # Brand/advertiser name
        "title_keywords": [],          # From ad titles/headlines
        "description_keywords": [],    # From ad descriptions
        "hashtags": [],                # Extracted hashtags
        "transcript_keywords": [],     # From video speech
        "product_keywords": [],        # Product/service related
        "action_keywords": [],         # CTAs and action words
        "category_keywords": [],       # From detected category
        "industry_keywords": [],       # From industry classification
        "combined_phrases": [],        # Multi-word phrases
        "youtube_search_queries": [],  # Ready-to-use YouTube queries
        "tiktok_search_queries": []    # Ready-to-use TikTok queries
    }
    
    # ================================================================
    # 1. BRAND / PAGE NAME KEYWORDS
    # ================================================================
    if fb_metadata.get("page_name"):
        brand = fb_metadata["page_name"]
        all_keywords["brand_keywords"].append(brand.lower())
        
        # Split multi-word brand names
        brand_words = clean_text(brand).lower().split()
        all_keywords["brand_keywords"].extend([w for w in brand_words if len(w) > 2])
    
    # ================================================================
    # 2. AD CREATIVE TITLES (Headlines)
    # ================================================================
    if fb_metadata.get("ad_creative_link_titles"):
        for title in fb_metadata["ad_creative_link_titles"]:
            cleaned = clean_text(title)
            if len(cleaned) > 5:  # Skip very short titles
                # Extract hashtags first
                hashtags = extract_hashtags(title)
                all_keywords["hashtags"].extend(hashtags)
                
                # Extract keywords from title
                title_kws = extract_keywords_nlp(cleaned, top_n=10)
                all_keywords["title_keywords"].extend(title_kws)
                
                # Extract phrases
                phrases = extract_phrases(cleaned, min_words=2, max_words=3)
                all_keywords["combined_phrases"].extend(phrases[:5])
    
    # ================================================================
    # 3. AD CREATIVE BODIES (Main Text)
    # ================================================================
    if fb_metadata.get("ad_creative_bodies"):
        for body in fb_metadata["ad_creative_bodies"]:
            cleaned = clean_text(body)
            if len(cleaned) > 10:
                # Extract hashtags
                hashtags = extract_hashtags(body)
                all_keywords["hashtags"].extend(hashtags)
                
                # Extract keywords
                body_kws = extract_keywords_nlp(cleaned, top_n=15)
                all_keywords["description_keywords"].extend(body_kws)
                
                # Extract meaningful phrases
                phrases = extract_phrases(cleaned, min_words=2, max_words=4)
                all_keywords["combined_phrases"].extend(phrases[:10])
    
    # ================================================================
    # 4. AD CAPTIONS & DESCRIPTIONS
    # ================================================================
    if fb_metadata.get("ad_creative_link_captions"):
        for caption in fb_metadata["ad_creative_link_captions"]:
            cleaned = clean_text(caption)
            if len(cleaned) > 5:
                caption_kws = extract_keywords_nlp(cleaned, top_n=5)
                all_keywords["description_keywords"].extend(caption_kws)
    
    if fb_metadata.get("ad_creative_link_descriptions"):
        for desc in fb_metadata["ad_creative_link_descriptions"]:
            cleaned = clean_text(desc)
            if len(cleaned) > 10:
                desc_kws = extract_keywords_nlp(cleaned, top_n=10)
                all_keywords["description_keywords"].extend(desc_kws)
                
                phrases = extract_phrases(cleaned, min_words=2, max_words=3)
                all_keywords["combined_phrases"].extend(phrases[:5])
    
    # ================================================================
    # 5. VIDEO TRANSCRIPT (Speech-to-Text)
    # ================================================================
    if transcript and len(transcript) > 20:
        cleaned = clean_text(transcript)
        
        # Extract hashtags from transcript
        hashtags = extract_hashtags(transcript)
        all_keywords["hashtags"].extend(hashtags)
        
        # Extract keywords from speech
        transcript_kws = extract_keywords_nlp(cleaned, top_n=20)
        all_keywords["transcript_keywords"].extend(transcript_kws)
        
        # Extract spoken phrases
        phrases = extract_phrases(cleaned, min_words=2, max_words=4)
        all_keywords["combined_phrases"].extend(phrases[:15])
    
    # ================================================================
    # 6. EXISTING VIDEO KEYWORDS (from analyzer)
    # ================================================================
    if video_keywords:
        all_keywords["product_keywords"].extend(video_keywords)
    
    # ================================================================
    # 6.5. CATEGORY & INDUSTRY KEYWORDS (NEW!)
    # ================================================================
    # Add category-based keywords for better search targeting
    if fb_metadata.get("ad_category"):
        category = fb_metadata["ad_category"]
        all_keywords["category_keywords"].append(category.lower())
        
        # Split multi-word categories (e.g., "Food & Beverage")
        category_words = category.lower().replace("&", "and").split()
        all_keywords["category_keywords"].extend([w for w in category_words if len(w) > 2])
    
    if fb_metadata.get("ad_subcategory"):
        subcategory = fb_metadata["ad_subcategory"]
        all_keywords["category_keywords"].append(subcategory.lower())
    
    if fb_metadata.get("industry"):
        industry = fb_metadata["industry"]
        all_keywords["industry_keywords"].append(industry.lower())
        
        # Split industry names
        industry_words = industry.lower().replace("&", "and").split()
        all_keywords["industry_keywords"].extend([w for w in industry_words if len(w) > 2])
    
    if fb_metadata.get("business_type"):
        business_type = fb_metadata["business_type"]
        all_keywords["category_keywords"].append(business_type.lower().replace("-", " "))
    
    # ================================================================
    # 7. DEDUPLICATE & CLEAN
    # ================================================================
    for category in all_keywords:
        if isinstance(all_keywords[category], list):
            # Remove duplicates while preserving order
            all_keywords[category] = list(dict.fromkeys(all_keywords[category]))
            # Remove empty strings
            all_keywords[category] = [kw for kw in all_keywords[category] if kw and len(kw) > 1]
    
    # ================================================================
    # 8. GENERATE PLATFORM-SPECIFIC SEARCH QUERIES
    # ================================================================
    
    # YouTube Search Queries (more conversational)
    youtube_queries = []
    
    # Query 1: Category + Brand (NEW!)
    if all_keywords["category_keywords"] and all_keywords["brand_keywords"]:
        category = all_keywords["category_keywords"][0]
        brand = all_keywords["brand_keywords"][0]
        youtube_queries.append(f"{category} {brand}")
    
    # Query 2: Brand + Key Phrases
    if all_keywords["brand_keywords"] and all_keywords["combined_phrases"]:
        brand = all_keywords["brand_keywords"][0]
        phrase = all_keywords["combined_phrases"][0]
        youtube_queries.append(f"{brand} {phrase}")
    
    # Query 3: Category + Title keywords (NEW!)
    if all_keywords["category_keywords"] and all_keywords["title_keywords"]:
        category = all_keywords["category_keywords"][0]
        title = all_keywords["title_keywords"][0] if all_keywords["title_keywords"] else ""
        if title:
            youtube_queries.append(f"{category} {title}")
    
    # Query 4: Top phrases from description
    if all_keywords["combined_phrases"]:
        youtube_queries.append(all_keywords["combined_phrases"][0])
        if len(all_keywords["combined_phrases"]) > 1:
            youtube_queries.append(all_keywords["combined_phrases"][1])
    
    # Query 5: Keywords from title
    if all_keywords["title_keywords"] and len(all_keywords["title_keywords"]) >= 3:
        youtube_queries.append(" ".join(all_keywords["title_keywords"][:3]))
    
    # Query 6: Industry + Product keywords (NEW!)
    if all_keywords["industry_keywords"] and all_keywords["product_keywords"]:
        industry = all_keywords["industry_keywords"][0]
        product = all_keywords["product_keywords"][0] if all_keywords["product_keywords"] else ""
        if product:
            youtube_queries.append(f"{industry} {product}")
    
    # Query 7: Transcript-based query
    if all_keywords["transcript_keywords"] and len(all_keywords["transcript_keywords"]) >= 3:
        youtube_queries.append(" ".join(all_keywords["transcript_keywords"][:4]))
    
    all_keywords["youtube_search_queries"] = youtube_queries[:10]  # Top 10 (increased from 5)
    
    # TikTok Search Queries (hashtag-focused)
    tiktok_queries = []
    
    # Query 1: Category hashtag (NEW!)
    if all_keywords["category_keywords"]:
        category = all_keywords["category_keywords"][0].replace(" ", "").replace("&", "")
        tiktok_queries.append(f"#{category}")
    
    # Query 2: Hashtags
    if all_keywords["hashtags"]:
        tiktok_queries.append(" ".join([f"#{tag}" for tag in all_keywords["hashtags"][:3]]))
    
    # Query 3: Category + Brand (NEW!)
    if all_keywords["category_keywords"] and all_keywords["brand_keywords"]:
        category = all_keywords["category_keywords"][0].replace(" ", "")
        brand = all_keywords["brand_keywords"][0].replace(" ", "")
        tiktok_queries.append(f"#{category} {brand}")
    
    # Query 4: Brand hashtag + keyword
    if all_keywords["brand_keywords"] and all_keywords["description_keywords"]:
        brand = all_keywords["brand_keywords"][0].replace(" ", "")
        keyword = all_keywords["description_keywords"][0]
        tiktok_queries.append(f"#{brand} {keyword}")
    
    # Query 5: Industry hashtag (NEW!)
    if all_keywords["industry_keywords"]:
        industry = all_keywords["industry_keywords"][0].replace(" ", "").replace("&", "")
        tiktok_queries.append(f"#{industry}")
    
    # Query 6: Short phrases (TikTok style)
    if all_keywords["combined_phrases"]:
        for phrase in all_keywords["combined_phrases"][:3]:
            if len(phrase.split()) <= 3:  # TikTok prefers shorter
                tiktok_queries.append(phrase)
    
    # Query 7: Product keywords
    if all_keywords["product_keywords"]:
        tiktok_queries.append(" ".join(all_keywords["product_keywords"][:3]))
    
    all_keywords["tiktok_search_queries"] = list(dict.fromkeys(tiktok_queries))[:10]  # Top 10 unique (increased from 5)
    
    return all_keywords

def format_keywords_for_display(keywords: Dict[str, List[str]]) -> str:
    """Format keywords nicely for HTML display."""
    output = []
    
    if keywords["brand_keywords"]:
        output.append(f"🏢 Brand: {', '.join(keywords['brand_keywords'][:5])}")
    
    if keywords["title_keywords"]:
        output.append(f"📌 From Titles: {', '.join(keywords['title_keywords'][:10])}")
    
    if keywords["description_keywords"]:
        output.append(f"📝 From Descriptions: {', '.join(keywords['description_keywords'][:10])}")
    
    if keywords["transcript_keywords"]:
        output.append(f"🎤 From Speech: {', '.join(keywords['transcript_keywords'][:10])}")
    
    if keywords["hashtags"]:
        output.append(f"#️⃣ Hashtags: {', '.join(['#' + tag for tag in keywords['hashtags'][:10]])}")
    
    if keywords["combined_phrases"]:
        output.append(f"💬 Key Phrases: {', '.join(keywords['combined_phrases'][:8])}")
    
    return "\n".join(output)
