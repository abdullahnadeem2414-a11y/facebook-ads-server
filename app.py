from flask import Flask, render_template_string, request
import asyncio
from scraper import scrape_fb_ad_video
from analyzer import analyze_video

app = Flask(__name__)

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
        
        <!-- CATEGORIES & CLASSIFICATION -->
        {% if fb_metadata.ad_category or fb_metadata.page_category or fb_metadata.business_type or fb_metadata.industry or fb_metadata.special_ad_category %}
        <div class="section" style="background: #f3e5f5; border-left: 4px solid #9c27b0;">
            <h3>🏷️ Categories & Classification</h3>
            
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
        
        <!-- CROSS-PLATFORM SEARCH KEYWORDS -->
        {% if search_keywords %}
        <div class="section" style="background: #e3f2fd; border: 2px solid #1976d2;">
            <h3>🔍 Cross-Platform Search Keywords</h3>
            <p style="color: #555; font-style: italic;">Use these keywords to find similar videos on YouTube and TikTok</p>
            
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
            
            <details style="margin-top: 20px;">
                <summary style="cursor: pointer; font-weight: bold; color: #1976d2;">📊 Detailed Keyword Breakdown</summary>
                <div style="margin-top: 10px;">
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

        <div class="section">
            <h3>📝 Transcript</h3>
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
                <h4 style="color: #c62828; margin-top: 0;">⚠️ Detected Flaws (کمیاں) - {{ all_flaws|length }} Issues Found</h4>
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
    print(f"Processing URL: {url}")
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
                   analysis = analyze_video(video_url, fb_metadata=fb_metadata)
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
                       all_flaws=analysis.get("all_flaws", []),
                       all_suggestions=analysis.get("all_suggestions", [])
                   )
               except Exception as e:
                    return f"Error analyzing video: {str(e)}"
    else:
        error_msg = video_url if video_url and isinstance(video_url, str) and video_url.startswith("Error:") else "No video found on the page"
        return f"Failed to extract video. {error_msg}"

if __name__ == "__main__":
    app.run(debug=True)
