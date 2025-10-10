import os
import tempfile
import requests
import json
import subprocess
import openai
from collections import Counter
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
from dotenv import load_dotenv
from token_tracker import track_openai_call

# Load environment variables
load_dotenv()

from ffmpeg_utils import get_ffmpeg_paths

# Get FFmpeg paths
FFMPEG_PATH, FFPROBE_PATH = get_ffmpeg_paths()

def download_video(url: str) -> str:
    """Download video to a temp file and return file path."""
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    
    try:
        # Add headers to mimic a browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'video/mp4,video/*,*/*;q=0.9',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        r = requests.get(url, stream=True, headers=headers, timeout=30)
        r.raise_for_status()
        
        total_size = 0
        with open(temp_file.name, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    total_size += len(chunk)
        
        print(f"Downloaded {total_size} bytes to {temp_file.name}")
        
        # Check if file is not empty
        if total_size == 0:
            raise Exception("Downloaded file is empty")
            
        return temp_file.name
        
    except Exception as e:
        print(f"Error downloading video: {e}")
        # Clean up the temp file if download failed
        try:
            os.remove(temp_file.name)
        except:
            pass
        raise e

def extract_metadata(video_path: str, video_url: str = None) -> dict:
    """Extract metadata using ffmpeg-python with fallback to URL parsing."""
    try:
        # Use subprocess to call ffprobe directly
        _, ffprobe_path = get_ffmpeg_paths()
        
        cmd = [
            ffprobe_path,
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]
        
        # Ensure PATH is available for subprocess
        env = os.environ.copy()
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
        
        if result.returncode != 0:
            raise Exception(f"FFprobe failed: {result.stderr}")
        
        probe = json.loads(result.stdout)
        
        # Extract video stream info
        video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
        audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
        
        metadata = {
            "duration_sec": float(probe['format']['duration']) if 'duration' in probe['format'] else "Unknown",
            "file_size": int(probe['format']['size']) if 'size' in probe['format'] else "Unknown",
            "bitrate": int(probe['format']['bit_rate']) if 'bit_rate' in probe['format'] else "Unknown",
            "format_name": probe['format']['format_name'] if 'format_name' in probe['format'] else "Unknown",
        }
        
        if video_stream:
            metadata.update({
                "width": int(video_stream['width']) if 'width' in video_stream else "Unknown",
                "height": int(video_stream['height']) if 'height' in video_stream else "Unknown",
                "fps": eval(video_stream['r_frame_rate']) if 'r_frame_rate' in video_stream else "Unknown",
                "video_codec": video_stream['codec_name'] if 'codec_name' in video_stream else "Unknown",
                "resolution": f"{video_stream.get('width', 'Unknown')}x{video_stream.get('height', 'Unknown')}"
            })
        
        if audio_stream:
            metadata.update({
                "audio_codec": audio_stream['codec_name'] if 'codec_name' in audio_stream else "Unknown",
                "sample_rate": int(audio_stream['sample_rate']) if 'sample_rate' in audio_stream else "Unknown",
                "channels": int(audio_stream['channels']) if 'channels' in audio_stream else "Unknown"
            })
        
        return metadata
        
    except Exception as e:
        print(f"Error extracting metadata with ffprobe: {e}")
        
        # Fallback: Extract metadata from URL parameters
        if video_url:
            try:
                import urllib.parse
                parsed_url = urllib.parse.urlparse(video_url)
                params = urllib.parse.parse_qs(parsed_url.query)
                
                fallback_metadata = {
                    "duration_sec": "Unknown",
                    "fps": "Unknown", 
                    "resolution": "Unknown",
                    "video_codec": "Unknown",
                    "audio_codec": "Unknown",
                    "source": "URL parameters"
                }
                
                # Try to extract duration from URL
                if 'duration_s' in params:
                    fallback_metadata["duration_sec"] = float(params['duration_s'][0])
                
                # Try to extract resolution from URL tags
                for key, values in params.items():
                    if 'tag' in key and values:
                        tag = values[0]
                        if '720p' in tag:
                            fallback_metadata["resolution"] = "1280x720"
                        elif '480p' in tag:
                            fallback_metadata["resolution"] = "854x480"
                        elif '360p' in tag:
                            fallback_metadata["resolution"] = "640x360"
                
                # Try to extract bitrate
                if 'bitrate' in params:
                    fallback_metadata["bitrate"] = int(params['bitrate'][0])
                
                return fallback_metadata
                
            except Exception as url_e:
                print(f"Error extracting metadata from URL: {url_e}")
        
        # Final fallback
        return {
            "duration_sec": "Unknown",
            "fps": "Unknown", 
            "resolution": "Unknown",
            "error": str(e)
        }

def compress_audio_for_whisper(input_path: str, max_size_mb: int = 24) -> str:
    """
    Compress audio file to fit within Whisper's 25MB limit.
    Returns path to compressed audio file.
    """
    try:
        # Create temporary compressed file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        temp_path = temp_file.name
        temp_file.close()
        
        # Get original file size
        original_size = os.path.getsize(input_path)
        max_size_bytes = max_size_mb * 1024 * 1024
        
        print(f"📊 Original file size: {original_size / (1024*1024):.1f}MB")
        
        if original_size <= max_size_bytes:
            print("✅ File size is within limit, no compression needed")
            return input_path
        
        print(f"🔧 Compressing audio to fit within {max_size_mb}MB limit...")
        
        # Calculate compression ratio needed
        compression_ratio = original_size / max_size_bytes
        bitrate = max(32, int(128 / compression_ratio))  # Minimum 32kbps
        
        # Compress using FFmpeg
        ffmpeg_path, _ = get_ffmpeg_paths()
        
        cmd = [
            ffmpeg_path, '-y', '-i', input_path,
            '-acodec', 'mp3', '-ab', f'{bitrate}k',
            '-ar', '16000',  # 16kHz sample rate (good for speech)
            '-ac', '1',      # Mono
            temp_path
        ]
        
        env = os.environ.copy()
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        if result.returncode != 0:
            print(f"⚠️ FFmpeg compression failed: {result.stderr}")
            return input_path  # Return original if compression fails
        
        # Check compressed file size
        compressed_size = os.path.getsize(temp_path)
        print(f"✅ Compressed file size: {compressed_size / (1024*1024):.1f}MB")
        
        if compressed_size <= max_size_bytes:
            return temp_path
        else:
            print(f"⚠️ Compression not sufficient, trying chunking...")
            return chunk_audio_for_whisper(input_path, max_size_mb)
            
    except Exception as e:
        print(f"⚠️ Audio compression failed: {e}")
        return input_path  # Return original if compression fails

def chunk_audio_for_whisper(input_path: str, max_size_mb: int = 24) -> str:
    """
    Split audio into chunks that fit within Whisper's limit.
    Returns path to first chunk (for now, we'll transcribe chunks separately).
    """
    try:
        # Get audio duration
        cmd = [FFPROBE_PATH, '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', input_path]
        env = os.environ.copy()
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        if result.returncode != 0:
            print(f"⚠️ Could not get audio duration: {result.stderr}")
            return input_path
        
        duration = float(result.stdout.strip())
        print(f"📊 Audio duration: {duration:.1f} seconds")
        
        # Calculate chunk duration (aim for 20MB chunks)
        chunk_duration = (max_size_mb * 0.8) * 60  # Rough estimate: 20MB ≈ 20 minutes
        
        if duration <= chunk_duration:
            return input_path  # No chunking needed
        
        print(f"🔧 Splitting audio into chunks of {chunk_duration/60:.1f} minutes each...")
        
        # Create first chunk
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        temp_path = temp_file.name
        temp_file.close()
        
        cmd = [
            FFMPEG_PATH, '-y', '-i', input_path,
            '-t', str(chunk_duration),
            '-acodec', 'mp3', '-ab', '64k',
            '-ar', '16000', '-ac', '1',
            temp_path
        ]
        
        env = os.environ.copy()
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        if result.returncode != 0:
            print(f"⚠️ Audio chunking failed: {result.stderr}")
            return input_path
        
        return temp_path
        
    except Exception as e:
        print(f"⚠️ Audio chunking failed: {e}")
        return input_path

def transcribe_video(video_path: str, language: str = None) -> str:
    """Transcribe video using OpenAI Whisper API with file size handling."""
    try:
        # Get API key from environment
        OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is not set. Please check your .env file.")
        
        # Initialize OpenAI client
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        
        # Check and compress audio if needed
        processed_path = compress_audio_for_whisper(video_path)
        
        # Open the audio file
        with open(processed_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language,  # Auto-detect if None
                response_format="text"
            )
        
        # Track token usage for Whisper (estimate based on transcript length)
        estimated_tokens = len(transcript.split()) * 1.3  # Rough estimate
        track_openai_call("whisper-1", "transcribe_audio", None, f"Transcript length: {len(transcript)} chars, Language: {language or 'auto'}")
        
        # Clean up temporary file if created
        if processed_path != video_path and os.path.exists(processed_path):
            try:
                os.remove(processed_path)
            except:
                pass
        
        return transcript
        
    except Exception as e:
        print(f"Error transcribing video: {e}")
        
        # If it's a file size error, try with more aggressive compression
        if "413" in str(e) or "Maximum content size limit" in str(e):
            print("🔄 Retrying with more aggressive compression...")
            try:
                # Try with 20MB limit
                compressed_path = compress_audio_for_whisper(video_path, max_size_mb=20)
                
                with open(compressed_path, "rb") as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        language=language,
                        response_format="text"
                    )
                
                # Clean up
                if compressed_path != video_path and os.path.exists(compressed_path):
                    try:
                        os.remove(compressed_path)
                    except:
                        pass
                
                return transcript
                
            except Exception as e2:
                print(f"⚠️ Retry failed: {e2}")
                return f"Transcription failed: File too large even after compression. Original error: {str(e)}"
        
        return f"Transcription failed: {str(e)}"

