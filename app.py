from flask import Flask, render_template_string, request
import asyncio
import os
from dotenv import load_dotenv
from scraper import scrape_fb_ad_video
from analyzer import analyze_video

# Load environment variables
load_dotenv()

# FFmpeg should be available in system PATH

app = Flask(__name__)

# Add custom filter for number formatting
@app.template_filter('format_number')
def format_number(value):
    """Format numbers with commas for better readability"""
    if value is None:
        return 0
    return f"{value:,}"

HTML_FORM = """
<!DOCTYPE html>
<html>
<head>
    <title>FB Ad Video Analyzer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .section { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
        .section h3 { margin-top: 0; color: #1877f2; }
        .metadata-item { margin: 5px 0; }
        .metadata-label { font-weight: bold; color: #333; }
        pre { background: #f5f5f5; padding: 10px; border-radius: 3px; overflow-x: auto; }
        input[type="text"] { padding: 10px; margin: 10px 0; }
        button { padding: 10px 20px; background: #1877f2; color: white; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #145dbf; }
    </style>
</head>
<body>
    <h2>Facebook Ad Video Analyzer</h2>
    <form action="/get_video" method="post">
        <input type="text" name="url" placeholder="Paste Facebook Ad Library URL here" size="80">
        <br>
        <label style="margin: 10px 0; display: inline-block;">
            <input type="checkbox" name="fast_mode" checked> 
            <strong>Fast Mode</strong> (2-5 min) - Skip similar video search (saves 10-20 minutes)
        </label>
        <button type="submit">Analyze Video</button>
    </form>
    
    {% if video_url %}
        <div class="section">
            <h3>📹 Extracted Video URL</h3>
            <p><a href="{{ video_url }}" target="_blank">{{ video_url[:100] }}...</a></p>
        </div>
        
        {% if fb_metadata %}
        
        <!-- PAGE INFORMATION -->
        <div class="section">
            <h3>📄 Page Information</h3>
            {% if fb_metadata.page_name %}
            <div class="metadata-item">
                <span class="metadata-label">Page Name (Advertiser):</span> {{ fb_metadata.page_name }}
            </div>
            {% endif %}
            {% if fb_metadata.page_id %}
            <div class="metadata-item">
                <span class="metadata-label">Page ID:</span> {{ fb_metadata.page_id }}
            </div>
            {% endif %}
        </div>
        
        <!-- AI CATEGORY PREDICTION -->
        {% if ai_category_prediction and not ai_category_prediction.get('error') %}
        <div class="section" style="background: #e8f5e9; border-left: 4px solid #4caf50;">
            <h3>🤖 AI-Powered Category Prediction</h3>
            <p style="color: #555; font-style: italic;">AI analysis of actual video content to predict the most accurate category</p>
            
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div>
                        <div style="font-size: 24px; font-weight: bold; color: #4caf50; margin-bottom: 10px;">
                            {{ ai_category_prediction.main_category }}
                        </div>
                        <div style="color: #666; margin-bottom: 15px;">
                            <strong>Subcategory:</strong> {{ ai_category_prediction.subcategory }}
                        </div>
                        <div style="color: #666;">
                            <strong>Confidence:</strong> 
                            <span style="color: {{ '#4caf50' if ai_category_prediction.confidence_score >= 80 else '#ff9800' if ai_category_prediction.confidence_score >= 60 else '#f44336' }}; font-weight: bold;">
                                {{ ai_category_prediction.confidence_score }}/100
                            </span>
                        </div>
                    </div>
                    <div>
                        <div style="color: #666; margin-bottom: 10px;">
                            <strong>AI Reasoning:</strong>
                        </div>
                        <div style="background: #f5f5f5; padding: 10px; border-radius: 5px; font-style: italic;">
                            {{ ai_category_prediction.reasoning }}
                        </div>
                    </div>
                </div>
            </div>
            
            {% if ai_category_prediction.alternative_categories %}
            <div style="background: white; padding: 15px; border-radius: 8px; margin: 15px 0;">
                <h4 style="color: #333; margin-top: 0;">🔄 Alternative Categories</h4>
                {% for alt in ai_category_prediction.alternative_categories %}
                <div style="display: inline-block; margin: 5px; padding: 8px 15px; background: #f0f0f0; border-radius: 20px;">
                    <strong>{{ alt.category }}</strong> ({{ alt.relevance_score }} matches)
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            {% if ai_category_prediction.category_keywords %}
            <div style="background: white; padding: 15px; border-radius: 8px; margin: 15px 0;">
                <h4 style="color: #333; margin-top: 0;">🔑 Category Keywords</h4>
                <div style="color: #666;">
                    {{ ai_category_prediction.category_keywords|join(', ') }}
                </div>
            </div>
            {% endif %}
        </div>
        {% endif %}
        
        <!-- CATEGORIES & CLASSIFICATION -->
        {% if fb_metadata.ad_category or fb_metadata.page_category or fb_metadata.business_type or fb_metadata.industry or fb_metadata.special_ad_category %}
        <div class="section" style="background: #f3e5f5; border-left: 4px solid #9c27b0;">
            <h3>🏷️ Facebook Ad Categories & Classification</h3>
            <p style="color: #555; font-style: italic;">Original categories from Facebook ad metadata</p>
            
            {% if fb_metadata.ad_category %}
            <div class="metadata-item">
                <span class="metadata-label">📂 Ad Category:</span> 
                <span style="background: #9c27b0; color: white; padding: 3px 10px; border-radius: 15px; font-size: 14px;">
                    {{ fb_metadata.ad_category }}
                </span>
            </div>
            {% endif %}
            
            {% if fb_metadata.ad_subcategory %}
            <div class="metadata-item">
                <span class="metadata-label">📁 Subcategory:</span> {{ fb_metadata.ad_subcategory }}
            </div>
            {% endif %}
            
            {% if fb_metadata.page_category %}
            <div class="metadata-item">
                <span class="metadata-label">📄 Page Category:</span> {{ fb_metadata.page_category }}
            </div>
            {% endif %}
            
            {% if fb_metadata.business_type %}
            <div class="metadata-item">
                <span class="metadata-label">🏢 Business Type:</span> {{ fb_metadata.business_type }}
            </div>
            {% endif %}
            
            {% if fb_metadata.industry %}
            <div class="metadata-item">
                <span class="metadata-label">🏭 Industry:</span> 
                <strong>{{ fb_metadata.industry }}</strong>
            </div>
            {% endif %}
            
            {% if fb_metadata.product_category %}
            <div class="metadata-item">
                <span class="metadata-label">🛍️ Product Category:</span> {{ fb_metadata.product_category }}
            </div>
            {% endif %}
            
            {% if fb_metadata.special_ad_category %}
            <div class="metadata-item" style="background: #fff3e0; padding: 10px; border-radius: 5px; margin-top: 10px;">
                <span class="metadata-label">⚠️ Special Ad Category:</span> 
                <span style="background: #ff9800; color: white; padding: 3px 10px; border-radius: 15px; font-weight: bold;">
                    {{ fb_metadata.special_ad_category }}
                </span>
                <br>
                <small style="color: #666; font-style: italic;">
                    {% if fb_metadata.special_ad_category == 'Political' %}
                    This is a political or social issues ad, subject to special transparency requirements.
                    {% elif fb_metadata.special_ad_category == 'Housing' %}
                    This ad is related to housing opportunities.
                    {% elif fb_metadata.special_ad_category == 'Employment' %}
                    This ad is related to employment opportunities.
                    {% elif fb_metadata.special_ad_category == 'Credit' %}
                    This ad is related to credit opportunities.
                    {% endif %}
                </small>
            </div>
            {% endif %}
        </div>
        {% endif %}
        
        <!-- AD CREATIVE FIELDS (Most Important!) -->
        <div class="section" style="background: #fff8e1;">
            <h3>✍️ Ad Creative Fields (Advertiser-Provided Text)</h3>
            
            {% if fb_metadata.ad_creative_bodies %}
            <div class="metadata-item">
                <span class="metadata-label">📝 Ad Creative Bodies (Main Text):</span>
                {% for body in fb_metadata.ad_creative_bodies %}
                <pre style="margin: 10px 0;">{{ body }}</pre>
                {% endfor %}
            </div>
            {% endif %}
            
            {% if fb_metadata.ad_creative_link_titles %}
            <div class="metadata-item">
                <span class="metadata-label">📌 Link Titles (Headlines):</span>
                <ul>
                {% for title in fb_metadata.ad_creative_link_titles %}
                    <li><strong>{{ title }}</strong></li>
                {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            {% if fb_metadata.ad_creative_link_captions %}
            <div class="metadata-item">
                <span class="metadata-label">🏷️ Link Captions (Under Video/Link):</span>
                <ul>
                {% for caption in fb_metadata.ad_creative_link_captions %}
                    <li>{{ caption }}</li>
                {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            {% if fb_metadata.ad_creative_link_descriptions %}
            <div class="metadata-item">
                <span class="metadata-label">📋 Link Descriptions:</span>
                {% for desc in fb_metadata.ad_creative_link_descriptions %}
                <pre style="margin: 10px 0;">{{ desc }}</pre>
                {% endfor %}
            </div>
            {% endif %}
        </div>
        
        <!-- AD IDENTIFICATION -->
        <div class="section">
            <h3>🆔 Ad Identification</h3>
            {% if fb_metadata.ad_id %}
            <div class="metadata-item">
                <span class="metadata-label">Ad ID:</span> {{ fb_metadata.ad_id }}
            </div>
            {% endif %}
            {% if fb_metadata.ad_creation_time %}
            <div class="metadata-item">
                <span class="metadata-label">Ad Creation Time:</span> {{ fb_metadata.ad_creation_time }}
            </div>
            {% endif %}
            {% if fb_metadata.ad_start_date %}
            <div class="metadata-item">
                <span class="metadata-label">Started Running:</span> {{ fb_metadata.ad_start_date }}
            </div>
            {% endif %}
            {% if fb_metadata.ad_snapshot_url %}
            <div class="metadata-item">
                <span class="metadata-label">Ad Snapshot URL:</span> 
                <a href="{{ fb_metadata.ad_snapshot_url }}" target="_blank">View Original</a>
            </div>
            {% endif %}
        </div>
        
        <!-- AUDIENCE & TRANSPARENCY -->
        <div class="section">
            <h3>🌍 Audience & Transparency Info</h3>
            {% if fb_metadata.ad_active_status %}
            <div class="metadata-item">
                <span class="metadata-label">Status:</span> 
                <span style="color: {{ 'green' if fb_metadata.ad_active_status == 'ACTIVE' else 'red' }}; font-weight: bold;">
                    {{ fb_metadata.ad_active_status }}
                </span>
            </div>
            {% endif %}
            {% if fb_metadata.platforms %}
            <div class="metadata-item">
                <span class="metadata-label">Platforms:</span> {{ fb_metadata.platforms|join(', ') }}
            </div>
            {% endif %}
            {% if fb_metadata.ad_reached_countries %}
            <div class="metadata-item">
                <span class="metadata-label">Countries Reached:</span> {{ fb_metadata.ad_reached_countries|join(', ') }}
            </div>
            {% endif %}
            {% if fb_metadata.languages %}
            <div class="metadata-item">
                <span class="metadata-label">Languages:</span> {{ fb_metadata.languages|join(', ') }}
            </div>
            {% endif %}
            {% if fb_metadata.estimated_audience_size %}
            <div class="metadata-item">
                <span class="metadata-label">Estimated Audience Size:</span> {{ fb_metadata.estimated_audience_size }} people
            </div>
            {% endif %}
        </div>
        
        <!-- SPEND & PERFORMANCE -->
        {% if fb_metadata.impressions or fb_metadata.spend or fb_metadata.funding_entity %}
        <div class="section" style="background: #e8f5e9;">
            <h3>💰 Spend & Performance (Political/Issue Ads)</h3>
            {% if fb_metadata.impressions %}
            <div class="metadata-item">
                <span class="metadata-label">Impressions:</span> {{ fb_metadata.impressions }}
            </div>
            {% endif %}
            {% if fb_metadata.spend %}
            <div class="metadata-item">
                <span class="metadata-label">Amount Spent:</span> {{ fb_metadata.currency }} {{ fb_metadata.spend }}
            </div>
            {% endif %}
            {% if fb_metadata.funding_entity %}
            <div class="metadata-item">
                <span class="metadata-label">Funded By:</span> {{ fb_metadata.funding_entity }}
            </div>
            {% endif %}
            {% if fb_metadata.demographic_distribution %}
            <div class="metadata-item">
                <span class="metadata-label">Demographic Distribution:</span><br>
                <pre>{{ fb_metadata.demographic_distribution }}</pre>
            </div>
            {% endif %}
        </div>
        {% endif %}
        
        {% endif %}
        
        <!-- AI-POWERED CROSS-PLATFORM SEARCH KEYWORDS -->
        {% if search_keywords %}
        <div class="section" style="background: #e3f2fd; border: 2px solid #1976d2;">
            <h3>🤖 AI-Powered Cross-Platform Search Keywords</h3>
            <p style="color: #555; font-style: italic;">AI-generated keywords that actually lead to similar videos on YouTube, TikTok, and Instagram</p>
            
            {% if search_keywords.youtube_search_queries %}
            <div class="metadata-item" style="margin-top: 15px;">
                <span class="metadata-label" style="color: #ff0000;">▶️ YouTube Search Queries:</span>
                <ul style="margin-top: 10px;">
                {% for query in search_keywords.youtube_search_queries %}
                    <li style="background: #fff; padding: 8px; margin: 5px 0; border-radius: 3px;">
                        <a href="https://www.youtube.com/results?search_query={{ query|urlencode }}" target="_blank" style="text-decoration: none; color: #1976d2;">
                            🔗 {{ query }}
                        </a>
                    </li>
                {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            {% if search_keywords.tiktok_search_queries %}
            <div class="metadata-item" style="margin-top: 15px;">
                <span class="metadata-label" style="color: #000;">🎵 TikTok Search Queries:</span>
                <ul style="margin-top: 10px;">
                {% for query in search_keywords.tiktok_search_queries %}
                    <li style="background: #fff; padding: 8px; margin: 5px 0; border-radius: 3px;">
                        <a href="https://www.tiktok.com/search?q={{ query|urlencode }}" target="_blank" style="text-decoration: none; color: #000;">
                            🔗 {{ query }}
                        </a>
                    </li>
                {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            {% if search_keywords.instagram_search_queries %}
            <div class="metadata-item" style="margin-top: 15px;">
                <span class="metadata-label" style="color: #e4405f;">📸 Instagram Search Queries:</span>
                <ul style="margin-top: 10px;">
                {% for query in search_keywords.instagram_search_queries %}
                    <li style="background: #fff; padding: 8px; margin: 5px 0; border-radius: 3px;">
                        <a href="https://www.instagram.com/explore/tags/{{ query.replace('#', '')|urlencode }}" target="_blank" style="text-decoration: none; color: #e4405f;">
                            🔗 {{ query }}
                        </a>
                    </li>
                {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            <details style="margin-top: 20px;">
                <summary style="cursor: pointer; font-weight: bold; color: #1976d2;">📊 AI-Generated Keyword Categories</summary>
                <div style="margin-top: 10px;">
                    {% if search_keywords.video_specific_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🎯 Video-Specific Keywords:</span> {{ search_keywords.video_specific_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.content_type_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">📺 Content Type Keywords:</span> {{ search_keywords.content_type_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.audience_targeting_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">👥 Audience Targeting Keywords:</span> {{ search_keywords.audience_targeting_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.trending_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🔥 Trending Keywords:</span> {{ search_keywords.trending_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.long_tail_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🎯 Long-Tail Keywords:</span> {{ search_keywords.long_tail_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.branded_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🏢 Branded Keywords:</span> {{ search_keywords.branded_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.competitor_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🏆 Competitor Keywords:</span> {{ search_keywords.competitor_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    <!-- Legacy keyword categories (for fallback compatibility) -->
                    {% if search_keywords.brand_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🏢 Brand Keywords:</span> {{ search_keywords.brand_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.title_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">📌 Title Keywords:</span> {{ search_keywords.title_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.description_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">📝 Description Keywords:</span> {{ search_keywords.description_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.transcript_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🎤 Transcript Keywords:</span> {{ search_keywords.transcript_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.hashtags %}
                    <div class="metadata-item">
                        <span class="metadata-label">#️⃣ Hashtags:</span> 
                        {% for tag in search_keywords.hashtags %}
                            #{{ tag }}{% if not loop.last %}, {% endif %}
                        {% endfor %}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.category_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🏷️ Category Keywords:</span> {{ search_keywords.category_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.industry_keywords %}
                    <div class="metadata-item">
                        <span class="metadata-label">🏭 Industry Keywords:</span> {{ search_keywords.industry_keywords|join(', ') }}
                    </div>
                    {% endif %}
                    
                    {% if search_keywords.combined_phrases %}
                    <div class="metadata-item">
                        <span class="metadata-label">💬 Key Phrases:</span> {{ search_keywords.combined_phrases|join(', ') }}
                    </div>
                    {% endif %}
                </div>
            </details>
        </div>
        {% endif %}
        
        <div class="section">
            <h3>🎥 Technical Video Metadata</h3>
            <pre>{{ tech_metadata }}</pre>
        </div>

        <!-- ============================================ -->
        <!-- COMPREHENSIVE TRANSCRIPT ANALYSIS -->
        <!-- ============================================ -->
        {% if transcript_analysis and not transcript_analysis.get('error') %}
        <div class="section" style="background: #f8f9fa; border-left: 4px solid #6c757d;">
            <h3>📝 Advanced Transcript Analysis</h3>
            <p style="color: #666; margin-top: 10px;">
                Conversion-focused analysis with pattern recognition, emotional arc, and readability optimization
            </p>
            
            <!-- Overall Score -->
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">Overall Effectiveness Score</h4>
                <div style="display: flex; align-items: center; gap: 15px;">
                    <div style="font-size: 48px; font-weight: bold; color: {{ '#28a745' if transcript_analysis.score >= 80 else '#ffc107' if transcript_analysis.score >= 60 else '#dc3545' }}">
                        {{ transcript_analysis.score }}/100
                    </div>
                    <div>
                        <p style="margin: 0; font-size: 18px; font-weight: 500;">
                            {{ transcript_analysis.score }}% Effective
                        </p>
                        {% if transcript_analysis.score >= 80 %}
                        <p style="margin: 5px 0 0 0; color: #28a745;">Excellent conversion potential</p>
                        {% elif transcript_analysis.score >= 60 %}
                        <p style="margin: 5px 0 0 0; color: #ffc107;">Good conversion potential - minor improvements needed</p>
                        {% else %}
                        <p style="margin: 5px 0 0 0; color: #dc3545;">Needs significant improvement for conversions</p>
                        {% endif %}
                    </div>
                </div>
            </div>
            
            <!-- Conversion Killers -->
            {% if transcript_analysis.conversion_killers.detected_phrases %}
            <div style="background: #fff5f5; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #dc3545;">
                <h4 style="color: #dc3545; margin-top: 0;">⚠️ Conversion Killers Detected</h4>
                <p style="color: #666; margin: 10px 0;">
                    Found {{ transcript_analysis.conversion_killers.detected_phrases|length }} phrases that may hurt conversions
                </p>
                <div style="margin: 10px 0; padding: 15px; background: white; border-radius: 5px;">
                    <strong>Assessment:</strong> {{ transcript_analysis.conversion_killers.assessment }}<br>
                    <strong>Score:</strong> {{ transcript_analysis.conversion_killers.killer_score }}/100
                </div>
                {% if transcript_analysis.conversion_killers.detected_phrases %}
                <div style="margin: 10px 0; padding: 15px; background: #fff9f9; border-radius: 5px;">
                    <strong>Detected Issues:</strong><br>
                    <span style="color: #666;">{{ transcript_analysis.conversion_killers.detected_phrases|join(', ') }}</span>
                </div>
                {% endif %}
            </div>
            {% else %}
            <div style="background: #f0f8f0; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #28a745;">
                <p style="color: #155724; margin: 0;">✅ No conversion-killing phrases detected!</p>
            </div>
            {% endif %}
            
            <!-- Emotional Arc -->
            {% if transcript_analysis.emotional_arc %}
            <div style="background: #f0f8ff; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #007bff;">
                <h4 style="color: #007bff; margin-top: 0;">📈 Emotional Arc Analysis</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Arc Type:</strong><br>
                        <span style="font-size: 18px; font-weight: 500;">
                            {{ transcript_analysis.emotional_arc.get('arc_type', 'unknown').replace('_', ' ').title() }}
                        </span>
                    </div>
                    <div>
                        <strong>Sentiment Trend:</strong><br>
                        <span style="color: {{ '#28a745' if transcript_analysis.emotional_arc.get('sentiment_trend') == 'improving' else '#dc3545' }}">
                            {{ transcript_analysis.emotional_arc.get('sentiment_trend', 'stable').title() }}
                        </span>
                    </div>
                    <div>
                        <strong>Beginning Sentiment:</strong><br>
                        <span>{{ "%.1f"|format(transcript_analysis.emotional_arc.get('beginning_sentiment', 0.0)) }}</span>
                    </div>
                    <div>
                        <strong>Ending Sentiment:</strong><br>
                        <span>{{ "%.1f"|format(transcript_analysis.emotional_arc.get('ending_sentiment', 0.0)) }}</span>
                    </div>
                </div>
            </div>
            {% endif %}
            
            <!-- Readability -->
            {% if transcript_analysis.readability %}
            <div style="background: #fff8e7; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #ff9800;">
                <h4 style="color: #f57c00; margin-top: 0;">📖 Readability Analysis</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Reading Level:</strong><br>
                        <span style="font-size: 18px;">{{ transcript_analysis.readability.readability_level }}</span><br>
                        <small style="color: #666;">Overall Score: {{ transcript_analysis.score }}/100</small>
                    </div>
                    <div>
                        <strong>Grade Level:</strong><br>
                        <span>{{ transcript_analysis.readability.readability_level }} ({{ transcript_analysis.readability.complexity.title() }} complexity)</span><br>
                        <small style="color: {{ '#dc3545' if transcript_analysis.readability.complexity == 'high' else '#ffc107' if transcript_analysis.readability.complexity == 'medium' else '#28a745' }}">
                            {{ transcript_analysis.readability.complexity.title() }} Complexity
                        </small>
                    </div>
                    <div>
                        <strong>Avg Sentence Length:</strong><br>
                        <span>{{ "%.1f"|format(transcript_analysis.basic_stats.avg_words_per_sentence) }} words</span>
                    </div>
                    <div>
                        <strong>Sentence Variety:</strong><br>
                        <span style="color: {{ '#28a745' if transcript_analysis.readability.complexity == 'low' else '#ffc107' if transcript_analysis.readability.complexity == 'medium' else '#dc3545' }}">
                            {{ transcript_analysis.readability.readability_level }}
                        </span>
                    </div>
                </div>
            </div>
            {% endif %}
            
            <!-- Speech Pacing -->
            {% if transcript_analysis.speech_pacing %}
            <div style="background: #f3e5f5; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #9c27b0;">
                <h4 style="color: #9c27b0; margin-top: 0;">⚡ Speech Pacing & Rhythm</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Pacing Assessment:</strong><br>
                        <span style="color: {{ '#28a745' if 'Good pacing' in transcript_analysis.speech_pacing.get('rhythm_assessment', '') else '#dc3545' }}">
                            {{ transcript_analysis.speech_pacing.get('rhythm_assessment', 'Unable to assess') }}
                        </span>
                    </div>
                    <div>
                        <strong>Rhythm Score:</strong><br>
                        <span>{{ transcript_analysis.speech_pacing.get('pacing_score', 'N/A') }}/100</span>
                    </div>
                    <div>
                        <strong>Avg Words/Sentence:</strong><br>
                        <span>{{ "%.1f"|format(transcript_analysis.speech_pacing.avg_words_per_sentence) }}</span>
                    </div>
                    <div>
                        <strong>Length Variety:</strong><br>
                        <span>{{ transcript_analysis.speech_pacing.get('rhythm_assessment', 'Unable to assess') }}</span>
                    </div>
                </div>
            </div>
            {% endif %}
            
            <!-- Persuasion Patterns -->
            {% if transcript_analysis.persuasion_patterns %}
            <div style="background: #e8f5e9; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #4caf50;">
                <h4 style="color: #2e7d32; margin-top: 0;">🎪 Persuasion Techniques Detected</h4>
                <div style="margin: 10px 0;">
                    <span style="font-size: 18px; font-weight: 500;">Strength: </span>
                    <span style="color: {{ '#28a745' if 'Strong' in transcript_analysis.persuasion_patterns.persuasion_strength else '#ffc107' if 'Moderate' in transcript_analysis.persuasion_patterns.persuasion_strength else '#dc3545' }}">
                        {{ transcript_analysis.persuasion_patterns.persuasion_strength }}
                    </span>
                </div>
                
                {% if false %}
                <!-- Techniques Used section disabled - not provided by analyzer -->
                {% endif %}
                
                <h5>Detected Techniques:</h5>
                <div style="margin: 10px 0;">
                    {% if transcript_analysis.persuasion_patterns.techniques_detected %}
                        {% for technique in transcript_analysis.persuasion_patterns.techniques_detected %}
                        <div style="display: inline-block; margin: 5px; padding: 8px 15px; background: white; border-radius: 20px; border: 1px solid #ddd;">
                            <strong>{{ technique.replace('_', ' ').title() }}</strong>
                        </div>
                        {% endfor %}
                    {% else %}
                        <div style="padding: 10px; color: #666;">No specific persuasion techniques detected</div>
                    {% endif %}
                </div>
                
                <h5>CTA Effectiveness:</h5>
                <div style="margin: 10px 0; padding: 10px; background: white; border-radius: 5px;">
                    <strong>Score:</strong> {{ transcript_analysis.persuasion_patterns.get('cta_effectiveness', 'N/A') }}/100
                    <br><small style="color: #666;">Call-to-action effectiveness</small>
                </div>
            </div>
            {% endif %}
            
            <!-- Advanced Timing Structure Analysis -->
            {% if False %}
            <div style="background: #fff0f7; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #e91e63;">
                <h4 style="color: #c2185b; margin-top: 0;">⏰ Conversion Timing Structure</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Timing Framework Score:</strong><br>
                        <span>{{ transcript_analysis.timing_structure.psychological_hook_score.score_out_of_100 + transcript_analysis.timing_structure.call_to_action_score.cta_strength_score / 2 }}/100</span>
                    </div>
                    <div>
                        <strong>Hook (0-3s):</strong><br>
                        <span style="color: {{ '#28a745' if transcript_analysis.timing_structure.psychological_hook_score.strength_assessment == 'Excellent' else '#ffc107' if transcript_analysis.timing_structure.psychological_hook_score.strength_assessment == 'Good' else '#dc3545' }}">
                            {{ transcript_analysis.timing_structure.psychological_hook_score.strength_assessment }}
                        </span>
                    </div>
                    <div>
                        <strong>Problem (3-8s):</strong><br>
                        <span style="color: {{ '#28a745' if 'Strong' in transcript_analysis.timing_structure.problem_amplification_score.status else '#dc3545' }}">
                            {{ transcript_analysis.timing_structure.problem_amplification_score.status }}
                        </span>
                    </div>
                    <div>
                        <strong>Authority (8-15s):</strong><br>
                        <span style="color: {{ '#28a745' if 'Strong' in transcript_analysis.timing_structure.authority_injection_score.status else '#dc3545' }}">
                            {{ transcript_analysis.timing_structure.authority_injection_score.status }}
                        </span>
                    </div>
                    <div>
                        <strong>CTA (25-30s):</strong><br>
                        <span style="color: {{ '#28a745' if 'Strong' in transcript_analysis.timing_structure.call_to_action_score.status else '#dc3545' }}">
                            {{ transcript_analysis.timing_structure.call_to_action_score.status }}
                        </span>
                    </div>
                </div>
                {% if transcript_analysis.timing_structure.timing_issues %}
                <div style="margin-top: 15px; padding: 10px; background: #fff5f5; border-radius: 5px;">
                    <strong>Timing Issues:</strong>
                    <ul style="margin: 5px 0;">
                        {% for issue in transcript_analysis.timing_structure.timing_issues %}
                        <li style="color: #dc3545;">{{ issue }}</li>
                        {% endfor %}
                    </ul>
                </div>
                {% endif %}
            </div>
            {% endif %}
            
            <!-- Demographic Fit Analysis -->
            {% if transcript_analysis.demographic_fit %}
            <div style="background: #e8f5e8; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #4caf50;">
                <h4 style="color: #2e7d32; margin-top: 0;">👥 Audience Demographics</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Target Demographic:</strong><br>
                        <span>{{ transcript_analysis.demographic_fit.target_demographic.replace('_', ' ').title() }}</span>
                    </div>
                    <div>
                        <strong>Language Fit Score:</strong><br>
                        <span>{{ transcript_analysis.demographic_fit.get('language_fit', 'N/A') }}/100</span>
                    </div>
                    <div>
                        <strong>Cultural Relevance:</strong><br>
                        <span style="text-transform: capitalize;">{{ transcript_analysis.demographic_fit.get('cultural_relevance', 'Unknown') }}</span>
                    </div>
                    <div>
                        <strong>Analysis Language:</strong><br>
                        <span style="color: #007bff;">
                            {{ transcript_analysis.get('language_name', 'Unknown').title() }}
                        </span>
                    </div>
                </div>
                <div style="margin-top: 15px; padding: 15px; background: white; border-radius: 5px;">
                    <strong>Demographic Summary:</strong><br>
                    <div style="margin-top: 10px;">
                        <div style="margin: 5px 0;"><strong>Target:</strong> {{ transcript_analysis.demographic_fit.get('target_demographic', 'Unknown').replace('_', ' ').title() }}</div>
                        <div style="margin: 5px 0;"><strong>Language Fit:</strong> {{ transcript_analysis.demographic_fit.get('language_fit', 'N/A') }}/100</div>
                        <div style="margin: 5px 0;"><strong>Cultures:</strong> {{ transcript_analysis.demographic_fit.get('cultural_relevance', 'Unknown') }}</div>
                        <div style="margin: 5px 0;"><strong>Language:</strong> {{ transcript_analysis.get('language_name', 'Unknown').title() }}</div>
                    </div>
                </div>
            </div>
            {% endif %}
            
            <!-- Psychological Triggers Analysis -->
            {% if transcript_analysis.psychological_triggers %}
            <div style="background: #f3e5f5; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #9c27b0;">
                <h4 style="color: #7b1fa2; margin-top: 0;">🧠 Psychological Impact</h4>
                <div style="margin: 10px 0;">
                    <span style="font-size: 18px; font-weight: 500;">Impact Level: </span>
                    <span style="color: {{ '#28a745' if 'High' in transcript_analysis.psychological_triggers.get('overall_psychological_impact', '') else '#ffc107' if 'Moderate' in transcript_analysis.psychological_triggers.get('overall_psychological_impact', '') else '#dc3545' }}">
                        {{ transcript_analysis.psychological_triggers.get('overall_psychological_impact', 'Unknown') }}
                    </span>
                    <span style="margin-left: 20px;">
                        <strong>Psychological Impact:</strong> {{ transcript_analysis.psychological_triggers.get('overall_psychological_impact', 'Unknown') }}
                    </span>
                </div>
                
                <div style="margin: 15px 0;">
                    <strong>Psychological Trigger Activation:</strong>
                    <div style="margin-top: 10px;">
                        {% set triggers = [
                            ('loss_aversion', transcript_analysis.psychological_triggers.get('loss_aversion', 0)),
                            ('social_proof', transcript_analysis.psychological_triggers.get('social_proof', 0)),
                            ('scarcity', transcript_analysis.psychological_triggers.get('scarcity', 0)),
                            ('authority', transcript_analysis.psychological_triggers.get('authority', 0)),
                            ('reciprocity', transcript_analysis.psychological_triggers.get('reciprocity', 0)),
                            ('commitment', transcript_analysis.psychological_triggers.get('commitment', 0))
                        ] %}
                        {% for trigger_name, score in triggers %}
                        {% if score > 0 %}
                        <div style="display: inline-block; margin: 5px; padding: 8px 15px; background: white; border-radius: 20px; border: 1px solid #ddd;">
                            <strong>{{ trigger_name.replace('_', ' ').title() }}</strong>: {{ score }}/100
                            <span style="color: {{ '#28a745' if score > 70 else '#ffc107' if score > 40 else '#dc3545' }};">
                                ({{ 'Strong' if score > 70 else 'Medium' if score > 40 else 'Weak' }})
                            </span>
                        </div>
                        {% endif %}
                        {% endfor %}
                    </div>
                </div>
                
                {% if false %}
                <!-- Missing triggers section disabled - not provided by analyzer -->
                {% endif %}
            </div>
            {% endif %}
            
            <!-- Competitive Pattern Analysis -->
            {% if transcript_analysis.competitive_patterns %}
            <div style="background: #e3f2fd; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #2196f3;">
                <h4 style="color: #1565c0; margin-top: 0;">🏆 Competitive Intelligence</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
                    <div>
                        <strong>Pattern Alignment:</strong><br>
                        <span style="font-size: 24px; color: {{ '#28a745' if transcript_analysis.competitive_patterns.get('industry_alignment', 0) > 70 else '#ffc107' if transcript_analysis.competitive_patterns.get('industry_alignment', 0) > 40 else '#dc3545' }}">
                            {{ transcript_analysis.competitive_patterns.get('industry_alignment', 'N/A') }}/100
                        </span>
                    </div>
                    <div>
                        <strong>Competitive Advantage:</strong><br>
                        <span style="color: {{ '#28a745' if 'High' in transcript_analysis.competitive_patterns.competitive_advantage else '#ffc107' if 'Moderate' in transcript_analysis.competitive_patterns.competitive_advantage else '#dc3545' }}">
                            {{ transcript_analysis.competitive_patterns.competitive_advantage }}
                        </span>
                    </div>
                    <div>
                        <strong>Detected Patterns:</strong><br>
                        <span>{{ transcript_analysis.competitive_patterns.detected_patterns|length }} winning patterns</span>
                    </div>
                    <div>
                        <strong>Unique Angles:</strong><br>
                        <span>{{ transcript_analysis.competitive_patterns.unique_angles|length }} competitive differentiators</span>
                    </div>
                </div>
                
                {% if transcript_analysis.competitive_patterns.detected_patterns %}
                <div style="margin-top: 15px;">
                    <strong>Top Detected Patterns:</strong>
                    {% for pattern in transcript_analysis.competitive_patterns.detected_patterns[:3] %}
                    <div style="display: inline-block; margin: 5px; padding: 8px 15px; background: white; border-radius: 20px; border: 1px solid #ddd;">
                        <strong>{{ pattern.pattern.replace('_', ' ').title() }}</strong>: {{ pattern.score }} pts
                        <span style="color: {{ '#28a745' if pattern.effectiveness == 'high' else '#ffc107' }};">
                            ({{ pattern.effectiveness }})
                        </span>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
                
                {% if transcript_analysis.competitive_patterns.competitive_gaps %}
                <div style="margin-top: 15px; padding: 10px; background: #fff5f5; border-radius: 5px;">
                    <strong>Competitive Gaps ({{ transcript_analysis.competitive_patterns.competitive_gaps|length }} opportunities):</strong>
                    {% for gap in transcript_analysis.competitive_patterns.competitive_gaps[:3] %}
                    <div style="margin: 5px 0; color: #cd3545;">{{ gap.recommendation }}</div>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
            {% endif %}
            
        </div>
        {% endif %}
        
        <!-- ============================================ -->
        <!-- TRANSCRIPT REWRITING & OPTIMIZATION -->
        <!-- ============================================ -->
        {% if transcript_rewrite and not transcript_rewrite.get('error') %}
        <div class="section" style="background: #f0f8ff; border-left: 4px solid #007bff;">
            <h3>🔄 Transcript Rewriting & Optimization</h3>
            <p style="color: #666; margin-top: 10px;">
                AI-powered transcript optimization with deterministic scoring and GPT rewriting
            </p>
            
            <!-- Score Comparison -->
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">📊 Score Improvement</h4>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div style="text-align: center;">
                        <div style="font-size: 48px; font-weight: bold; color: #dc3545;">
                            {{ transcript_rewrite.final_score_before }}/100
                        </div>
                        <p style="margin: 5px 0; color: #666;">Original Score</p>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 48px; font-weight: bold; color: #28a745;">
                            {{ transcript_rewrite.final_score_after }}/100
                        </div>
                        <p style="margin: 5px 0; color: #666;">Optimized Score</p>
                    </div>
                </div>
                <div style="text-align: center; margin-top: 15px;">
                    <span style="background: #28a745; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold;">
                        +{{ transcript_rewrite.final_score_after - transcript_rewrite.final_score_before }} Point Improvement
                    </span>
                </div>
            </div>
            
            <!-- Layer-by-Layer Scores -->
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">🎯 Layer-by-Layer Analysis</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    {% for layer in ['hook', 'problem', 'authority', 'solution', 'objection', 'cta', 'post_cta'] %}
                    {% if transcript_rewrite.scores_before.get(layer) is defined %}
                    <div style="padding: 10px; border: 1px solid #ddd; border-radius: 5px;">
                        <div style="font-weight: bold; text-transform: capitalize;">{{ layer.replace('_', ' ') }}</div>
                        <div style="margin: 5px 0;">
                            <span style="color: #dc3545;">{{ transcript_rewrite.scores_before[layer] }}/100</span>
                            <span style="color: #666;">→</span>
                            <span style="color: #28a745;">{{ transcript_rewrite.scores_after[layer] }}/100</span>
                        </div>
                        {% if transcript_rewrite.scores_after[layer] > transcript_rewrite.scores_before[layer] %}
                        <div style="color: #28a745; font-size: 12px;">✓ Improved</div>
                        {% elif transcript_rewrite.scores_after[layer] < transcript_rewrite.scores_before[layer] %}
                        <div style="color: #ffc107; font-size: 12px;">⚠ Changed</div>
                        {% else %}
                        <div style="color: #666; font-size: 12px;">- Unchanged</div>
                        {% endif %}
                    </div>
                    {% endif %}
                    {% endfor %}
                </div>
            </div>
            
            <!-- Optimized Transcript -->
            {% if transcript_rewrite.optimized_transcript %}
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">✨ Optimized Transcript</h4>
                <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; border-left: 4px solid #28a745;">
                    <p style="margin: 0; line-height: 1.6;">{{ transcript_rewrite.optimized_transcript }}</p>
                </div>
            </div>
            {% endif %}
            
            <!-- Improvements Made -->
            {% if transcript_rewrite.improvements %}
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">🔧 Specific Improvements Made</h4>
                {% for improvement in transcript_rewrite.improvements %}
                <div style="margin: 15px 0; padding: 15px; background: #f8f9fa; border-radius: 5px; border-left: 4px solid #007bff;">
                    <div style="font-weight: bold; text-transform: capitalize; color: #007bff; margin-bottom: 10px;">
                        {{ improvement.layer.replace('_', ' ') }} Section
                    </div>
                    <div style="margin: 8px 0;">
                        <strong>Before:</strong> <span style="color: #dc3545;">{{ improvement.old }}</span>
                    </div>
                    <div style="margin: 8px 0;">
                        <strong>After:</strong> <span style="color: #28a745;">{{ improvement.new }}</span>
                    </div>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            <!-- Variants Generated -->
            {% if transcript_rewrite.variants %}
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">🎯 Creative Variants Generated</h4>
                <p style="color: #666; margin-bottom: 15px;">Alternative versions for A/B testing</p>
                {% for variant in transcript_rewrite.variants %}
                <div style="margin: 15px 0; padding: 15px; background: #fff3cd; border-radius: 5px; border-left: 4px solid #ffc107;">
                    <div style="font-weight: bold; color: #856404; margin-bottom: 8px;">
                        Variant {{ variant.id.upper() }}
                    </div>
                    <div style="color: #856404; line-height: 1.6;">{{ variant.script }}</div>
                </div>
                {% endfor %}
            </div>
            {% endif %}
        </div>
        {% endif %}
        
        <!-- ============================================ -->
        <!-- TOKEN USAGE TRACKING -->
        <!-- ============================================ -->
        {% if token_usage and token_usage.get('total_tokens', 0) > 0 %}
        <div class="section" style="background: #f8f9fa; border-left: 4px solid #6c757d;">
            <h3>🔢 OpenAI Token Usage</h3>
            <p style="color: #666; margin-top: 10px;">
                Token consumption tracking for this analysis session
            </p>
            
            <!-- Summary Stats -->
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 20px; text-align: center;">
                    <div>
                        <div style="font-size: 32px; font-weight: bold; color: #007bff;">
                            {{ token_usage.total_tokens | format_number }}
                        </div>
                        <p style="margin: 5px 0; color: #666;">Total Tokens</p>
                    </div>
                    <div>
                        <div style="font-size: 32px; font-weight: bold; color: #28a745;">
                            ${{ "%.4f"|format(token_usage.total_cost) }}
                        </div>
                        <p style="margin: 5px 0; color: #666;">Total Cost</p>
                    </div>
                    <div>
                        <div style="font-size: 32px; font-weight: bold; color: #ffc107;">
                            {{ token_usage.operations }}
                        </div>
                        <p style="margin: 5px 0; color: #666;">API Calls</p>
                    </div>
                </div>
            </div>
            
            <!-- Model Breakdown -->
            {% if token_usage.model_breakdown %}
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">📈 Model Breakdown</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    {% for model, data in token_usage.model_breakdown.items() %}
                    <div style="padding: 15px; border: 1px solid #ddd; border-radius: 5px;">
                        <div style="font-weight: bold; color: #007bff;">{{ model }}</div>
                        <div style="margin: 8px 0;">
                            <span style="color: #666;">Tokens:</span> {{ data.tokens | format_number }}
                        </div>
                        <div style="margin: 8px 0;">
                            <span style="color: #666;">Cost:</span> ${{ "%.4f"|format(data.cost) }}
                        </div>
                        <div style="margin: 8px 0;">
                            <span style="color: #666;">Calls:</span> {{ data.calls }}
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}
            
            <!-- Operation Breakdown -->
            {% if token_usage.operation_breakdown %}
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 15px 0;">
                <h4 style="margin-top: 0; color: #333;">🎯 Operation Breakdown</h4>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;">
                    {% for operation, data in token_usage.operation_breakdown.items() %}
                    <div style="padding: 15px; border: 1px solid #ddd; border-radius: 5px;">
                        <div style="font-weight: bold; color: #28a745;">{{ operation.replace('_', ' ').title() }}</div>
                        <div style="margin: 8px 0;">
                            <span style="color: #666;">Tokens:</span> {{ data.tokens | format_number }}
                        </div>
                        <div style="margin: 8px 0;">
                            <span style="color: #666;">Cost:</span> ${{ "%.4f"|format(data.cost) }}
                        </div>
                        <div style="margin: 8px 0;">
                            <span style="color: #666;">Calls:</span> {{ data.calls }}
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}
        </div>
        {% endif %}
        
        <div class="section">
            <h3>📝 Original Transcript</h3>
            {% if music_analysis %}
                <div style="background: #fff3e0; padding: 20px; border-radius: 8px; margin: 10px 0; border-left: 4px solid #f57c00;">
                    <h4 style="color: #f57c00; margin-top: 0;">🎵 Advanced Music Analysis (Librosa)</h4>
                    <p style="color: #555; font-style: italic;">{{ music_analysis.description }}</p>
                    
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 15px;">
                        <!-- Left Column -->
                        <div>
                            {% if music_analysis.tempo_bpm %}
                            <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                                <strong>⏱️ Tempo (BPM):</strong><br>
                                <span style="color: #f57c00; font-size: 24px; font-weight: bold;">{{ "%.0f"|format(music_analysis.tempo_bpm) }}</span>
                                <span style="color: #666;"> BPM</span><br>
                                <small style="color: #888;">{{ music_analysis.tempo_classification }}</small>
                            </div>
                            {% endif %}
                            
                            {% if music_analysis.key %}
                            <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                                <strong>🎹 Musical Key:</strong><br>
                                <span style="color: #666; font-size: 18px;">{{ music_analysis.key }}</span>
                            </div>
                            {% endif %}
                            
                            {% if music_analysis.energy_level %}
                            <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                                <strong>⚡ Energy Level:</strong><br>
                                <span style="color: #666;">{{ music_analysis.energy_level }}</span>
                            </div>
                            {% endif %}
                            
                            {% if music_analysis.brightness %}
                            <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                                <strong>💡 Brightness:</strong><br>
                                <span style="color: #666;">{{ music_analysis.brightness }}</span>
                            </div>
                            {% endif %}
                        </div>
                        
                        <!-- Right Column -->
                        <div>
                            {% if music_analysis.texture %}
                            <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                                <strong>🎨 Texture:</strong><br>
                                <span style="color: #666;">{{ music_analysis.texture }}</span>
                            </div>
                            {% endif %}
                            
                            {% if music_analysis.composition %}
                            <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                                <strong>🎼 Composition:</strong><br>
                                <span style="color: #666;">{{ music_analysis.composition }}</span>
                            </div>
                            {% endif %}
                        </div>
                    </div>
                    
                    <!-- Full Width Sections -->
                    <div style="margin-top: 15px;">
                        <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                            <strong>🎸 Likely Genres:</strong><br>
                            <span style="color: #666;">{{ music_analysis.suggested_genres|join(', ') }}</span>
                        </div>
                        
                        <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                            <strong>🎻 Detected Instruments:</strong><br>
                            <span style="color: #666;">{{ music_analysis.suggested_instruments|join(', ') }}</span>
                        </div>
                        
                        <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                            <strong>😊 Mood/Style Tags:</strong><br>
                            <span style="color: #666;">{{ music_analysis.mood_tags|join(', ') }}</span>
                        </div>
                        
                        <div style="margin: 10px 0; background: white; padding: 10px; border-radius: 5px;">
                            <strong>🔍 Music Search Keywords:</strong><br>
                            <span style="color: #666;">{{ music_analysis.music_keywords|join(', ') }}</span>
                        </div>
                    </div>
                </div>
            {% else %}
                <p>{{ transcript }}</p>
            {% endif %}
        </div>

        <!-- ============================================ -->
        <!-- COMPREHENSIVE VIDEO QUALITY ANALYSIS -->
        <!-- ============================================ -->
        {% if quality_analysis or audio_quality %}
        <div class="section" style="border-left: 5px solid #e53935;">
            <h3>🔍 Comprehensive Quality Analysis</h3>
            <p style="color: #666; font-style: italic;">Automated flaw detection and improvement suggestions</p>
            
            <!-- FLAWS DETECTED -->
            {% if all_flaws %}
            <div style="background: #ffebee; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #e53935;">
                <h4 style="color: #c62828; margin-top: 0;">⚠️ Detected Flaws - {{ all_flaws|length }} Issues Found</h4>
                <ul style="margin: 10px 0; padding-left: 20px;">
                    {% for flaw in all_flaws %}
                    <li style="margin: 8px 0; color: #d32f2f; font-weight: 500;">{{ flaw }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% else %}
            <div style="background: #e8f5e9; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #4caf50;">
                <p style="color: #2e7d32; margin: 0;">✅ <strong>No major flaws detected!</strong> Video meets quality standards.</p>
            </div>
            {% endif %}
            
            <!-- IMPROVEMENT SUGGESTIONS -->
            {% if all_suggestions %}
            <div style="background: #e3f2fd; padding: 20px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #1976d2;">
                <h4 style="color: #0d47a1; margin-top: 0;">💡 Improvement Suggestions - {{ all_suggestions|length }} Recommendations</h4>
                <ul style="margin: 10px 0; padding-left: 20px;">
                    {% for suggestion in all_suggestions %}
                    <li style="margin: 8px 0; color: #1565c0;">{{ suggestion }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endif %}
            
            <!-- DETAILED QUALITY METRICS -->
            {% if quality_analysis %}
            <div style="margin-top: 20px;">
                <h4 style="color: #333; border-bottom: 2px solid #ddd; padding-bottom: 10px;">📊 Detailed Quality Metrics</h4>
                
                <!-- Visual Quality -->
                {% if quality_analysis.visual_quality %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #1976d2; margin-top: 0;">🎥 Visual Quality</h5>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;">
                        <div><strong>Resolution:</strong> {{ quality_analysis.visual_quality.resolution_quality }}</div>
                        <div><strong>Brightness:</strong> {{ quality_analysis.visual_quality.brightness_assessment }}</div>
                        <div><strong>Contrast:</strong> {{ quality_analysis.visual_quality.contrast_assessment }}</div>
                        <div><strong>Sharpness:</strong> {{ quality_analysis.visual_quality.sharpness_assessment }}</div>
                        <div><strong>Frame Rate:</strong> {{ quality_analysis.visual_quality.fps_assessment }}</div>
                        <div><strong>Duration:</strong> {{ "%.1f"|format(quality_analysis.visual_quality.duration_seconds) }}s</div>
                    </div>
                </div>
                {% endif %}
                
                <!-- Visual Consistency -->
                {% if quality_analysis.visual_consistency %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #1976d2; margin-top: 0;">🎨 Visual Consistency</h5>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;">
                        <div><strong>Scene Changes:</strong> {{ quality_analysis.visual_consistency.scene_changes }} cuts</div>
                        <div><strong>Transitions:</strong> {{ quality_analysis.visual_consistency.scene_assessment }}</div>
                        <div><strong>Color Grading:</strong> {{ quality_analysis.visual_consistency.color_consistency }}</div>
                    </div>
                </div>
                {% endif %}
                
                <!-- Technical Quality -->
                {% if quality_analysis.technical_quality %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #1976d2; margin-top: 0;">🛠️ Technical Quality</h5>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;">
                        <div><strong>File Size:</strong> {{ "%.1f"|format(quality_analysis.technical_quality.file_size_mb) }} MB</div>
                        <div><strong>Bitrate:</strong> {{ "%.1f"|format(quality_analysis.technical_quality.bitrate_mbps) }} Mbps</div>
                        <div><strong>Compression:</strong> {{ quality_analysis.technical_quality.compression_quality }}</div>
                        <div><strong>Size Assessment:</strong> {{ quality_analysis.technical_quality.file_size_assessment }}</div>
                    </div>
                </div>
                {% endif %}
                
                <!-- Platform Fit -->
                {% if quality_analysis.platform_fit %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #1976d2; margin-top: 0;">🌍 Platform Fit Analysis</h5>
                    <div style="margin: 10px 0;">
                        <strong>Aspect Ratio:</strong> {{ quality_analysis.platform_fit.aspect_ratio_name }}
                    </div>
                    <div style="margin: 10px 0;">
                        <strong>Best Platforms:</strong><br>
                        <span style="color: #4caf50; font-weight: 500;">{{ quality_analysis.platform_fit.recommended_platforms|join(', ') }}</span>
                    </div>
                    {% if quality_analysis.platform_fit.duration_fit_per_platform %}
                    <div style="margin: 10px 0;">
                        <strong>Duration Fit:</strong><br>
                        {% for platform, fit in quality_analysis.platform_fit.duration_fit_per_platform.items() %}
                        <div style="margin: 5px 0; padding-left: 15px;">• <strong>{{ platform }}:</strong> {{ fit }}</div>
                        {% endfor %}
                    </div>
                    {% endif %}
                </div>
                {% endif %}
            </div>
            {% endif %}
            
            <!-- AUDIO QUALITY METRICS -->
            {% if audio_quality and not audio_quality.get('error') %}
            <div style="margin-top: 20px;">
                <h4 style="color: #333; border-bottom: 2px solid #ddd; padding-bottom: 10px;">🔊 Audio Quality Analysis</h4>
                
                <!-- Speech Clarity -->
                {% if audio_quality.speech_clarity %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #f57c00; margin-top: 0;">🎤 Speech Clarity</h5>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;">
                        <div><strong>Speech Detected:</strong> {% if audio_quality.speech_clarity.has_speech %}Yes{% else %}No{% endif %}</div>
                        {% if audio_quality.speech_clarity.has_speech %}
                        <div><strong>Volume Level:</strong> {{ audio_quality.speech_clarity.clarity_assessment }}</div>
                        <div><strong>Voice Quality:</strong> {{ audio_quality.speech_clarity.voice_clarity }}</div>
                        {% endif %}
                    </div>
                </div>
                {% endif %}
                
                <!-- Volume Analysis -->
                {% if audio_quality.volume_analysis %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #f57c00; margin-top: 0;">📊 Volume Consistency</h5>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;">
                        <div><strong>Consistency:</strong> {{ audio_quality.volume_analysis.volume_consistency }}</div>
                        <div><strong>Clipping:</strong> {{ audio_quality.volume_analysis.clipping_assessment }}</div>
                    </div>
                </div>
                {% endif %}
                
                <!-- Noise Analysis -->
                {% if audio_quality.noise_analysis %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #f57c00; margin-top: 0;">🎚️ Background Noise & Signal Quality</h5>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;">
                        <div><strong>Noise Level:</strong> {{ audio_quality.noise_analysis.noise_level }}</div>
                        <div><strong>Signal Quality:</strong> {{ audio_quality.noise_analysis.signal_quality }}</div>
                    </div>
                </div>
                {% endif %}
                
                <!-- Music Fit -->
                {% if audio_quality.music_audio_fit %}
                <div style="background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border: 1px solid #e0e0e0;">
                    <h5 style="color: #f57c00; margin-top: 0;">🎶 Music & Audio Balance</h5>
                    {% if audio_quality.music_audio_fit.music_only %}
                        <div style="margin: 5px 0;"><strong>Type:</strong> Music-Only Video</div>
                        <div style="margin: 5px 0;"><strong>Tempo Fit:</strong> {{ audio_quality.music_audio_fit.tempo_fit }}</div>
                    {% else %}
                        <div style="margin: 5px 0;"><strong>Balance:</strong> {{ audio_quality.music_audio_fit.music_fit_assessment }}</div>
                    {% endif %}
                    <div style="margin: 10px 0; padding: 10px; background: #f5f5f5; border-radius: 5px;">
                        <em>{{ audio_quality.music_audio_fit.recommendation }}</em>
                    </div>
                </div>
                {% endif %}
            </div>
            {% endif %}
        </div>
        {% endif %}
        
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_FORM)

@app.route("/get_video", methods=["POST"])
def get_video():
    url = request.form["url"]
    fast_mode = request.form.get("fast_mode") == "on"  # Checkbox value
    print(f"Processing URL: {url}")
    print(f"⚡ Fast Mode: {'Enabled' if fast_mode else 'Disabled'}")
    scrape_result = asyncio.run(scrape_fb_ad_video(url))
    
    # Handle old string format or new dict format
    if isinstance(scrape_result, dict):
        video_url = scrape_result.get("video_url")
        fb_metadata = scrape_result.get("metadata", {})
    else:
        video_url = scrape_result
        fb_metadata = {}
    
    print(f"Scraped video URL: {video_url}")
    print(f"Facebook ad metadata: {fb_metadata}")
    
    if video_url and not (isinstance(video_url, str) and video_url.startswith("Error:")):
               try:
                   # Pass Facebook metadata to analyzer for keyword generation
                   analysis = analyze_video(video_url, fb_metadata=fb_metadata, fast_mode=fast_mode)
                   return render_template_string(
                       HTML_FORM,
                       video_url=video_url,
                       fb_metadata=fb_metadata,
                       tech_metadata=analysis["metadata"],
                       transcript=analysis["transcript"],
                       keywords=analysis["keywords"],
                       search_keywords=analysis.get("search_keywords"),
                       music_analysis=analysis.get("music_analysis"),
                       quality_analysis=analysis.get("quality_analysis"),
                       audio_quality=analysis.get("audio_quality"),
                       transcript_analysis=analysis.get("transcript_analysis"),
                       transcript_rewrite=analysis.get("transcript_rewrite"),
                       ai_category_prediction=analysis.get("ai_category_prediction"),
                       all_flaws=analysis.get("all_flaws", []),
                       all_suggestions=analysis.get("all_suggestions", []),
                       token_usage=analysis.get("token_usage")
                   )
               except Exception as e:
                    return f"Error analyzing video: {str(e)}"
    else:
        error_msg = video_url if video_url and isinstance(video_url, str) and video_url.startswith("Error:") else "No video found on the page"
        return f"Failed to extract video. {error_msg}"

if __name__ == "__main__":
    app.run(debug=True)
