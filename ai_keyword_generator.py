"""
AI-Powered Keyword Generator for Video Search
Uses OpenAI GPT to generate contextually relevant keywords that actually lead to similar videos
"""

import openai
import os
from typing import Dict, List, Optional
from dotenv import load_dotenv
from token_tracker import track_openai_call
import json
import re

# Load environment variables
load_dotenv()

class AIKeywordGenerator:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def generate_video_search_keywords(self, 
                                     fb_metadata: Dict, 
                                     transcript: str = "", 
                                     video_analysis: Dict = None,
                                     music_analysis: Dict = None,
                                     ai_category: Dict = None) -> Dict[str, List[str]]:
        """
        Generate AI-powered keywords that actually lead to similar videos.
        
        Args:
            fb_metadata: Facebook ad metadata
            transcript: Video transcript
            video_analysis: Video quality/technical analysis
            music_analysis: Music analysis if applicable
            
        Returns:
            Dict with organized keyword categories optimized for video search
        """
        
        # Build comprehensive context for AI
        context = self._build_search_context(fb_metadata, transcript, video_analysis, music_analysis, ai_category)
        
        # Generate different types of search keywords
        results = {
            "youtube_search_queries": [],
            "tiktok_search_queries": [],
            "instagram_search_queries": [],
            "video_specific_keywords": [],
            "content_type_keywords": [],
            "audience_targeting_keywords": [],
            "trending_keywords": [],
            "long_tail_keywords": [],
            "branded_keywords": [],
            "competitor_keywords": []
        }
        
        try:
            # Generate YouTube search queries with AI category
            results["youtube_search_queries"] = self._generate_youtube_queries(context, ai_category, fb_metadata)
            
            # Generate TikTok search queries with AI category
            results["tiktok_search_queries"] = self._generate_tiktok_queries(context, ai_category, fb_metadata)
            
            # Generate Instagram search queries
            results["instagram_search_queries"] = self._generate_instagram_queries(context)
            
            # Generate video-specific keywords
            results["video_specific_keywords"] = self._generate_video_specific_keywords(context)
            
            # Generate content type keywords
            results["content_type_keywords"] = self._generate_content_type_keywords(context)
            
            # Generate audience targeting keywords
            results["audience_targeting_keywords"] = self._generate_audience_keywords(context)
            
            # Generate trending keywords
            results["trending_keywords"] = self._generate_trending_keywords(context)
            
            # Generate long-tail keywords
            results["long_tail_keywords"] = self._generate_long_tail_keywords(context)
            
            # Generate branded keywords
            results["branded_keywords"] = self._generate_branded_keywords(context)
            
            # Generate competitor keywords
            results["competitor_keywords"] = self._generate_competitor_keywords(context)
            
        except Exception as e:
            print(f"Error generating AI keywords: {e}")
            # Fallback to basic keywords
            results = self._fallback_keywords(fb_metadata, transcript)
        
        return results
    
    def _build_search_context(self, fb_metadata: Dict, transcript: str, video_analysis: Dict, music_analysis: Dict, ai_category: Dict = None) -> str:
        """Build comprehensive context for AI keyword generation."""
        
        context_parts = []
        
        # AI CATEGORY PREDICTION (HIGHEST PRIORITY)
        if ai_category:
            context_parts.append("=== AI CATEGORY PREDICTION (MOST IMPORTANT) ===")
            context_parts.append(f"Main Category: {ai_category.get('main_category', 'Unknown')}")
            context_parts.append(f"Subcategory: {ai_category.get('subcategory', 'General')}")
            if ai_category.get('product_name'):
                context_parts.append(f"Product Name: {ai_category['product_name']}")
            if ai_category.get('brand_name'):
                context_parts.append(f"Brand Name: {ai_category['brand_name']}")
            context_parts.append(f"Content Type: {ai_category.get('content_type', 'Unknown')}")
            context_parts.append(f"Target Audience: {ai_category.get('target_audience', 'Unknown')}")
            context_parts.append(f"Confidence: {ai_category.get('confidence_score', 0)}/100")
            context_parts.append("")
        
        # Basic ad information
        if fb_metadata.get("page_name"):
            context_parts.append(f"Advertiser: {fb_metadata['page_name']}")
        
        if fb_metadata.get("ad_category"):
            context_parts.append(f"Category: {fb_metadata['ad_category']}")
        
        if fb_metadata.get("industry"):
            context_parts.append(f"Industry: {fb_metadata['industry']}")
        
        # Ad creative content
        if fb_metadata.get("ad_creative_bodies"):
            context_parts.append(f"Ad Text: {' '.join(fb_metadata['ad_creative_bodies'])}")
        
        if fb_metadata.get("ad_creative_link_titles"):
            context_parts.append(f"Headlines: {' '.join(fb_metadata['ad_creative_link_titles'])}")
        
        # Video content
        if transcript and len(transcript) > 50:
            # Summarize transcript for context
            transcript_summary = transcript[:500] + "..." if len(transcript) > 500 else transcript
            context_parts.append(f"Video Content: {transcript_summary}")
        
        # Music analysis
        if music_analysis:
            context_parts.append(f"Music Genre: {', '.join(music_analysis.get('suggested_genres', []))}")
            context_parts.append(f"Music Mood: {', '.join(music_analysis.get('mood_tags', []))}")
            context_parts.append(f"Tempo: {music_analysis.get('tempo_classification', 'Unknown')}")
        
        # Video technical details
        if video_analysis:
            if video_analysis.get("metadata", {}).get("duration_sec"):
                duration = video_analysis["metadata"]["duration_sec"]
                context_parts.append(f"Video Length: {duration} seconds")
        
        return "\n".join(context_parts)
    
    def _generate_youtube_queries(self, context: str, ai_category: Dict = None, fb_metadata: Dict = None) -> List[str]:
        """Generate YouTube-specific search queries using Page Name + Category + Subcategory."""
        
        # Build intelligent search query combining Page Name + Category + Subcategory
        base_queries = []
        
        if ai_category and fb_metadata:
            page_name = fb_metadata.get('page_name', '').strip()
            category = ai_category.get('main_category', '').strip()
            subcategory = ai_category.get('subcategory', '').strip()
            product_name = ai_category.get('product_name')
            brand_name = ai_category.get('brand_name')
            
            # Core combination: Page Name + Category + Subcategory
            if page_name and category and subcategory:
                base_queries.append(f"{page_name} {category} {subcategory}")
                base_queries.append(f"{category} {subcategory} {page_name}")
                base_queries.append(f"{subcategory} by {page_name}")
            
            # If product name exists, use it
            if product_name and product_name != 'null':
                base_queries.append(f"{product_name} review")
                base_queries.append(f"{product_name} demo")
                if page_name:
                    base_queries.append(f"{page_name} {product_name}")
            
            # If brand name exists, use it
            if brand_name and brand_name != 'null':
                base_queries.append(f"{brand_name} {subcategory}")
                base_queries.append(f"{brand_name} {category}")
            
            # Category + Subcategory combinations
            if category and subcategory:
                base_queries.append(f"{category} {subcategory} ad")
                base_queries.append(f"{category} {subcategory} advertisement")
                base_queries.append(f"{category} {subcategory} video")
                base_queries.append(f"best {category} {subcategory}")
        
        # Use AI to enhance and expand these queries
        prompt = f"""
        Based on this video content, generate 10 YouTube search queries that would find EXACTLY similar videos.
        
        PRIORITY: Use these CORE search combinations (Page Name + Category + Subcategory):
        {chr(10).join(f"- {q}" for q in base_queries if q)}
        
        Context:
        {context}
        
        CRITICAL INSTRUCTIONS:
        1. ALWAYS include the Page Name + Category + Subcategory combination in your queries
        2. These combinations are PROVEN to find similar videos
        3. Add variations like "review", "demo", "advertisement", "best", "how to"
        4. Focus on what people actually search for
        
        Video Context:
        {context}
        
        Generate YouTube search queries that are:
        1. Natural and conversational (how people actually search)
        2. Specific enough to find relevant content
        3. Include relevant keywords and phrases
        4. Consider the video's purpose and audience
        
        Return only the search queries, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at generating effective video search queries that help users find relevant content on YouTube."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            track_openai_call("gpt-4o-mini", "generate_youtube_queries", None, f"Context length: {len(context)} chars")
            
            queries = [q.strip() for q in response.choices[0].message.content.split('\n') if q.strip()]
            return queries[:10]  # Limit to 10 queries
            
        except Exception as e:
            print(f"Error generating YouTube queries: {e}")
            return []
    
    def _generate_tiktok_queries(self, context: str, ai_category: Dict = None, fb_metadata: Dict = None) -> List[str]:
        """Generate TikTok-specific search queries using Page Name + Category + Subcategory."""
        
        # Build intelligent TikTok hashtags combining Page Name + Category + Subcategory
        base_queries = []
        
        if ai_category and fb_metadata:
            page_name = fb_metadata.get('page_name', '').strip().replace(' ', '')
            category = ai_category.get('main_category', '').strip().replace(' ', '')
            subcategory = ai_category.get('subcategory', '').strip().replace(' ', '')
            product_name = ai_category.get('product_name')
            brand_name = ai_category.get('brand_name')
            
            # Core TikTok hashtag combinations
            if page_name and category and subcategory:
                base_queries.append(f"#{page_name}{category}")
                base_queries.append(f"#{category}{subcategory}")
                base_queries.append(f"#{page_name} #{category} #{subcategory}")
            
            # Product/Brand hashtags
            if product_name and product_name != 'null':
                product_clean = product_name.replace(' ', '').replace("'", '')
                base_queries.append(f"#{product_clean}")
                base_queries.append(f"#{product_clean}review")
            
            if brand_name and brand_name != 'null':
                brand_clean = brand_name.replace(' ', '').replace("'", '')
                base_queries.append(f"#{brand_clean}")
                base_queries.append(f"#{brand_clean}{subcategory}")
            
            # Category-based hashtags
            if category and subcategory:
                base_queries.append(f"#{category}TikTok")
                base_queries.append(f"#{subcategory}Video")
        
        prompt = f"""
        Based on this video content, generate 8 TikTok search queries and hashtags that would find EXACTLY similar content.
        
        PRIORITY: Use these CORE TikTok hashtag combinations (Page Name + Category + Subcategory):
        {chr(10).join(f"- {q}" for q in base_queries if q)}
        
        Context:
        {context}
        
        CRITICAL INSTRUCTIONS:
        1. ALWAYS include the Page Name + Category + Subcategory hashtag combinations
        2. TikTok users search with hashtags - make them catchy and searchable
        3. Use shorter phrases and trending language
        4. Combine multiple hashtags in one query
        
        Video Context:
        {context}
        
        Generate TikTok search queries that are:
        1. Short and punchy (TikTok style)
        2. Include relevant hashtags
        3. Use trending language and slang
        4. Focus on entertainment and engagement
        5. Consider viral potential
        
        Return only the search queries/hashtags, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at generating effective TikTok search queries and hashtags that help users find trending and relevant content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=250,
                temperature=0.8
            )
            
            track_openai_call("gpt-4o-mini", "generate_tiktok_queries", None, f"Context length: {len(context)} chars")
            
            queries = [q.strip() for q in response.choices[0].message.content.split('\n') if q.strip()]
            return queries[:8]  # Limit to 8 queries
            
        except Exception as e:
            print(f"Error generating TikTok queries: {e}")
            return []
    
    def _generate_instagram_queries(self, context: str) -> List[str]:
        """Generate Instagram-specific search queries using AI."""
        
        prompt = f"""
        Based on this video content, generate 6 Instagram search queries and hashtags that would help users find similar content.
        Instagram users search for visual content, lifestyle, and brand-related content.
        
        Video Context:
        {context}
        
        Generate Instagram search queries that are:
        1. Visual and lifestyle focused
        2. Include relevant hashtags
        3. Consider Instagram's aesthetic and culture
        4. Focus on discovery and inspiration
        5. Include brand and product-related terms
        
        Return only the search queries/hashtags, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at generating effective Instagram search queries and hashtags for visual content discovery."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            track_openai_call("gpt-4o-mini", "generate_instagram_queries", None, f"Context length: {len(context)} chars")
            
            queries = [q.strip() for q in response.choices[0].message.content.split('\n') if q.strip()]
            return queries[:6]  # Limit to 6 queries
            
        except Exception as e:
            print(f"Error generating Instagram queries: {e}")
            return []
    
    def _generate_video_specific_keywords(self, context: str) -> List[str]:
        """Generate video-specific keywords that describe the actual content."""
        
        prompt = f"""
        Based on this video content, generate 15 specific keywords that accurately describe what's actually in the video.
        These should be terms that would help someone find videos with similar visual content, topics, or themes.
        
        Video Context:
        {context}
        
        Generate keywords that describe:
        1. The main topic or subject matter
        2. Visual elements and style
        3. Actions or activities shown
        4. Products or services featured
        5. Emotions or moods conveyed
        6. Target audience or demographic
        
        Return only the keywords, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at identifying specific keywords that accurately describe video content for search and discovery."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.6
            )
            
            track_openai_call("gpt-4o-mini", "generate_video_specific_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:15]  # Limit to 15 keywords
            
        except Exception as e:
            print(f"Error generating video-specific keywords: {e}")
            return []
    
    def _generate_content_type_keywords(self, context: str) -> List[str]:
        """Generate keywords that describe the type of content."""
        
        prompt = f"""
        Based on this video content, identify the type of content and generate 10 keywords that describe the content format, style, and category.
        
        Video Context:
        {context}
        
        Generate keywords that describe:
        1. Content format (tutorial, review, unboxing, etc.)
        2. Video style (cinematic, vlog, animation, etc.)
        3. Content category (educational, entertainment, promotional, etc.)
        4. Production quality level
        5. Content approach (storytelling, demonstration, etc.)
        
        Return only the keywords, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at categorizing video content and identifying content type keywords."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.5
            )
            
            track_openai_call("gpt-4o-mini", "generate_content_type_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:10]  # Limit to 10 keywords
            
        except Exception as e:
            print(f"Error generating content type keywords: {e}")
            return []
    
    def _generate_audience_keywords(self, context: str) -> List[str]:
        """Generate keywords that help target the right audience."""
        
        prompt = f"""
        Based on this video content, generate 12 keywords that describe the target audience and demographic.
        These should help identify who would be interested in this type of content.
        
        Video Context:
        {context}
        
        Generate keywords that describe:
        1. Target demographic (age, gender, interests)
        2. Audience interests and hobbies
        3. Lifestyle and values
        4. Professional or personal context
        5. Geographic or cultural factors
        6. Consumer behavior patterns
        
        Return only the keywords, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at identifying target audience characteristics and demographic keywords for content marketing."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=180,
                temperature=0.6
            )
            
            track_openai_call("gpt-4o-mini", "generate_audience_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:12]  # Limit to 12 keywords
            
        except Exception as e:
            print(f"Error generating audience keywords: {e}")
            return []
    
    def _generate_trending_keywords(self, context: str) -> List[str]:
        """Generate trending and popular keywords related to the content."""
        
        prompt = f"""
        Based on this video content, generate 8 trending keywords and phrases that are currently popular in social media and video platforms.
        Focus on terms that are gaining traction and would help the content be discovered.
        
        Video Context:
        {context}
        
        Generate trending keywords that:
        1. Are currently popular on social platforms
        2. Relate to the content theme
        3. Have viral potential
        4. Are used by content creators
        5. Reflect current cultural trends
        
        Return only the keywords/phrases, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at identifying trending keywords and viral phrases that help content gain visibility on social media platforms."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.8
            )
            
            track_openai_call("gpt-4o-mini", "generate_trending_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:8]  # Limit to 8 keywords
            
        except Exception as e:
            print(f"Error generating trending keywords: {e}")
            return []
    
    def _generate_long_tail_keywords(self, context: str) -> List[str]:
        """Generate long-tail keywords for specific searches."""
        
        prompt = f"""
        Based on this video content, generate 10 long-tail keywords (3-5 words each) that are specific and would help users find exactly this type of content.
        Long-tail keywords are more specific and have less competition.
        
        Video Context:
        {context}
        
        Generate long-tail keywords that:
        1. Are 3-5 words long
        2. Are very specific to the content
        3. Would be used by people looking for exact matches
        4. Include specific details about the content
        5. Have lower competition but higher relevance
        
        Return only the keywords, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at creating long-tail keywords that help users find specific, niche content with high relevance."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.6
            )
            
            track_openai_call("gpt-4o-mini", "generate_long_tail_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:10]  # Limit to 10 keywords
            
        except Exception as e:
            print(f"Error generating long-tail keywords: {e}")
            return []
    
    def _generate_branded_keywords(self, context: str) -> List[str]:
        """Generate branded keywords related to the advertiser."""
        
        prompt = f"""
        Based on this video content, generate 8 branded keywords that combine the brand/advertiser with relevant terms.
        These should help users find content from this specific brand or similar brands.
        
        Video Context:
        {context}
        
        Generate branded keywords that:
        1. Include the brand/advertiser name
        2. Combine brand with product/service terms
        3. Include brand with content type
        4. Help find competitor content
        5. Are used by brand loyalists
        
        Return only the keywords, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at creating branded keywords that help users find content from specific brands and competitors."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.5
            )
            
            track_openai_call("gpt-4o-mini", "generate_branded_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:8]  # Limit to 8 keywords
            
        except Exception as e:
            print(f"Error generating branded keywords: {e}")
            return []
    
    def _generate_competitor_keywords(self, context: str) -> List[str]:
        """Generate keywords that help find competitor content."""
        
        prompt = f"""
        Based on this video content, generate 6 keywords that would help find similar content from competitors or alternative brands.
        These should help identify what competitors are doing in the same space.
        
        Video Context:
        {context}
        
        Generate competitor keywords that:
        1. Describe the industry or category
        2. Include alternative brand names
        3. Focus on competitive advantages
        4. Help find similar products/services
        5. Identify market alternatives
        
        Return only the keywords, one per line, no numbering or bullets.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert at identifying competitive keywords that help find alternative brands and competitor content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=120,
                temperature=0.6
            )
            
            track_openai_call("gpt-4o-mini", "generate_competitor_keywords", None, f"Context length: {len(context)} chars")
            
            keywords = [k.strip() for k in response.choices[0].message.content.split('\n') if k.strip()]
            return keywords[:6]  # Limit to 6 keywords
            
        except Exception as e:
            print(f"Error generating competitor keywords: {e}")
            return []
    
    def _fallback_keywords(self, fb_metadata: Dict, transcript: str) -> Dict[str, List[str]]:
        """Fallback to basic keyword generation if AI fails."""
        
        # Import the original keyword generator as fallback
        try:
            from keyword_generator import generate_search_keywords
            return generate_search_keywords(fb_metadata, transcript)
        except:
            # Ultimate fallback
            return {
                "youtube_search_queries": ["video content", "similar videos"],
                "tiktok_search_queries": ["content", "videos"],
                "instagram_search_queries": ["content", "videos"],
                "video_specific_keywords": [],
                "content_type_keywords": [],
                "audience_targeting_keywords": [],
                "trending_keywords": [],
                "long_tail_keywords": [],
                "branded_keywords": [],
                "competitor_keywords": []
            }

def generate_ai_search_keywords(fb_metadata: Dict, 
                              transcript: str = "", 
                              video_analysis: Dict = None,
                              music_analysis: Dict = None,
                              ai_category: Dict = None) -> Dict[str, List[str]]:
    """
    Main function to generate AI-powered search keywords.
    
    Args:
        fb_metadata: Facebook ad metadata
        transcript: Video transcript
        video_analysis: Video quality/technical analysis
        music_analysis: Music analysis if applicable
        
    Returns:
        Dict with organized keyword categories optimized for video search
    """
    
    generator = AIKeywordGenerator()
    return generator.generate_video_search_keywords(
        fb_metadata=fb_metadata,
        transcript=transcript,
        video_analysis=video_analysis,
        music_analysis=music_analysis,
        ai_category=ai_category
    )