def extract_keywords(text: str, top_n: int = 10) -> list:
    """Enhanced keyword extraction using NLTK."""
    try:
        # Download required NLTK data if not present
        try:
            nltk.data.find('tokenizers/punkt_tab')
        except LookupError:
            nltk.download('punkt_tab', quiet=True)
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords', quiet=True)
        
        try:
            nltk.data.find('taggers/averaged_perceptron_tagger')
        except LookupError:
            nltk.download('averaged_perceptron_tagger', quiet=True)
        
        # Tokenize and get POS tags
        tokens = word_tokenize(text.lower())
        pos_tags = pos_tag(tokens)
        
        # Get stopwords
        stop_words = set(stopwords.words('english'))
        
        # Filter for meaningful words (nouns, adjectives, verbs)
        meaningful_words = []
        for word, pos in pos_tags:
            if (word not in stop_words and 
                len(word) > 2 and 
                word.isalpha() and
                pos in ['NN', 'NNS', 'NNP', 'NNPS', 'JJ', 'JJR', 'JJS', 'VB', 'VBD', 'VBG', 'VBN', 'VBP', 'VBZ']):
                meaningful_words.append(word)
        
        # Count frequency
        counter = Counter(meaningful_words)
        return [word for word, _ in counter.most_common(top_n)]
        
    except Exception as e:
        print(f"Error in enhanced keyword extraction: {e}")
        # Fallback to simple extraction
        words = re.findall(r"\b\w+\b", text.lower())
        stopwords_set = {"the","is","a","an","and","or","to","of","in","on","for","with","this","that","but","not","you","we","they","have","has","had","will","would","could","should"}
        filtered = [w for w in words if w not in stopwords_set and len(w) > 2]
        counter = Counter(filtered)
        return [w for w, _ in counter.most_common(top_n)]

