"""
Advanced Transcript Analysis Engine
AI-powered analysis using OpenAI for conversion optimization, emotional arc analysis, and multilingual support
"""

import re
import nltk
import numpy as np
from collections import Counter, defaultdict
from typing import List, Dict, Tuple, Any
import statistics
import openai
import json
import os
from dotenv import load_dotenv
from token_tracker import track_openai_call

# Load environment variables
load_dotenv()

# Get API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is not set. Please check your .env file.")

# Initialize OpenAI client
client = openai.OpenAI(api_key=OPENAI_API_KEY)

def detect_language(text: str) -> str:
    """Quick language detection for multilingual support."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a language detection expert. Return only the ISO language code (e.g., 'en', 'es', 'fr', 'de', etc.) for the detected language."},
                {"role": "user", "content": f"Detect the language of this text: {text[:100]}..."}
            ],
            temperature=0,
            max_tokens=10
        )
        
        # Track token usage
        track_openai_call("gpt-4o-mini", "detect_language", response, f"Text sample: {text[:100]}...")
        
        detected = response.choices[0].message.content.strip().lower()
        return detected[:2]  # Extract only the first 2 characters (ISO code)
        
    except Exception as e:
        print(f"Language detection error: {e}")
        return "en"  # Default to English

class TranscriptAnalyzer:
    """Advanced transcript analysis for conversion optimization."""
    
    def __init__(self, language="en", gpt_model="gpt-4o-mini"):
        self.language = language
        self.gpt_model = gpt_model
        self._setup_nltk_data()
        self.language_names = self._get_language_names()
    
    def _get_language_names(self) -> Dict[str, str]:
        """Get language names for multilingual support."""
        return {
            'en': 'English',
            'es': 'Spanish', 
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'zh': 'Chinese',
            'ja': 'Japanese',
            'ko': 'Korean',
            'ar': 'Arabic',
            'hi': 'Hindi',
            'th': 'Thai',
            'vi': 'Vietnamese',
            'id': 'Indonesian',
            'ms': 'Malay',
            'tr': 'Turkish',
            'pl': 'Polish',
            'nl': 'Dutch',
            'sv': 'Swedish',
            'da': 'Danish',
            'no': 'Norwegian',
            'fi': 'Finnish'
        }
        
    def _setup_nltk_data(self):
        """Ensure required NLTK data is available."""
        try:
            nltk.data.find('tokenizers/punkt_tab')
        except LookupError:
            nltk.download('punkt_tab', quiet=True)
        
        try:
            nltk.data.find('taggers/averaged_perceptron_tagger')
        except LookupError:
            nltk.download('averaged_perceptron_tagger', quiet=True)
    
    def analyze_transcript(self, transcript: str) -> Dict[str, Any]:
        """Comprehensive transcript analysis using OpenAI AI."""
        if not transcript or len(transcript.strip()) < 10:
            return {
                'error': 'Transcript too short or empty',
                'status': 'incomplete'
            }
        
        # Basic cleaning
        clean_transcript = self._clean_transcript(transcript)
        
        # Use OpenAI for comprehensive analysis
        ai_analysis = self._get_openai_analysis(clean_transcript)
        
        analysis = {
            'basic_stats': self._calculate_basic_stats(clean_transcript),
            'language': self.language,
            'language_name': self.language_names.get(self.language, 'English'),
            'openai_analysis': ai_analysis,
            'conversion_killers': ai_analysis.get('conversion_killers', {}),
            'emotional_arc': ai_analysis.get('emotional_arc', {}),
            'readability': ai_analysis.get('readability', {}),
            'persuasion_patterns': ai_analysis.get('persuasion_patterns', {}),
            'speech_pacing': ai_analysis.get('speech_pacing', {}),
            'demographic_fit': ai_analysis.get('demographic_fit', {}),
            'psychological_triggers': ai_analysis.get('psychological_triggers', {}),
            'competitive_patterns': ai_analysis.get('competitive_patterns', {}),
            'recommendations': ai_analysis.get('recommendations', []),
            'score': ai_analysis.get('overall_score', 0),
            'status': 'analyzed'
        }
        
        return analysis
    
    def _clean_transcript(self, transcript: str) -> str:
        """Clean and normalize transcript text."""
        # Remove extra whitespace and normalize capitalization
        text = re.sub(r'\s+', ' ', transcript.strip())
        
        # Split into sentences for analysis
        sentences = re.split(r'[.!?]+', text)
        
        # Clean each sentence
        clean_sentences = []
        for sentence in sentences:
            clean_sentence = sentence.strip()
            if len(clean_sentence) > 3:  # Ignore very short fragments
                clean_sentences.append(clean_sentence)
        
        return ' '.join(clean_sentences)
    
    def _calculate_basic_stats(self, transcript: str) -> Dict[str, Any]:
        """Calculate basic transcript statistics."""
        sentences = re.split(r'[.!?]+', transcript)
        words = transcript.split()
        
        # Remove empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return {
            'word_count': len(words),
            'sentence_count': len(sentences),
            'char_count': len(transcript),
            'avg_words_per_sentence': len(words) / len(sentences) if sentences else 0,
            'avg_chars_per_word': len(transcript) / len(words) if words else 0,
            'estimated_speech_time': len(words) * 0.5,  # Assuming 120 WPM speech rate
            'has_numbers': bool(re.search(r'\d+', transcript)),
            'has_urls': bool(re.search(r'https?://', transcript)),
            'has_hashtags': bool(re.search(r'#\w+', transcript))
        }
    
    def _get_openai_analysis(self, transcript: str) -> Dict[str, Any]:
        """Get comprehensive analysis using OpenAI API with multilingual support."""
        
        language_name = self.language_names.get(self.language, 'English')
        
        prompt = f"""
        You are an expert marketing analyst and copywriter specializing in conversion optimization. 
        Analyze the following transcript written in {language_name} and provide a comprehensive analysis.

        Transcript: "{transcript}"

        Please analyze and return a JSON object with the following structure:

        {{
            "conversion_killers": {{
                "detected_phrases": ["list of phrases that kill conversions"],
                "categories": {{
                    "confidence_killers": ["phrases that undermine confidence"],
                    "urgency_destroyers": ["phrases that reduce urgency"],
                    "trust_blockers": ["phrases that hurt trust"],
                    "overwhelming_language": ["phrases that overwhelm audience"],
                    "passive_voice": ["passive voice constructions"],
                    "weak_starters": ["weak opening words"],
                    "uncertainty_indicators": ["words showing uncertainty"]
                }},
                "killer_score": 0-100,
                "assessment": "description of conversion potential"
            }},
            "emotional_arc": {{
                "arc_type": "uplifting/recovery/declining/hooking/consistently_positive/consistently_negative/balanced",
                "sentiment_trend": "improving/declining/stable",
                "emotional_highlights": ["key emotional moments"],
                "emotional_consistency": 0-100
            }},
            "readability": {{
                "readability_level": "Very Easy/Easy/Fairly Easy/Standard/Fairly Difficult/Difficult/Very Difficult",
                "complexity": "low/medium/high",
                "recommended_audience": "description of ideal audience"
            }},
            "persuasion_patterns": {{
                "techniques_detected": ["urgency", "social_proof", "authority", "benefits", "etc"],
                "persuasion_strength": "Very Strong/Strong/Moderate/Weak/Very Weak",
                "cta_effectiveness": 0-100,
                "social_proof_elements": ["identified social proof"]
            }},
            "speech_pacing": {{
                "avg_words_per_sentence": number,
                "pacing_score": 0-100,
                "rhythm_assessment": "Good pacing/Needs improvement"
            }},
            "demographic_fit": {{
                "target_demographic": "generation identified",
                "language_fit": 0-100,
                "cultural_relevance": "description"
            }},
            "psychological_triggers": {{
                "loss_aversion": 0-100,
                "social_proof": 0-100,
                "scarcity": 0-100,
                "authority": 0-100,
                "reciprocity": 0-100,
                "commitment": 0-100,
                "overall_psychological_impact": "High/Moderate/Low"
            }},
            "competitive_patterns": {{
                "competitive_advantage": "High/Moderate/Low",
                "unique_elements": ["unique selling propositions"],
                "industry_alignment": 0-100
            }},
            "recommendations": [
                "specific actionable recommendation 1",
                "specific actionable recommendation 2",
                "etc"
            ],
            "overall_score": 0-100
        }}

        Important: 
        - All analysis should be sensitive to {language_name} language patterns and cultural context
        - Provide specific, actionable recommendations
        - Score everything from 0-100
        - Focus on conversion optimization and persuasion psychology
        - Consider the multilingual audience if applicable
        
        Return only the JSON object, no additional text.
        """
        
        try:
            response = client.chat.completions.create(
                model=self.gpt_model,
                messages=[
                    {"role": "system", "content": "You are a marketing analytics expert specializing in conversion optimization. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            # Track token usage
            track_openai_call(self.gpt_model, "analyze_transcript", response, f"Language: {self.language}, Transcript length: {len(transcript)} chars")
            
            # Parse the JSON response
            analysis_text = response.choices[0].message.content.strip()
            # Remove any markdown formatting if present
            if analysis_text.startswith('```json'):
                analysis_text = analysis_text.replace('```json', '').replace('```', '')
            
            return json.loads(analysis_text)
            
        except Exception as e:
            print(f"OpenAI API Error: {e}")
            # Fallback to basic analysis
            return {
                "conversion_killers": {"detected_phrases": [], "killer_score": 50, "assessment": "Unable to analyze"},
                "emotional_arc": {"arc_type": "unknown", "sentiment_trend": "unknown"},
                "readability": {"readability_level": "Unknown", "complexity": "unknown"},
                "persuasion_patterns": {"techniques_detected": [], "persuasion_strength": "Unknown"},
                "speech_pacing": {"avg_words_per_sentence": 0, "pacing_score": 50},
                "demographic_fit": {"target_demographic": "unknown", "language_fit": 50},
                "psychological_triggers": {"overall_psychological_impact": "Unknown"},
                "competitive_patterns": {"competitive_advantage": "Unknown"},
                "recommendations": ["Unable to analyze transcript due to API error"],
                "overall_score": 50
            }

# Convenience functions for integration
def analyze_transcript_full(transcript: str, auto_detect_language: bool = True, language: str = "en") -> Dict[str, Any]:
    """Full transcript analysis for direct use with auto language detection."""
    if auto_detect_language:
        detected_lang = detect_language(transcript)
        analyzer = TranscriptAnalyzer(language=detected_lang)
    else:
        analyzer = TranscriptAnalyzer(language=language)
    return analyzer.analyze_transcript(transcript)

def get_transcript_score(transcript: str, auto_detect_language: bool = True, language: str = "en") -> int:
    """Quick transcript scoring function with auto language detection."""
    if auto_detect_language:
        detected_lang = detect_language(transcript)
        analyzer = TranscriptAnalyzer(language=detected_lang)
    else:
        analyzer = TranscriptAnalyzer(language=language)
    analysis = analyzer.analyze_transcript(transcript)
    return analysis.get('score', 0)

def get_transcript_recommendations(transcript: str, auto_detect_language: bool = True, language: str = "en") -> List[str]:
    """Get recommendations for transcript improvement with auto language detection."""
    if auto_detect_language:
        detected_lang = detect_language(transcript)
        analyzer = TranscriptAnalyzer(language=detected_lang)
    else:
        analyzer = TranscriptAnalyzer(language=language)
    analysis = analyzer.analyze_transcript(transcript)
    return analysis.get('recommendations', [])
