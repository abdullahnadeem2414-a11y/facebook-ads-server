"""
transcript_rewriter.py
Deterministic segmentation + scoring + GPT-based rewrite + variants generator.

Dependencies:
  - pip install nltk spacy openai
  - (optional but recommended) pip install textblob
  - If using spaCy, run: python -m spacy download en_core_web_sm

IMPORTANT:
  - Do NOT hardcode API keys. Set OPENAI_API_KEY in env vars.
"""

import os
import re
import json
import math
import logging
from typing import List, Dict, Tuple, Any
import random

# NLP helpers: prefer spaCy if available
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

# Lightweight sentence tokenizer fallback
import nltk
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

from nltk.tokenize import sent_tokenize

# OpenAI
import openai
from dotenv import load_dotenv
from token_tracker import track_openai_call

# Load environment variables
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    logging.warning("OPENAI_API_KEY not found in env. Set it before using GPT features.")

# Initialize OpenAI client for v1.0+ API
client = openai.OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# -------------------------
# Dynamic pattern detection (no hardcoded keywords)
# -------------------------

def detect_problem_patterns(text: str) -> bool:
    """Detect problem-related content using linguistic patterns."""
    if not text:
        return False
    
    # Negative sentiment indicators
    negative_patterns = [
        r'\b(struggl|fail|los|wast|can\'t|cannot|unable|frustrat)\w*\b',
        r'\b(slow|delay|cost|expensive|charge|problem|issue|difficult)\w*\b',
        r'\b(avoid|prevent|stop|eliminate|reduce)\s+\w+\s+(problem|issue|pain)\b'
    ]
    
    # Pain point indicators
    pain_patterns = [
        r'\b(tired of|sick of|fed up with|struggling with)\b',
        r'\b(wasting|losing|missing out|falling behind)\b',
        r'\b(if only|wish|could be|should be)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in negative_patterns + pain_patterns)

def detect_hook_patterns(text: str) -> bool:
    """Detect hook patterns using linguistic analysis."""
    if not text:
        return False
    
    # Question patterns
    question_patterns = [
        r'^(what if|did you know|you won\'t believe|imagine if|picture this)',
        r'\?$',  # Ends with question mark
        r'\b(ever wonder|ever notice|ever think)\b'
    ]
    
    # Curiosity gaps
    curiosity_patterns = [
        r'\b(secret|hidden|revealed|discovered|shocking|amazing)\b',
        r'\b(one simple|one easy|one quick)\b',
        r'\b(stop|attention|warning|alert)\b'
    ]
    
    # Statistical hooks
    stat_patterns = [
        r'\d+%\s+(of|in|people|users|customers)',
        r'\b(studies show|research proves|data reveals)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in question_patterns + curiosity_patterns + stat_patterns)

def detect_cta_patterns(text: str) -> bool:
    """Detect call-to-action patterns."""
    if not text:
        return False
    
    # Action verbs
    action_patterns = [
        r'\b(click|sign up|buy|start|get|try|register|order|learn|download|join|subscribe)\b',
        r'\b(visit|go to|check out|explore|discover)\b'
    ]
    
    # Urgency indicators
    urgency_patterns = [
        r'\b(now|today|immediately|instantly|right now)\b',
        r'\b(don\'t wait|act fast|limited time|while supplies last)\b'
    ]
    
    # Benefit-driven CTAs
    benefit_patterns = [
        r'\b(get|receive|earn|save|gain|achieve)\s+\w+\s+(free|now|today)\b',
        r'\b(unlock|access|discover|transform)\s+\w+\s+(today|now)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in action_patterns + urgency_patterns + benefit_patterns)

def detect_authority_patterns(text: str) -> bool:
    """Detect authority and credibility patterns."""
    if not text:
        return False
    
    # Social proof indicators
    social_proof_patterns = [
        r'\b(customers|clients|users|people|everyone)\b',
        r'\b(trusted by|used by|recommended by|endorsed by)\b',
        r'\b(reviews|testimonials|ratings|feedback)\b'
    ]
    
    # Credibility indicators
    credibility_patterns = [
        r'\b(years|experience|expert|professional|certified|licensed)\b',
        r'\b(awards|recognized|featured|published|studied)\b',
        r'\b(case study|research|data|statistics|proven)\b'
    ]
    
    # Numerical authority
    numerical_patterns = [
        r'\b\d+\s+(years|months|days|hours)\b',
        r'\b\d+\s+(customers|clients|users|companies)\b',
        r'\b\d+%\s+(success|satisfaction|improvement)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in social_proof_patterns + credibility_patterns + numerical_patterns)

def detect_objection_patterns(text: str) -> bool:
    """Detect objection handling patterns."""
    if not text:
        return False
    
    # Objection acknowledgments
    acknowledgment_patterns = [
        r'\b(but|however|you may|you might|you\'re probably)\b',
        r'\b(I understand|I know|I get it|you\'re right)\b',
        r'\b(concern|worry|think|wonder|question)\b'
    ]
    
    # Risk reversal patterns
    risk_reversal_patterns = [
        r'\b(money back|guarantee|refund|return policy)\b',
        r'\b(risk-free|no risk|satisfaction guaranteed)\b',
        r'\b(try before you buy|test drive|sample)\b'
    ]
    
    # Scarcity patterns
    scarcity_patterns = [
        r'\b(limited|only|exclusive|rare|scarce)\b',
        r'\b(while supplies last|while stocks last|today only)\b',
        r'\b(first come first serve|limited spots|limited time)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in acknowledgment_patterns + risk_reversal_patterns + scarcity_patterns)

def detect_solution_patterns(text: str) -> bool:
    """Detect solution presentation patterns."""
    if not text:
        return False
    
    # Solution introduction
    intro_patterns = [
        r'\b(here\'s how|this is how|the solution is|we solve this)\b',
        r'\b(introducing|presenting|offering|providing)\b',
        r'\b(our|we|us|our team|our company)\b'
    ]
    
    # Process/mechanism patterns
    mechanism_patterns = [
        r'\b(in \d+ steps|step by step|simple process|easy method)\b',
        r'\b(how it works|the process|the method|the system)\b',
        r'\b(unique|proprietary|patented|exclusive)\b'
    ]
    
    # Benefit patterns
    benefit_patterns = [
        r'\b(save|earn|gain|achieve|get|receive)\s+\w+\b',
        r'\b(fast|quick|instant|immediate|rapid)\b',
        r'\b(easy|simple|effortless|automatic)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in intro_patterns + mechanism_patterns + benefit_patterns)

def detect_post_cta_patterns(text: str) -> bool:
    """Detect post-CTA reinforcement patterns."""
    if not text:
        return False
    
    # FOMO patterns
    fomo_patterns = [
        r'\b(don\'t miss|last chance|final opportunity|ending soon)\b',
        r'\b(hurry|act now|time is running out|limited time)\b',
        r'\b(once in a lifetime|never again|exclusive offer)\b'
    ]
    
    # Future pacing patterns
    future_pacing_patterns = [
        r'\b(imagine|picture|visualize|think about)\b',
        r'\b(in the future|tomorrow|next year|soon)\b',
        r'\b(you\'ll be|you\'ll have|you\'ll achieve)\b'
    ]
    
    # Reinforcement patterns
    reinforcement_patterns = [
        r'\b(remember|don\'t forget|keep in mind)\b',
        r'\b(again|once more|just to remind)\b',
        r'\b(transform|change|improve|enhance)\b'
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in fomo_patterns + future_pacing_patterns + reinforcement_patterns)

# -------------------------
# Utility functions
# -------------------------
def sentence_split(text: str) -> List[str]:
    """Split text into sentences using spaCy or NLTK fallback."""
    if nlp:
        doc = nlp(text)
        return [sent.text.strip() for sent in doc.sents if sent.text.strip()]
    else:
        return [s.strip() for s in sent_tokenize(text) if s.strip()]

def contains_any(text: str, keywords: List[str]) -> bool:
    """Check if text contains any of the keywords (legacy function)."""
    t = text.lower()
    return any(k.lower() in t for k in keywords)

def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())

def contains_number(text: str) -> bool:
    """Check if text contains numbers."""
    return bool(re.search(r'\d+', text))

def is_question(text: str) -> bool:
    """Check if text is a question."""
    return text.strip().endswith('?') or text.lower().strip().startswith(tuple(["what if", "did you know", "how to", "want to"]))

def passive_voice_penalty(sentence: str) -> int:
    """
    Simple heuristic penalty for passive voice:
    - If sentence contains 'was|were|is|been' + past participle (very rough)
    Returns 10 if looks passive else 0.
    """
    if re.search(r'\b(was|were|is|been|be)\b\s+\w+ed\b', sentence.lower()):
        return 10
    return 0

def count_power_words(text: str) -> int:
    """Count power words using dynamic patterns."""
    if not text:
        return 0
    
    # Dynamic power word patterns
    power_patterns = [
        r'\b(free|now|guarantee|proven|risk-free|exclusive|limited|instant)\b',
        r'\b(amazing|incredible|revolutionary|breakthrough|game-changing)\b',
        r'\b(secret|hidden|exclusive|premium|professional)\b',
        r'\b(guaranteed|proven|tested|verified|certified)\b'
    ]
    
    text_lower = text.lower()
    count = 0
    for pattern in power_patterns:
        matches = re.findall(pattern, text_lower)
        count += len(matches)
    
    return count

# -------------------------
# Semantic segmentation
# -------------------------
def segment_transcript_semantic(transcript: str) -> Dict[str, str]:
    """
    Returns a dict with keys: hook, problem, authority, solution, objection, cta, post_cta
    Each value is concatenation of assigned sentences (or empty string).
    """
    sentences = sentence_split(transcript)
    sections = {
        "hook": [],
        "problem": [],
        "authority": [],
        "solution": [],
        "objection": [],
        "cta": [],
        "post_cta": []
    }

    # Heuristic: first up to 2 sentences -> hook candidate
    if sentences:
        sections["hook"].append(sentences[0])
        if len(sentences) > 1:
            sections["hook"].append(sentences[1])

    # classify remaining sentences using dynamic pattern detection
    after_cta = False
    for i, sent in enumerate(sentences[2:], start=2):
        # CTA detection
        if detect_cta_patterns(sent):
            sections["cta"].append(sent)
            after_cta = True
            continue

        if after_cta:
            sections["post_cta"].append(sent)
            continue

        # Authority detection
        if detect_authority_patterns(sent) or contains_number(sent):
            sections["authority"].append(sent)
            continue

        # Problem detection
        if detect_problem_patterns(sent):
            sections["problem"].append(sent)
            continue

        # Objection detection
        if detect_objection_patterns(sent):
            sections["objection"].append(sent)
            continue

        # Solution detection
        if detect_solution_patterns(sent):
            sections["solution"].append(sent)
            continue

        # Fallback: append to solution if solution empty else to problem
        if not sections["solution"]:
            sections["solution"].append(sent)
        else:
            sections["problem"].append(sent)

    # join lists into strings
    return {k: " ".join(v).strip() for k, v in sections.items()}

# -------------------------
# Deterministic scoring
# -------------------------
def score_hook(text: str) -> int:
    """Score hook section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    # presence in first sentences
    score += 30 if text else 0
    # curiosity / question patterns
    score += 30 if is_question(text) or detect_hook_patterns(text) else 0
    # power words
    score += min(20, 5 * count_power_words(text))
    # passive penalty
    score -= passive_voice_penalty(text)
    return max(0, min(100, score))

def score_problem(text: str) -> int:
    """Score problem section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    score += 40 if detect_problem_patterns(text) else 0
    # dimensionalization: time, money, status keywords
    dim = 0
    if any(w in text.lower() for w in ["time", "hours", "days", "weeks", "months", "years"]):
        dim += 20
    if any(w in text.lower() for w in ["money", "cost", "price", "pay", "expense"]):
        dim += 20
    if any(w in text.lower() for w in ["reputation", "status", "career", "confidence"]):
        dim += 20
    score += min(40, dim)
    # specificity
    score += 10 if contains_number(text) else 0
    return max(0, min(100, score))

def score_authority(text: str) -> int:
    """Score authority section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    if detect_authority_patterns(text):
        score += 40
    if contains_number(text):
        score += 30
    # social proof detection (words like 'reviews', 'testimonials')
    if any(x in text.lower() for x in ["review", "testimonial", "customer", "clients", "trusted"]):
        score += 30
    return max(0, min(100, score))

def score_solution(text: str) -> int:
    """Score solution section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    if detect_solution_patterns(text):
        score += 40
    # uniqueness heuristics
    if any(x in text.lower() for x in ["unique", "proprietary", "patent", "secret", "mechanism"]):
        score += 30
    if "step" in text.lower() or "3" in text:
        score += 20
    if any(x in text.lower() for x in ["fast", "quick", "instant", "within"]):
        score += 10
    return max(0, min(100, score))

def score_objection(text: str) -> int:
    """Score objection section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    if detect_objection_patterns(text):
        score += 60
    if any(x in text.lower() for x in ["money back", "guarantee", "refund"]):
        score += 20
    if any(x in text.lower() for x in ["limited", "only", "while stocks last", "today only"]):
        score += 20
    return max(0, min(100, score))

def score_cta(text: str) -> int:
    """Score CTA section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    if detect_cta_patterns(text):
        score += 50
    # benefit-driven
    if any(x in text.lower() for x in ["free", "trial", "save", "instantly", "get"]):
        score += 30
    if any(x in text.lower() for x in ["no credit", "no card", "free trial", "risk-free"]):
        score += 20
    return max(0, min(100, score))

def score_post_cta(text: str) -> int:
    """Score post-CTA section (0-100) using dynamic patterns."""
    if not text:
        return 0
    score = 0
    if detect_post_cta_patterns(text):
        score += 40
    if any(x in text.lower() for x in ["again", "remember", "transform", "imagine"]):
        score += 30
    if contains_number(text):
        score += 30
    return max(0, min(100, score))

# aggregate scoring
def deterministic_scoring(sections: Dict[str, str]) -> Dict[str, int]:
    """Score all sections deterministically."""
    return {
        "hook": score_hook(sections.get("hook","")),
        "problem": score_problem(sections.get("problem","")),
        "authority": score_authority(sections.get("authority","")),
        "solution": score_solution(sections.get("solution","")),
        "objection": score_objection(sections.get("objection","")),
        "cta": score_cta(sections.get("cta","")),
        "post_cta": score_post_cta(sections.get("post_cta",""))
    }

def final_score_from_layers(layer_scores: Dict[str, int]) -> int:
    """Calculate weighted final score from layer scores."""
    weights = {
        "hook":0.20,"problem":0.15,"authority":0.15,"solution":0.15,
        "objection":0.15,"cta":0.15,"post_cta":0.05
    }
    total = sum(layer_scores.get(k,0)*weights[k] for k in weights)
    return int(round(total))

# -------------------------
# Weak layer detection
# -------------------------
def find_weak_layers(scores: Dict[str, int], threshold: int = 60) -> List[str]:
    """Find layers with scores below threshold."""
    return [k for k,v in scores.items() if v < threshold]

# -------------------------
# GPT output cleaning
# -------------------------
def clean_gpt_output(text: str) -> str:
    """Clean GPT output by removing prompt leakage and meta-commentary."""
    if not text:
        return ""
    
    # More aggressive cleaning patterns
    leakage_patterns = [
        r'^understood\.?\s*please\s+provide\s+the\s+text.*',
        r'^i\s+understand\.?\s*please\s+provide.*',
        r'^of\s+course!?\s*please\s+provide.*',
        r'^sure!?\s*please\s+provide.*',
        r'^here\'s\s+the\s+improved\s+text:',
        r'^improved\s+text:',
        r'^here\'s\s+the\s+rewritten\s+text:',
        r'^rewritten\s+text:',
        r'^here\s+is\s+the\s+improved\s+version:',
        r'^improved\s+version:',
        r'^here\s+is\s+the\s+rewritten\s+version:',
        r'^rewritten\s+version:',
        r'^note:.*',
        r'^important:.*',
        r'^remember:.*',
        r'^keep\s+in\s+mind:.*',
        r'please\s+provide\s+the\s+text.*',
        r'please\s+provide.*text.*',
    ]
    
    cleaned = text.strip()
    
    # Remove leakage patterns
    for pattern in leakage_patterns:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE | re.MULTILINE)
    
    # Split into sentences and filter aggressively
    sentences = re.split(r'[.!?]+', cleaned)
    filtered_sentences = []
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        # Skip sentences with prompt leakage indicators
        skip_indicators = [
            'please provide', 'understood', 'of course', 'sure', 'here\'s the',
            'improved text', 'rewritten text', 'improved version', 'rewritten version',
            'note:', 'important:', 'remember:', 'keep in mind'
        ]
        
        should_skip = False
        for indicator in skip_indicators:
            if indicator in sentence.lower():
                should_skip = True
                break
        
        if not should_skip:
            filtered_sentences.append(sentence)
    
    result = '. '.join(filtered_sentences).strip()
    
    # Clean up any remaining artifacts
    result = re.sub(r'\.\s*\.', '.', result)  # Remove double periods
    result = re.sub(r'\s+', ' ', result)  # Normalize whitespace
    
    # If we removed everything, return empty string
    if not result or len(result.strip()) < 3:
        return ""
    
    return result

# -------------------------
# GPT rewrite helpers
# -------------------------
def call_gpt_rewrite(layer_name: str, original_text: str, role_tone: str = "conversational", max_tokens: int = 200, temperature: float=0.3) -> str:
    """
    Calls GPT to rewrite a single layer while preserving authenticity and intent.
    """
    if not client:
        raise RuntimeError("OpenAI API key not configured in OPENAI_API_KEY env var.")
    
    system_msg = (
        "You are a skilled editor who helps improve authentic personal stories and experiences. "
        "Your goal is to enhance the emotional impact while preserving the speaker's genuine voice and intent. "
        "Never add corporate buzzwords or sales language to personal, spiritual, or authentic content. "
        "IMPORTANT: Return only the improved text. Do not include any meta-commentary, instructions, or explanations."
    )
    user_msg = (
        f"Improve this {layer_name} text while preserving its authentic voice:\n\n"
        f"{original_text}\n\n"
        "Rules: Keep the same meaning and length. Make subtle improvements only. "
        "Do not add sales language or buzzwords. Return only the improved text."
    )
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # adapt to your available model
            messages=[
                {"role":"system","content":system_msg},
                {"role":"user","content":user_msg}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Track token usage
        track_openai_call("gpt-4o-mini", f"rewrite_{layer_name}", response, f"Layer: {layer_name}, Original: {original_text[:100]}...")
        
        out = response.choices[0].message.content.strip()
        
        # Clean up any prompt leakage or meta-commentary
        out = clean_gpt_output(out)
        
        return out
    except Exception as e:
        logging.exception("GPT rewrite failed")
        # fallback: light deterministic improvement
        return deterministic_fallback_rewrite(original_text, layer_name)

def deterministic_fallback_rewrite(text: str, layer: str) -> str:
    """Minimal rule-based rewrite that preserves authenticity."""
    txt = text.strip()
    if not txt:
        # Don't add content to empty sections - leave them empty
        return ""
    
    # Only make subtle improvements that preserve authenticity
    # Remove hedging words but keep the core message intact
    txt = re.sub(r'\b(maybe|perhaps|might|could)\b', '', txt, flags=re.I)
    
    # For personal/spiritual content, be very conservative
    if any(word in txt.lower() for word in ['ramadan', 'prayer', 'faith', 'spiritual', 'personal', 'experience', 'story']):
        return txt  # Don't modify personal/spiritual content
    
    # Only add gentle improvements for commercial content
    if layer == "hook" and not is_question(txt) and not any(word in txt.lower() for word in ['personal', 'story', 'experience']):
        return "Here's something important: " + txt
    if layer == "cta" and not detect_cta_patterns(txt) and not any(word in txt.lower() for word in ['personal', 'story', 'experience']):
        return txt + " What do you think?"
    
    return txt

# -------------------------
# Merge & variants
# -------------------------
def merge_sections(original: Dict[str,str], rewrites: Dict[str,str]) -> Dict[str,str]:
    """Merge original sections with rewrites."""
    merged = original.copy()
    for k,v in rewrites.items():
        if v and v.strip():
            merged[k] = v.strip()
    return merged

def assemble_transcript_from_sections(sections: Dict[str,str]) -> str:
    """Assemble final transcript from sections."""
    order = ["hook","problem","authority","solution","objection","cta","post_cta"]
    return " ".join([sections.get(k,"") for k in order if sections.get(k,"").strip()])

def generate_variants_from_transcript(base_transcript: str, n: int = 5, temperature: float = 0.8) -> List[Dict[str,str]]:
    """
    Ask GPT to produce N variants while preserving authenticity.
    """
    if not client:
        raise RuntimeError("OpenAI API key not configured.")
    
    # Detect if content is personal/spiritual
    is_personal = any(word in base_transcript.lower() for word in ['ramadan', 'prayer', 'faith', 'spiritual', 'personal', 'experience', 'story', 'my', 'i feel', 'i believe'])
    
    if is_personal:
        system = "You are a thoughtful editor who creates authentic variations of personal stories and experiences. Preserve the genuine, heartfelt tone."
        user = (
            f"Base transcript:\n{base_transcript}\n\n"
            f"Create {n} authentic variations that maintain the same emotional core and personal voice. "
            "Each variant should feel natural and genuine, not salesy. "
            "Return JSON: {\"variants\": [{\"id\":\"v1\",\"script\":\"...\"}, ...]}"
        )
    else:
        system = "You are a skilled copywriter who creates authentic variations for commercial content. Focus on different emotional angles while maintaining genuineness."
        user = (
            f"Base transcript:\n{base_transcript}\n\n"
            f"Create {n} distinct variations with different emotional approaches. "
            "Keep them authentic and engaging, not overly salesy. "
            "Return JSON: {\"variants\": [{\"id\":\"v1\",\"script\":\"...\"}, ...]}"
        )
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
            temperature=temperature,
            max_tokens=800
        )
        
        # Track token usage
        track_openai_call("gpt-4o-mini", "generate_variants", resp, f"Base transcript: {base_transcript[:100]}..., Variants: {n}")
        
        content = resp.choices[0].message.content.strip()
        
        # Clean the content first
        content = clean_gpt_output(content)
        
        # try to extract JSON from reply
        try:
            j = json.loads(re.sub(r'^[^\\{]*', '', content))  # trim leading text
            return j.get("variants", [])
        except Exception:
            # fallback: naive splitting by lines into variants
            parts = re.split(r'\n\s*\n', content)
            variants = []
            for i,p in enumerate(parts[:n], start=1):
                cleaned_part = clean_gpt_output(p.strip())
                if cleaned_part:  # Only add non-empty variants
                    variants.append({"id": f"v{i}", "script": cleaned_part})
            return variants
    except Exception as e:
        logging.exception("GPT variants generation failed")
        # fallback duplicates
        return [{"id": f"v{i}", "script": base_transcript} for i in range(1, n+1)]

# -------------------------
# Content type detection
# -------------------------
def detect_content_type(transcript: str) -> str:
    """Detect if content is personal/spiritual, commercial, or educational."""
    text_lower = transcript.lower()
    
    # Personal/spiritual indicators
    personal_indicators = ['ramadan', 'prayer', 'faith', 'spiritual', 'personal', 'my story', 'my experience', 'i feel', 'i believe', 'i went through', 'i learned', 'my journey']
    
    # Commercial indicators  
    commercial_indicators = ['buy', 'sell', 'product', 'service', 'price', 'cost', 'free trial', 'sign up', 'click here', 'order now', 'limited time']
    
    # Educational indicators
    educational_indicators = ['learn', 'teach', 'how to', 'tips', 'guide', 'tutorial', 'explain', 'understand', 'knowledge']
    
    personal_score = sum(1 for indicator in personal_indicators if indicator in text_lower)
    commercial_score = sum(1 for indicator in commercial_indicators if indicator in text_lower)
    educational_score = sum(1 for indicator in educational_indicators if indicator in text_lower)
    
    if personal_score > commercial_score and personal_score > educational_score:
        return "personal"
    elif commercial_score > personal_score and commercial_score > educational_score:
        return "commercial"
    else:
        return "educational"

# -------------------------
# Main processing function
# -------------------------
def process_transcript(transcript: str, rewrite_threshold: int = 60, generate_n_variants: int = 3, tone: str = "conversational") -> Dict[str, Any]:
    """
    Full pipeline with content-aware processing:
      - detect content type
      - segment
      - deterministic scoring
      - call GPT for weak layers (with appropriate approach)
      - merge
      - generate variants
      - rescore
    """
    result = {}
    
    # Detect content type and adjust approach
    content_type = detect_content_type(transcript)
    result["content_type"] = content_type
    
    # Adjust threshold based on content type
    if content_type == "personal":
        # Be more conservative with personal content
        effective_threshold = max(rewrite_threshold, 70)
        result["rewrite_approach"] = "conservative"
    elif content_type == "educational":
        # Moderate approach for educational content
        effective_threshold = max(rewrite_threshold, 65)
        result["rewrite_approach"] = "moderate"
    else:
        # Standard approach for commercial content
        effective_threshold = rewrite_threshold
        result["rewrite_approach"] = "standard"
    
    sections = segment_transcript_semantic(transcript)
    result["original_sections"] = sections.copy()

    scores_before = deterministic_scoring(sections)
    result["scores_before"] = scores_before
    result["final_score_before"] = final_score_from_layers(scores_before)

    weak = find_weak_layers(scores_before, threshold=effective_threshold)
    result["weak_layers"] = weak

    rewrites = {}
    for layer in weak:
        orig = sections.get(layer, "")
        
        # Skip empty sections for personal content to preserve authenticity
        if content_type == "personal" and not orig.strip():
            rewrites[layer] = ""
            continue
            
        try:
            # Use content-aware rewrite approach
            if content_type == "personal":
                # For personal content, be very gentle and preserve authenticity
                rewritten = call_gpt_rewrite(layer, orig, role_tone="authentic", temperature=0.2)
            else:
                # For commercial/educational content, use standard approach
                rewritten = call_gpt_rewrite(layer, orig, role_tone=tone)
        except Exception as e:
            rewritten = deterministic_fallback_rewrite(orig, layer)
        rewrites[layer] = rewritten
    result["rewrites"] = rewrites

    merged = merge_sections(sections, rewrites)
    result["merged_sections"] = merged
    final_transcript = assemble_transcript_from_sections(merged)
    result["optimized_transcript"] = final_transcript

    # rescore
    scores_after = deterministic_scoring(merged)
    result["scores_after"] = scores_after
    result["final_score_after"] = final_score_from_layers(scores_after)

    # improvements diff
    improvements = []
    for k in sections:
        if sections[k].strip() != merged[k].strip():
            improvements.append({"layer":k, "old": sections[k], "new": merged[k]})
    result["improvements"] = improvements

    # generate variants
    variants = generate_variants_from_transcript(final_transcript, n=generate_n_variants)
    result["variants"] = variants

    return result

# -------------------------
# Example usage
# -------------------------
if __name__ == "__main__":
    sample = (
        "Hi everyone, today I want to tell you about our new tool. "
        "Many companies waste money on ads that don't work. "
        "We have been in business for 2 years and helped some clients. "
        "Our platform analyzes video and gives suggestions. "
        "But you may worry about price. "
        "Sign up at our website. "
        "Don't miss out."
    )
    out = process_transcript(sample, rewrite_threshold=60, generate_n_variants=3)
    print(json.dumps(out, indent=2))