def analyze_video(url: str, fb_metadata: dict = None, fast_mode: bool = False) -> dict:
    """
    Full pipeline: download → metadata → transcription → keywords → quality analysis.
    
    Args:
        url: Video URL
        fb_metadata: Facebook ad metadata
        fast_mode: If True, skip slow optional analysis (similar videos, enhancements)
                   Fast mode reduces time from 10-30 min to 2-5 min
    """
    try:
        path = download_video(url)
        metadata = extract_metadata(path, url)  # Pass URL for fallback
        transcript = transcribe_video(path)
        basic_keywords = extract_keywords(transcript)
        
        # === NEW: COMPREHENSIVE TRANSCRIPT ANALYSIS WITH OPENAI ===
        print("\n📝 Starting comprehensive transcript analysis...")
        
        transcript_analysis = None
        try:
            from transcript_analyzer_openai import analyze_transcript_full, detect_language
            
            # Auto-detect language and get comprehensive analysis
            detected_language = detect_language(transcript)
            transcript_analysis = analyze_transcript_full(transcript, auto_detect_language=True)
            print(f"✅ Transcript analysis complete - Score: {transcript_analysis.get('score', 0)}/100")
            
            # Show key insights
            if transcript_analysis.get('conversion_killers', {}).get('total_issues', 0) > 0:
                print(f"⚠️ Found {transcript_analysis['conversion_killers']['total_issues']} conversion issues")
            
            arc_type = transcript_analysis.get('emotional_arc', {}).get('arc_type', 'unknown')
            print(f"📈 Emotional arc: {arc_type}")
            
        except Exception as e:
            print(f"⚠️ Could not analyze transcript: {e}")
            import traceback
            traceback.print_exc()
        
        # === NEW: TRANSCRIPT REWRITING & OPTIMIZATION ===
        print("\n🔄 Starting transcript rewriting and optimization...")
        
        transcript_rewrite = None
        try:
            from transcript_rewriter import process_transcript
            
            # Process transcript for rewriting and optimization
            transcript_rewrite = process_transcript(
                transcript=transcript,
                rewrite_threshold=60,
                generate_n_variants=3,
                tone="conversational"
            )
            
            print(f"✅ Transcript rewriting complete")
            print(f"   📊 Original score: {transcript_rewrite.get('final_score_before', 0)}/100")
            print(f"   📈 Optimized score: {transcript_rewrite.get('final_score_after', 0)}/100")
            print(f"   🔧 Weak layers improved: {len(transcript_rewrite.get('weak_layers', []))}")
            print(f"   🎯 Variants generated: {len(transcript_rewrite.get('variants', []))}")
            
        except Exception as e:
            print(f"⚠️ Could not rewrite transcript: {e}")
            import traceback
            traceback.print_exc()
        
        # === MUSIC/AUDIO ANALYSIS (FOR ALL VIDEOS) ===
        print("\n🎵 Starting music/audio analysis...")
        music_analysis = None
        try:
            from music_analyzer import analyze_music_content, generate_music_search_queries
            duration = metadata.get("duration_sec") if isinstance(metadata.get("duration_sec"), (int, float)) else None
            
            # ALWAYS analyze audio for ALL videos (not just music-only)
            # This is critical for understanding trending music, mood, and audio quality
            music_analysis = analyze_music_content(
                transcript=transcript, 
                video_path=path,  # Pass actual video file for analysis
                video_duration=duration,
                force_analysis=True  # Force analysis even if transcript exists
            )
            
            if music_analysis:
                is_music_only = music_analysis.get('is_music_only', False)
                if is_music_only:
                    print(f"✅ Music-only video detected and analyzed")
                else:
                    print(f"✅ Background music/audio analyzed")
                
                # Show music details
                if music_analysis.get('suggested_genres'):
                    print(f"   🎼 Genre: {', '.join(music_analysis['suggested_genres'][:2])}")
                if music_analysis.get('mood_tags'):
                    print(f"   🎭 Mood: {', '.join(music_analysis['mood_tags'][:2])}")
                if music_analysis.get('tempo_classification'):
                    print(f"   ⚡ Tempo: {music_analysis['tempo_classification']}")
                
                # Generate music-specific search queries if applicable
                if is_music_only:
                    music_queries = generate_music_search_queries(music_analysis, fb_metadata)
                    print(f"   Generated {len(music_queries)} music search queries")
            else:
                print("⚠️ No audio/music detected in video")
        except Exception as e:
            print(f"⚠️ Could not analyze music/audio: {e}")
            import traceback
            traceback.print_exc()
        
        # === NEW: COMPREHENSIVE QUALITY ANALYSIS ===
        print("\n🔍 Starting comprehensive quality analysis...")
        
        quality_analysis = None
        audio_quality = None
        
        try:
            # Video quality analysis (visual, technical, platform fit)
            from video_quality_analyzer import analyze_video_quality
            quality_analysis = analyze_video_quality(path)
            print("✅ Video quality analysis complete")
        except Exception as e:
            print(f"⚠️ Could not analyze video quality: {e}")
        
        try:
            # Audio quality analysis
            from audio_quality_analyzer import analyze_audio_quality
            audio_quality = analyze_audio_quality(path, transcript, music_analysis)
            print("✅ Audio quality analysis complete")
        except Exception as e:
            print(f"⚠️ Could not analyze audio quality: {e}")
            if "codec" in str(e).lower() or "library" in str(e).lower():
                print("💡 Tip: Audio analysis works best with WAV/MP3 files. Video format support may be limited.")
            audio_quality = {"error": str(e), "audio_present": False}
        
        # === AI-POWERED CATEGORY PREDICTION (BEFORE KEYWORDS) ===
        print("\n🎯 Starting AI-powered category prediction...")
        
        ai_category_prediction = None
        try:
            from ai_category_predictor import predict_video_category
            ai_category_prediction = predict_video_category(
                fb_metadata=fb_metadata,
                transcript=transcript if not music_analysis else "",
                video_analysis={"metadata": metadata, "quality_analysis": quality_analysis},
                music_analysis=music_analysis,
                video_path=path  # Pass video path for visual analysis
            )
            
            print(f"✅ AI Category Prediction Complete")
            print(f"   📂 Predicted Category: {ai_category_prediction.get('main_category', 'Unknown')}")
            print(f"   📁 Predicted Subcategory: {ai_category_prediction.get('subcategory', 'General')}")
            print(f"   🎯 Confidence Score: {ai_category_prediction.get('confidence_score', 0)}/100")
            
            # Update fb_metadata with AI-predicted category for better keyword generation
            if ai_category_prediction and ai_category_prediction.get('main_category') != 'Unknown':
                if not fb_metadata:
                    fb_metadata = {}
                fb_metadata['ai_predicted_category'] = ai_category_prediction['main_category']
                fb_metadata['ai_predicted_subcategory'] = ai_category_prediction['subcategory']
                fb_metadata['ai_product_name'] = ai_category_prediction.get('product_name')
                fb_metadata['ai_brand_name'] = ai_category_prediction.get('brand_name')
                fb_metadata['category_confidence'] = ai_category_prediction['confidence_score']
                
        except Exception as e:
            print(f"⚠️ Could not predict category with AI: {e}")
        
        # Generate AI-powered search keywords if Facebook metadata is provided
        search_keywords = None
        if fb_metadata:
            try:
                # Use AI-powered keyword generator for better results
                from ai_keyword_generator import generate_ai_search_keywords
                search_keywords = generate_ai_search_keywords(
                    fb_metadata=fb_metadata,
                    transcript=transcript if not music_analysis else "",  # Skip transcript for music
                    video_analysis={"metadata": metadata, "quality_analysis": quality_analysis},
                    music_analysis=music_analysis,
                    ai_category=ai_category_prediction  # Pass AI category prediction
                )
                
                # Generate PRIMARY queries from AI category prediction
                if ai_category_prediction:
                    category = ai_category_prediction.get('main_category', '')
                    subcategory = ai_category_prediction.get('subcategory', '')
                    product = ai_category_prediction.get('product_name', '')
                    brand = ai_category_prediction.get('brand_name', '')
                    
                    # Build category-focused queries (THESE SHOULD BE FIRST!)
                    category_queries = []
                    
                    if product and product not in ['null', None, '']:
                        category_queries.append(f"{product} video")
                        category_queries.append(f"{product} demo")
                        category_queries.append(f"how to use {product}")
                    
                    if subcategory:
                        category_queries.append(f"{subcategory} video")
                        category_queries.append(f"best {subcategory}")
                        category_queries.append(f"{subcategory} tutorial")
                    
                    if category:
                        category_queries.append(f"{category} ad")
                        category_queries.append(f"{category} commercial")
                    
                    if brand and brand not in ['null', None, '']:
                        category_queries.append(f"{brand} {subcategory if subcategory else category}")
                        category_queries.append(f"{brand} video")
                    
                    print(f"📊 Generated {len(category_queries)} category-focused queries")
                    
                    # PREPEND category queries (they are MOST important!)
                    search_keywords["youtube_search_queries"] = category_queries + search_keywords["youtube_search_queries"][:5]
                    search_keywords["tiktok_search_queries"] = category_queries[:3] + search_keywords["tiktok_search_queries"][:3]
                
                # Add music queries LAST (for background music matching only, NOT primary search!)
                if music_analysis:
                    from music_analyzer import generate_music_search_queries
                    music_queries = generate_music_search_queries(music_analysis, fb_metadata)
                    # APPEND music queries (not prepend!) - only use top 2
                    search_keywords["youtube_search_queries"] += music_queries[:2]
                    search_keywords["tiktok_search_queries"] += music_queries[:1]
                
                print(f"✅ Generated {len(search_keywords['youtube_search_queries'])} AI-powered YouTube queries")
                print(f"✅ Generated {len(search_keywords['tiktok_search_queries'])} AI-powered TikTok queries")
                print(f"✅ Generated {len(search_keywords.get('instagram_search_queries', []))} AI-powered Instagram queries")
                print(f"✅ Generated {len(search_keywords.get('video_specific_keywords', []))} video-specific keywords")
                print(f"✅ Generated {len(search_keywords.get('trending_keywords', []))} trending keywords")
                
                # === NEW: FIND SIMILAR VIDEOS USING EMBEDDINGS ===
                similar_videos = None
                enhancement_recommendations = None
                
                if not fast_mode:
                    print("\n🎯 Finding similar videos using multimodal embeddings...")
                    print("💡 Note: This can take 5-10 minutes. Enable fast_mode=True to skip.")
                    
                    try:
                        from video_similarity import find_similar_videos
                        
                        # Combine top queries for search
                        combined_queries = (
                            search_keywords['youtube_search_queries'][:5] +
                            search_keywords['tiktok_search_queries'][:3]
                        )
                        
                        similar_videos = find_similar_videos(
                            video_path=path,
                            transcript=transcript,
                            music_analysis=music_analysis,
                            search_queries=combined_queries,
                            max_candidates=30,  # Analyze up to 30 videos (increased from 15 for better results)
                            similarity_threshold=0.55  # 55% similarity (lowered from 60% to find more results)
                        )
                        
                        if similar_videos:
                            print(f"\n✅ Found {len(similar_videos)} highly similar videos:")
                            for i, vid in enumerate(similar_videos[:5], 1):
                                print(f"   {i}. {vid['title'][:60]} (Similarity: {vid['similarity_score']:.2%})")
                        else:
                            print("⚠️ No similar videos found above threshold")
                                
                    except Exception as e:
                        print(f"⚠️ Could not find similar videos: {e}")
                        import traceback
                        traceback.print_exc()
                    
                    # === NEW: ANALYZE TOP SIMILAR VIDEOS FOR COMPARISON ===
                    if similar_videos:
                        print("\n📊 Analyzing top similar videos for detailed comparison...")
                        print("💡 This will download and analyze top 1 video for accurate recommendations")
                        
                        analyzed_count = 0
                        max_to_analyze = 1  # Analyze only top 1 for speed (can increase to 3 for more accuracy)
                        
                        for i, video in enumerate(similar_videos[:max_to_analyze], 1):
                            print(f"\n   [{i}/{max_to_analyze}] Analyzing: {video['title'][:50]}...")
                            
                            try:
                                # Download the video (using local function)
                                video_path_similar = download_video(video['url'])
                                
                                if not video_path_similar:
                                    print(f"      ⚠️ Download failed, skipping")
                                    continue
                                
                                print(f"      ✓ Downloaded")
                                
                                # Quick analysis (audio, music, quality - skip expensive transcript)
                                print(f"      ⏳ Running analysis...")
                                
                                # Extract metadata
                                metadata_similar = extract_metadata(video_path_similar, video['url'])
                                
                                # Get duration
                                video['duration'] = metadata_similar.get('duration', 0)
                                
                                # Audio quality analysis
                                audio_quality_similar = analyze_audio_quality(video_path_similar)
                                print(f"         ✓ Audio analyzed")
                                
                                # Music analysis
                                music_analysis_similar = analyze_music_content(video_path_similar, metadata_similar)
                                print(f"         ✓ Music analyzed")
                                
                                # Visual quality analysis
                                from video_quality_analyzer import analyze_video_quality
                                quality_analysis_similar = analyze_video_quality(video_path_similar)
                                print(f"         ✓ Quality analyzed")
                                
                                # Skip transcription for speed (not critical for recommendations)
                                print(f"         ⏭️  Transcription skipped (save time)")
                                
                                # Add full analysis to video data
                                video['audio_analysis'] = audio_quality_similar
                                video['music_analysis'] = music_analysis_similar
                                video['quality_analysis'] = quality_analysis_similar
                                video['analyzed'] = True
                                
                                analyzed_count += 1
                                print(f"      ✅ Analysis complete")
                                
                                # Clean up downloaded file
                                try:
                                    import os
                                    os.remove(video_path_similar)
                                except:
                                    pass
                                
                            except Exception as e:
                                print(f"      ⚠️ Analysis failed: {e}")
                                continue
                        
                        if analyzed_count > 0:
                            print(f"\n✅ Successfully analyzed {analyzed_count} similar video(s) for comparison")
                        else:
                            print(f"\n⚠️ Could not analyze any similar videos - recommendations will be limited")
                    
                    # === NEW: QUALITY ENHANCEMENT RECOMMENDATIONS ===
                    if similar_videos:
                        print("\n🎯 Generating quality enhancement recommendations...")
                        
                        try:
                            from quality_enhancement_advisor import generate_enhancement_recommendations
                            
                            # Collect all flaws and suggestions from basic analyzers first
                            all_flaws_for_nca = []
                            all_suggestions_for_nca = []
                            
                            if quality_analysis and "flaws_detected" in quality_analysis:
                                all_flaws_for_nca.extend(quality_analysis["flaws_detected"])
                                all_suggestions_for_nca.extend(quality_analysis["improvement_suggestions"])
                            
                            if audio_quality and "flaws" in audio_quality:
                                all_flaws_for_nca.extend(audio_quality["flaws"])
                                all_suggestions_for_nca.extend(audio_quality["suggestions"])
                            
                            if transcript_analysis and "recommendations" in transcript_analysis:
                                all_suggestions_for_nca.extend(transcript_analysis["recommendations"])
                            
                            # Prepare your video analysis
                            your_video_data = {
                                "audio_analysis": audio_quality,
                                "music_analysis": music_analysis,
                                "quality_analysis": quality_analysis,
                                "transcript_analysis": transcript_analysis,
                                "duration": quality_analysis.get('duration_seconds', 0) if quality_analysis else 0,
                                "ai_category": ai_category_prediction,
                                "all_flaws": all_flaws_for_nca,  # Include all detected flaws
                                "all_suggestions": all_suggestions_for_nca  # Include all suggestions
                            }
                            
                            # Generate recommendations
                            enhancement_recommendations = generate_enhancement_recommendations(
                                your_video_analysis=your_video_data,
                                similar_videos=similar_videos,
                                export_for_nca=True  # Export JSON for NCA Toolkit
                            )
                            
                            print("\n✅ Enhancement recommendations generated!")
                            print("💾 Data exported to 'nca_enhancement_data.json' for NCA Toolkit")
                            
                        except Exception as e:
                            print(f"⚠️ Could not generate enhancement recommendations: {e}")
                            import traceback
                            traceback.print_exc()
                else:
                    print("\n⚡ FAST MODE: Skipping similar video search and enhancements (saves 5-10 minutes)")
                
            except Exception as e:
                print(f"Warning: AI keyword generation failed, falling back to basic keywords: {e}")
                # Fallback to original keyword generator
                try:
                    from keyword_generator import generate_search_keywords
                    search_keywords = generate_search_keywords(
                        fb_metadata=fb_metadata,
                        transcript=transcript if not music_analysis else "",
                        video_keywords=basic_keywords
                    )
                    print(f"✅ Generated {len(search_keywords['youtube_search_queries'])} fallback YouTube queries")
                    print(f"✅ Generated {len(search_keywords['tiktok_search_queries'])} fallback TikTok queries")
                except Exception as e2:
                    print(f"Error: Both AI and fallback keyword generation failed: {e2}")
        
        # Combine all flaws and suggestions
        all_flaws = []
        all_suggestions = []
        
        if quality_analysis and "flaws_detected" in quality_analysis:
            all_flaws.extend(quality_analysis["flaws_detected"])
            all_suggestions.extend(quality_analysis["improvement_suggestions"])
        
        if audio_quality and "flaws" in audio_quality:
            all_flaws.extend(audio_quality["flaws"])
            all_suggestions.extend(audio_quality["suggestions"])
        
        # Add transcript analysis recommendations
        if transcript_analysis and "recommendations" in transcript_analysis:
            transcript_recs = transcript_analysis["recommendations"]
            all_suggestions.extend(transcript_recs)
            print(f"📝 Added {len(transcript_recs)} transcript recommendations")
        
        print(f"\n📊 Quality Report: {len(all_flaws)} flaws detected, {len(all_suggestions)} suggestions provided")
        
        # cleanup temp file
        try:
            os.remove(path)
        except:
            pass

        # Get token usage summary
        from token_tracker import get_token_summary
        token_usage = get_token_summary()
        
        # Print token usage summary
        from token_tracker import print_token_summary
        print_token_summary()
        
        return {
            "metadata": metadata,
            "transcript": transcript,
            "keywords": basic_keywords,
            "search_keywords": search_keywords,  # Cross-platform search
            "similar_videos": similar_videos,  # NEW: Similar videos found using embeddings
            "enhancement_recommendations": enhancement_recommendations,  # NEW: Quality improvement recommendations
            "music_analysis": music_analysis,  # Music analysis if detected
            "quality_analysis": quality_analysis,  # Video quality analysis
            "audio_quality": audio_quality,  # Audio quality analysis
            "transcript_analysis": transcript_analysis,  # Comprehensive transcript analysis
            "transcript_rewrite": transcript_rewrite,  # Transcript rewriting and optimization
            "ai_category_prediction": ai_category_prediction,  # AI-powered category prediction
            "all_flaws": all_flaws,  # Combined flaws from all analyses
            "all_suggestions": all_suggestions,  # Combined suggestions
            "token_usage": token_usage  # Token usage tracking
        }
    except Exception as e:
        print(f"Error in analyze_video: {e}")
        return {
            "metadata": {"error": str(e)},
            "transcript": f"Analysis failed: {str(e)}",
            "keywords": [],
            "search_keywords": None,
            "music_analysis": None,
            "quality_analysis": None,
            "audio_quality": None,
            "transcript_analysis": None,
            "transcript_rewrite": None,
            "all_flaws": [],
            "all_suggestions": []
        }
