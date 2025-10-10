"""
AI-Powered Category Prediction System
Uses OpenAI GPT to analyze video content and predict the most accurate category
"""

import openai
import os
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv
from token_tracker import track_openai_call
import json

# Load environment variables
load_dotenv()

class AICategoryPredictor:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # No hardcoded taxonomy - AI determines categories dynamically
    
    def predict_category(self, 
                        fb_metadata: Dict = None, 
                        transcript: str = "", 
                        video_analysis: Dict = None,
                        music_analysis: Dict = None,
                        video_path: str = None) -> Dict[str, any]:
        """
        Predict the most accurate category for the video content using AI analysis.
        Now includes web search for page verification.
        
        Returns:
            Dict with predicted category, subcategory, confidence score, and reasoning
        """
        
        # Step 1: Web search for page category (if page name available)
        page_web_info = None
        if fb_metadata and fb_metadata.get('page_name'):
            print(f"🌐 Searching web for '{fb_metadata['page_name']}'...")
            try:
                page_web_info = self._search_page_category(fb_metadata['page_name'])
                if page_web_info:
                    print(f"✅ Found page info: {page_web_info.get('category', 'Unknown')}")
            except Exception as e:
                print(f"⚠️ Web search failed: {e}")
        
        # Step 2: Visual content analysis
        visual_prediction = None
        if video_path and os.path.exists(video_path):
            print("🎬 Analyzing visual content...")
            try:
                from visual_content_analyzer import analyze_video_visual_content
                visual_prediction = analyze_video_visual_content(video_path, music_analysis)
                
                if visual_prediction.get("confidence_score", 0) > 60:
                    print(f"✅ Visual analysis: {visual_prediction.get('main_category')}")
                else:
                    print("⚠️ Visual analysis confidence low, combining with other sources")
                    
            except Exception as e:
                print(f"⚠️ Visual analysis failed: {e}")
        
        # Step 3: Detect CTAs and business indicators
        cta_info = self._detect_cta_and_business_type(transcript)
        if cta_info.get('is_service_provider'):
            print(f"📞 CTA detected: {cta_info.get('type')} - Service Provider")
        
        # Step 4: Build comprehensive context
        context = self._build_comprehensive_context(
            fb_metadata, 
            transcript, 
            video_analysis, 
            music_analysis, 
            visual_prediction,
            page_web_info,
            cta_info
        )
        
        try:
            # Step 5: Get AI prediction with all data
            prediction = self._get_ai_category_prediction(context)
            
            # Step 6: Validate and enhance prediction
            enhanced_prediction = self._enhance_prediction(prediction, context)
            
            return enhanced_prediction
            
        except Exception as e:
            print(f"Error in AI category prediction: {e}")
            return self._fallback_category_prediction(context)
    
    def _build_comprehensive_context(self, fb_metadata: Dict, transcript: str, video_analysis: Dict, music_analysis: Dict, visual_prediction: Dict = None, page_web_info: Dict = None, cta_info: Dict = None) -> str:
        """Build comprehensive context combining ALL available data sources."""
        
        context_parts = []
        
        # 1. PAGE WEB RESEARCH (Highest Priority - Real Business Info)
        if page_web_info:
            context_parts.append("=== PAGE WEB RESEARCH (VERIFIED) ===")
            context_parts.append(f"Page Name: {page_web_info.get('page_name', 'Unknown')}")
            context_parts.append(f"Known Category: {page_web_info.get('category', 'Unknown')}")
            context_parts.append(f"Business Type: {page_web_info.get('business_type', 'Unknown')}")
            context_parts.append(f"Description: {page_web_info.get('description', 'N/A')}")
            context_parts.append(f"Website: {page_web_info.get('website', 'N/A')}")
            context_parts.append(f"Confidence: {page_web_info.get('confidence', 'High')}")
            context_parts.append("")
        
        # 2. CTA & BUSINESS INDICATORS (High Priority - Shows Intent)
        if cta_info:
            context_parts.append("=== CTA & BUSINESS INDICATORS ===")
            context_parts.append(f"Is Service Provider: {cta_info.get('is_service_provider', False)}")
            context_parts.append(f"Is Product Seller: {cta_info.get('is_product_seller', False)}")
            context_parts.append(f"CTA Type: {cta_info.get('type', 'None')}")
            context_parts.append(f"CTA Phrases: {', '.join(cta_info.get('cta_phrases', []))}")
            context_parts.append(f"Business Keywords: {', '.join(cta_info.get('business_keywords', []))}")
            context_parts.append(f"Has Metaphor/Example: {cta_info.get('has_metaphor', False)}")
            if cta_info.get('metaphor_indicators'):
                context_parts.append(f"Metaphor Indicators: {', '.join(cta_info['metaphor_indicators'])}")
            context_parts.append("")
        
        # 3. TRANSCRIPT ANALYSIS (If Available - Shows What's Being Said)
        if transcript and len(transcript) > 20:
            context_parts.append("=== TRANSCRIPT ANALYSIS ===")
            transcript_summary = transcript[:800] + "..." if len(transcript) > 800 else transcript
            context_parts.append(f"Spoken Content: {transcript_summary}")
            context_parts.append("")
        
        # 4. VISUAL CONTENT ANALYSIS (Shows What's Being Shown)
        if visual_prediction and visual_prediction.get("confidence_score", 0) > 60:
            context_parts.append("=== VISUAL CONTENT ANALYSIS ===")
            context_parts.append(f"Visual Category: {visual_prediction.get('main_category', 'Unknown')}")
            context_parts.append(f"Visual Subcategory: {visual_prediction.get('subcategory', 'General')}")
            context_parts.append(f"Visual Confidence: {visual_prediction.get('confidence_score', 0)}/100")
            context_parts.append(f"Visual Reasoning: {visual_prediction.get('reasoning', 'No reasoning')}")
            context_parts.append(f"Visual Indicators: {', '.join(visual_prediction.get('visual_indicators', []))}")
            context_parts.append("")
        
        # 5. MUSIC/AUDIO ANALYSIS
        if music_analysis:
            context_parts.append("=== AUDIO/MUSIC ANALYSIS ===")
            context_parts.append(f"Music Genre: {', '.join(music_analysis.get('suggested_genres', []))}")
            context_parts.append(f"Music Mood: {', '.join(music_analysis.get('mood_tags', []))}")
            context_parts.append(f"Music Tempo: {music_analysis.get('tempo_classification', 'Unknown')}")
            context_parts.append(f"Music Energy: {music_analysis.get('energy_level', 'Unknown')}")
            context_parts.append("")
        
        # 6. VIDEO TECHNICAL ANALYSIS
        if video_analysis:
            context_parts.append("=== VIDEO TECHNICAL ANALYSIS ===")
            if video_analysis.get("metadata", {}).get("duration_sec"):
                duration = video_analysis["metadata"]["duration_sec"]
                context_parts.append(f"Video Length: {duration} seconds")
                
                # Infer content type from duration
                if duration < 15:
                    context_parts.append("Content Inference: Short video - likely social media content, quick demo, or teaser")
                elif duration < 60:
                    context_parts.append("Content Inference: Medium video - likely product demo, tutorial, or advertisement")
                else:
                    context_parts.append("Content Inference: Long video - likely educational, entertainment, or detailed review")
            
            # Add quality analysis if available
            if video_analysis.get("quality_analysis"):
                quality = video_analysis["quality_analysis"]
                if quality.get("platform_fit"):
                    platforms = quality["platform_fit"].get("recommended_platforms", [])
                    if platforms:
                        context_parts.append(f"Best Platforms: {', '.join(platforms)}")
                        if "TikTok" in platforms:
                            context_parts.append("Content Inference: Likely short-form, trendy, or viral content")
                        elif "YouTube" in platforms:
                            context_parts.append("Content Inference: Likely longer-form, educational, or detailed content")
            context_parts.append("")
        
        # 5. FACEBOOK METADATA (Secondary - Use with Caution)
        if fb_metadata:
            context_parts.append("=== FACEBOOK METADATA (Secondary) ===")
            if fb_metadata.get("page_name"):
                context_parts.append(f"Advertiser/Brand: {fb_metadata['page_name']} (may not reflect actual video content)")
            
            # Ad creative content (text from the ad) - more reliable than categories
            if fb_metadata.get("ad_creative_bodies"):
                for body in fb_metadata["ad_creative_bodies"]:
                    if body and len(body.strip()) > 10:
                        context_parts.append(f"Ad Text: {body}")
            
            if fb_metadata.get("ad_creative_link_titles"):
                for title in fb_metadata["ad_creative_link_titles"]:
                    if title and len(title.strip()) > 5:
                        context_parts.append(f"Ad Headline: {title}")
            
            if fb_metadata.get("ad_creative_link_descriptions"):
                for desc in fb_metadata["ad_creative_link_descriptions"]:
                    if desc and len(desc.strip()) > 10:
                        context_parts.append(f"Ad Description: {desc}")
            
            # Note about metadata reliability
            context_parts.append("Note: Facebook categories and metadata may not accurately reflect the actual video content")
            context_parts.append("")
        
        return "\n".join(context_parts)
    
    def _build_category_context(self, fb_metadata: Dict, transcript: str, video_analysis: Dict, music_analysis: Dict) -> str:
        """Build context specifically for category prediction."""
        
        context_parts = []
        
        # Video content analysis (most important)
        if transcript and len(transcript) > 20:
            # Use more of the transcript for better category prediction
            transcript_summary = transcript[:800] + "..." if len(transcript) > 800 else transcript
            context_parts.append(f"Video Content/Transcript: {transcript_summary}")
        else:
            # No transcript - focus on visual and audio analysis
            context_parts.append("Video Content: No transcript available - this is likely a VISUAL-ONLY or MUSIC-ONLY video")
            context_parts.append("Analysis Focus: Visual content, music, and technical characteristics rather than spoken content")
        
        # Music analysis (crucial for no-transcript videos)
        if music_analysis:
            context_parts.append(f"Music Genre: {', '.join(music_analysis.get('suggested_genres', []))}")
            context_parts.append(f"Music Mood: {', '.join(music_analysis.get('mood_tags', []))}")
            context_parts.append(f"Music Tempo: {music_analysis.get('tempo_classification', 'Unknown')}")
            context_parts.append(f"Music Energy: {music_analysis.get('energy_level', 'Unknown')}")
            context_parts.append(f"Music Instruments: {', '.join(music_analysis.get('suggested_instruments', []))}")
            
            # Use music to infer content type
            if music_analysis.get('suggested_genres'):
                genres = music_analysis.get('suggested_genres', [])
                if any(genre.lower() in ['pop', 'rock', 'hip hop', 'electronic'] for genre in genres):
                    context_parts.append("Content Inference: Likely entertainment or lifestyle content based on popular music genres")
                elif any(genre.lower() in ['classical', 'ambient', 'meditation'] for genre in genres):
                    context_parts.append("Content Inference: Likely wellness, relaxation, or educational content based on calming music")
        
        # Video technical details (helpful for content type inference)
        if video_analysis:
            if video_analysis.get("metadata", {}).get("duration_sec"):
                duration = video_analysis["metadata"]["duration_sec"]
                context_parts.append(f"Video Length: {duration} seconds")
                
                # Infer content type from duration
                if duration < 15:
                    context_parts.append("Content Inference: Short video - likely social media content, quick demo, or teaser")
                elif duration < 60:
                    context_parts.append("Content Inference: Medium video - likely product demo, tutorial, or advertisement")
                else:
                    context_parts.append("Content Inference: Long video - likely educational, entertainment, or detailed review")
            
            # Add quality analysis if available
            if video_analysis.get("quality_analysis"):
                quality = video_analysis["quality_analysis"]
                if quality.get("platform_fit"):
                    platforms = quality["platform_fit"].get("recommended_platforms", [])
                    if platforms:
                        context_parts.append(f"Best Platforms: {', '.join(platforms)}")
                        if "TikTok" in platforms:
                            context_parts.append("Content Inference: Likely short-form, trendy, or viral content")
                        elif "YouTube" in platforms:
                            context_parts.append("Content Inference: Likely longer-form, educational, or detailed content")
        
        # Facebook metadata (secondary - use with caution)
        if fb_metadata:
            if fb_metadata.get("page_name"):
                context_parts.append(f"Advertiser/Brand: {fb_metadata['page_name']} (may not reflect actual video content)")
            
            # Ad creative content (text from the ad) - more reliable than categories
            if fb_metadata.get("ad_creative_bodies"):
                for body in fb_metadata["ad_creative_bodies"]:
                    if body and len(body.strip()) > 10:
                        context_parts.append(f"Ad Text: {body}")
            
            if fb_metadata.get("ad_creative_link_titles"):
                for title in fb_metadata["ad_creative_link_titles"]:
                    if title and len(title.strip()) > 5:
                        context_parts.append(f"Ad Headline: {title}")
            
            if fb_metadata.get("ad_creative_link_descriptions"):
                for desc in fb_metadata["ad_creative_link_descriptions"]:
                    if desc and len(desc.strip()) > 10:
                        context_parts.append(f"Ad Description: {desc}")
            
            # Note about metadata reliability
            context_parts.append("Note: Facebook categories and metadata may not accurately reflect the actual video content")
        
        return "\n".join(context_parts)
    
    def _get_ai_category_prediction(self, context: str) -> Dict[str, any]:
        """Get category prediction from AI."""
        
        # No hardcoded categories - AI determines categories dynamically
        
        prompt = f"""
You are an expert product analyst. Analyze this video and determine what's ACTUALLY being sold.

Video Context:
{context}

SIMPLE 3-STEP ANALYSIS:

STEP 1: What do you SEE?
- If web research or visual analysis shows specific products (shoes, phone, toy) → That's the category
- Trust what's physically visible in the video

STEP 2: What do you HEAR?
- If transcript says "DM us", "we help you", "our service" → Service Provider
- If transcript says "buy now", "get yours", "order today" → Product Seller
- If it's a teaching/example → They're selling the lesson, not the example

STEP 3: Final Decision
- Combine Step 1 + Step 2
- If conflict: Visual products beat vague talk
- If service business: Ignore visual metaphors, focus on CTA

RESPONSE (JSON only, no markdown):
{{
    "main_category": "Specific Category",
    "subcategory": "Specific Product/Service Type",
    "product_name": "Exact name or null",
    "brand_name": "Brand or null",
    "content_type": "Service/Product/Educational",
    "confidence_score": 85,
    "reasoning": "Brief explanation of decision",
    "key_indicators": ["Top 3 indicators that led to this decision"]
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an elite AI content analyst with 20+ years of expertise in video advertising, product marketing, consumer psychology, and market research. You have an exceptional ability to read between the lines, understand context, distinguish metaphors from actual products, and provide hyper-accurate categorizations. You never make surface-level judgments - you analyze deeply and think critically about what's ACTUALLY being sold vs. what's being used as an example or teaching tool. Always respond with valid JSON only, no markdown formatting."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,  # Increased for detailed analysis
                temperature=0.1  # Very low temperature for consistent results
            )
            
            track_openai_call("gpt-4o-mini", "predict_category", None, f"Context length: {len(context)} chars")
            
            # Parse JSON response
            response_text = response.choices[0].message.content.strip()
            print(f"🔍 AI Response: {response_text}")  # Debug output
            
            # Try to extract JSON from response
            try:
                # Find JSON in the response
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    prediction = json.loads(json_str)
                    print(f"✅ Parsed JSON: {prediction}")  # Debug output
                else:
                    raise ValueError("No JSON found in response")
                    
            except (json.JSONDecodeError, ValueError) as e:
                print(f"⚠️ JSON parsing failed: {e}")
                # Fallback: parse manually
                prediction = self._parse_prediction_manually(response_text)
            
            return prediction
            
        except Exception as e:
            print(f"❌ Error getting AI category prediction: {e}")
            raise e
    
    def _parse_prediction_manually(self, response_text: str) -> Dict[str, any]:
        """Manually parse prediction if JSON parsing fails."""
        
        prediction = {
            "main_category": "Unknown",
            "subcategory": "General",
            "product_name": None,
            "brand_name": None,
            "content_type": "Unknown",
            "target_audience": "Unknown",
            "confidence_score": 50,
            "reasoning": "Could not parse AI response - using manual parsing",
            "key_indicators": [],
            "alternative_categories": [],
            "method": "manual_parsing",
            "actual_product_vs_metaphor": "Unable to determine"
        }
        
        print(f"🔧 Manual parsing response: {response_text}")
        
        # Try to extract category name (case insensitive)
        response_lower = response_text.lower()
        for category in self.category_taxonomy.keys():
            if category.lower() in response_lower:
                prediction["main_category"] = category
                print(f"✅ Found category: {category}")
                break
        
        # Try to extract confidence score
        import re
        confidence_matches = re.findall(r'(\d+)', response_text)
        if confidence_matches:
            # Take the first number that looks like a confidence score (0-100)
            for match in confidence_matches:
                score = int(match)
                if 0 <= score <= 100:
                    prediction["confidence_score"] = score
                    print(f"✅ Found confidence score: {score}")
                    break
        
        # Try to extract reasoning
        if "reasoning" in response_lower or "because" in response_lower or "explanation" in response_lower:
            # Try to find a sentence that explains the reasoning
            sentences = response_text.split('.')
            for sentence in sentences:
                if any(word in sentence.lower() for word in ['because', 'since', 'due to', 'reason', 'explanation']):
                    prediction["reasoning"] = sentence.strip()
                    break
        
        return prediction
    
    def _enhance_prediction(self, prediction: Dict, context: str) -> Dict[str, any]:
        """Enhance and validate the prediction."""
        
        # Ensure all fields are present
        if "content_type" not in prediction:
            prediction["content_type"] = "Unknown"
        if "target_audience" not in prediction:
            prediction["target_audience"] = "Unknown"
        if "key_indicators" not in prediction:
            prediction["key_indicators"] = []
        if "alternative_categories" not in prediction:
            prediction["alternative_categories"] = []
        
        # VALIDATION: Reject low-confidence predictions
        confidence = prediction.get("confidence_score", 0)
        
        if confidence < 50:
            print(f"⚠️ Low confidence ({confidence}/100) - marking as uncertain")
            prediction["main_category"] = "Uncertain - Low Confidence"
            prediction["reasoning"] = f"Original: {prediction.get('main_category')} - But confidence too low ({confidence}/100)"
        
        # VALIDATION: Check for contradictions
        category = prediction.get("main_category", "").lower()
        reasoning = prediction.get("reasoning", "").lower()
        
        # Red flags: Category doesn't match reasoning
        if "service" in reasoning and "product" in category:
            print(f"⚠️ Contradiction detected: Reasoning says 'service' but category says 'product'")
            prediction["confidence_score"] = max(40, confidence - 20)  # Reduce confidence
        
        if "product" in reasoning and "service" in category:
            print(f"⚠️ Contradiction detected: Reasoning says 'product' but category says 'service'")
            prediction["confidence_score"] = max(40, confidence - 20)
        
        return prediction
    
    # Removed hardcoded subcategory suggestions - AI determines subcategories dynamically
    
    # Removed hardcoded alternative categories - AI provides alternatives in its response
    
    def _fallback_category_prediction(self, context: str) -> Dict[str, any]:
        """AI-powered fallback when primary AI fails."""
        
        print(f"🤖 AI Fallback: Re-analyzing with simpler prompt...")
        
        # Use a simpler AI prompt as fallback
        simple_prompt = f"""
        Analyze this content and categorize it. Be direct and simple.
        
        Content: {context}
        
        Respond with JSON only:
        {{
            "main_category": "Category Name",
            "subcategory": "Subcategory",
            "product_name": "Product or null",
            "brand_name": "Brand or null",
            "confidence_score": 50,
            "reasoning": "Brief explanation"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a content categorizer. Respond with valid JSON only."},
                    {"role": "user", "content": simple_prompt}
                ],
                max_tokens=200,
                temperature=0.1
            )
            
            response_text = response.choices[0].message.content.strip()
            print(f"🔧 AI Fallback Response: {response_text}")
            
            # Try to parse JSON
            try:
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    prediction = json.loads(json_str)
                    prediction["method"] = "ai_fallback"
                    return prediction
            except:
                pass
                
        except Exception as e:
            print(f"⚠️ AI fallback also failed: {e}")
        
        # Ultimate fallback - minimal response
        return {
            "main_category": "Unknown",
            "subcategory": "General",
            "product_name": None,
            "brand_name": None,
            "content_type": "Unknown",
            "target_audience": "Unknown",
            "confidence_score": 0,
            "reasoning": "AI analysis failed - unable to categorize",
            "key_indicators": [],
            "alternative_categories": [],
            "method": "failed"
        }
    
    # New helper functions for enhanced analysis
    
    def _search_page_category(self, page_name: str) -> Dict:
        """
        Search the web for the page/brand to find its actual category.
        Uses web_search tool to find verified business information.
        """
        try:
            from web_search import web_search
            
            # Search for the page
            search_query = f"{page_name} business type category what they do"
            search_results = web_search(search_query, explanation=f"Finding category for {page_name}")
            
            if not search_results:
                return None
            
            # Use AI to analyze search results
            analysis_prompt = f"""
Based on these web search results about "{page_name}", determine the business category:

{search_results}

Return JSON with:
{{
    "page_name": "{page_name}",
    "category": "Main business category",
    "business_type": "Service/Product/Both",
    "description": "Brief description of what they do",
    "website": "Website if found",
    "confidence": "High/Medium/Low"
}}"""
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a business analyst. Extract business information from search results."},
                    {"role": "user", "content": analysis_prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=300,
                temperature=0.1
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"⚠️ Web search analysis failed: {e}")
            return None
    
    def _detect_cta_and_business_type(self, transcript: str) -> Dict:
        """
        Detect Call-to-Action, business indicators, and metaphor/example usage in transcript.
        """
        if not transcript or len(transcript) < 20:
            return {
                "is_service_provider": False,
                "is_product_seller": False,
                "type": "None",
                "cta_phrases": [],
                "business_keywords": [],
                "has_metaphor": False,
                "metaphor_indicators": []
            }
        
        transcript_lower = transcript.lower()
        
        # CTA Phrases (indicates service provider or direct selling)
        cta_phrases = [
            "send a dm", "dm us", "send us a message", "contact us",
            "reach out", "get in touch", "call us", "email us",
            "we can help", "we offer", "our service", "our services",
            "book now", "schedule", "consultation", "free quote",
            "visit our website", "check out our", "follow us",
            "link in bio", "swipe up", "tap the link"
        ]
        
        # Service Provider Keywords
        service_keywords = [
            "we help", "we create", "we provide", "we offer",
            "our team", "our agency", "our company", "our business",
            "we specialize", "we work with", "we partner with",
            "leave the hard work to us", "we'll take care of",
            "let us handle", "we can assist"
        ]
        
        # Metaphor/Example Indicators (shows they're using examples, not selling that product)
        metaphor_indicators = [
            "this also applies to", "this applies to", "for example",
            "imagine", "let me explain", "this is like", "similarly",
            "the same thing happens", "this happens with", "just like",
            "think about it", "consider this", "picture this"
        ]
        
        # Product Keywords (direct selling)
        product_keywords = [
            "buy now", "shop now", "add to cart", "order now",
            "available now", "in stock", "limited time", "sale",
            "discount", "% off", "get yours", "grab yours"
        ]
        
        # Detect CTAs
        found_ctas = [phrase for phrase in cta_phrases if phrase in transcript_lower]
        found_service_keywords = [kw for kw in service_keywords if kw in transcript_lower]
        found_metaphors = [ind for ind in metaphor_indicators if ind in transcript_lower]
        found_product_keywords = [kw for kw in product_keywords if kw in transcript_lower]
        
        # Determine type
        is_service_provider = len(found_ctas) > 0 or len(found_service_keywords) > 0
        is_product_seller = len(found_product_keywords) > 0
        has_metaphor = len(found_metaphors) > 0
        
        # Determine CTA type
        cta_type = "None"
        if "dm us" in transcript_lower or "send a dm" in transcript_lower:
            cta_type = "Direct Message"
        elif "contact us" in transcript_lower or "reach out" in transcript_lower:
            cta_type = "Contact Request"
        elif "visit" in transcript_lower or "website" in transcript_lower:
            cta_type = "Website Visit"
        elif "buy" in transcript_lower or "shop" in transcript_lower:
            cta_type = "Direct Purchase"
        elif len(found_ctas) > 0:
            cta_type = "General CTA"
        
        return {
            "is_service_provider": is_service_provider,
            "is_product_seller": is_product_seller,
            "type": cta_type,
            "cta_phrases": found_ctas,
            "business_keywords": found_service_keywords + found_product_keywords,
            "has_metaphor": has_metaphor,
            "metaphor_indicators": found_metaphors
        }


def predict_video_category(fb_metadata: Dict = None, 
                          transcript: str = "", 
                          video_analysis: Dict = None,
                          music_analysis: Dict = None,
                          video_path: str = None) -> Dict[str, any]:
    """
    Main function to predict video category using AI.
    
    Args:
        fb_metadata: Facebook ad metadata
        transcript: Video transcript
        video_analysis: Video quality/technical analysis
        music_analysis: Music analysis if applicable
        video_path: Path to video file for visual analysis
        
    Returns:
        Dict with predicted category, subcategory, confidence, and reasoning
    """
    
    predictor = AICategoryPredictor()
    return predictor.predict_category(
        fb_metadata=fb_metadata,
        transcript=transcript,
        video_analysis=video_analysis,
        music_analysis=music_analysis,
        video_path=video_path
    )
