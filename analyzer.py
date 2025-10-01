import os
import tempfile
import requests
import json
import subprocess
from faster_whisper import WhisperModel
from collections import Counter
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag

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
        # Set FFmpeg path for Windows
        ffmpeg_path = r"C:\Users\Drawphics\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin\ffmpeg.exe"
        ffprobe_path = r"C:\Users\Drawphics\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin\ffprobe.exe"
        
        # Use subprocess to call ffprobe directly
        cmd = [
            ffprobe_path,
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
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

def transcribe_video(video_path: str) -> str:
    """Transcribe video using Faster Whisper (base model)."""
    try:
        model = WhisperModel("base", device="cpu", compute_type="int8")
        segments, info = model.transcribe(video_path)
        text = " ".join([segment.text for segment in segments])
        return text
    except Exception as e:
        print(f"Error transcribing video: {e}")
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

def analyze_video(url: str, fb_metadata: dict = None) -> dict:
    """Full pipeline: download → metadata → transcription → keywords → quality analysis."""
    try:
        path = download_video(url)
        metadata = extract_metadata(path, url)  # Pass URL for fallback
        transcript = transcribe_video(path)
        basic_keywords = extract_keywords(transcript)
        
        # Check if video is music-only and analyze audio
        music_analysis = None
        try:
            from music_analyzer import analyze_music_content, generate_music_search_queries
            duration = metadata.get("duration_sec") if isinstance(metadata.get("duration_sec"), (int, float)) else None
            
            # Pass video path for actual audio analysis
            music_analysis = analyze_music_content(
                transcript=transcript, 
                video_path=path,  # Pass actual video file for analysis
                video_duration=duration
            )
            
            if music_analysis:
                print(f"🎵 Music-only video detected and analyzed")
                # Generate music-specific search queries
                music_queries = generate_music_search_queries(music_analysis, fb_metadata)
                print(f"   Generated {len(music_queries)} music search queries")
        except Exception as e:
            print(f"Warning: Could not analyze music: {e}")
            import traceback
            traceback.print_exc()
        
        # Generate search keywords if Facebook metadata is provided
        search_keywords = None
        if fb_metadata:
            try:
                from keyword_generator import generate_search_keywords
                search_keywords = generate_search_keywords(
                    fb_metadata=fb_metadata,
                    transcript=transcript if not music_analysis else "",  # Skip transcript for music
                    video_keywords=basic_keywords
                )
                
                # Add music queries to search keywords if music detected
                if music_analysis:
                    from music_analyzer import generate_music_search_queries
                    music_queries = generate_music_search_queries(music_analysis, fb_metadata)
                    # Prepend music queries
                    search_keywords["youtube_search_queries"] = music_queries + search_keywords["youtube_search_queries"]
                    search_keywords["tiktok_search_queries"] = music_queries[:3] + search_keywords["tiktok_search_queries"]
                
                print(f"✅ Generated {len(search_keywords['youtube_search_queries'])} YouTube queries")
                print(f"✅ Generated {len(search_keywords['tiktok_search_queries'])} TikTok queries")
            except Exception as e:
                print(f"Warning: Could not generate search keywords: {e}")
        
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
        
        # Combine all flaws and suggestions
        all_flaws = []
        all_suggestions = []
        
        if quality_analysis and "flaws_detected" in quality_analysis:
            all_flaws.extend(quality_analysis["flaws_detected"])
            all_suggestions.extend(quality_analysis["improvement_suggestions"])
        
        if audio_quality and "flaws" in audio_quality:
            all_flaws.extend(audio_quality["flaws"])
            all_suggestions.extend(audio_quality["suggestions"])
        
        print(f"\n📊 Quality Report: {len(all_flaws)} flaws detected, {len(all_suggestions)} suggestions provided")
        
        # cleanup temp file
        try:
            os.remove(path)
        except:
            pass

        return {
            "metadata": metadata,
            "transcript": transcript,
            "keywords": basic_keywords,
            "search_keywords": search_keywords,  # Cross-platform search
            "music_analysis": music_analysis,  # Music analysis if detected
            "quality_analysis": quality_analysis,  # Video quality analysis
            "audio_quality": audio_quality,  # Audio quality analysis
            "all_flaws": all_flaws,  # Combined flaws from all analyses
            "all_suggestions": all_suggestions  # Combined suggestions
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
            "all_flaws": [],
            "all_suggestions": []
        }
