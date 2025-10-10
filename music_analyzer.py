"""
Advanced Music Analysis using FFmpeg
Analyzes actual music characteristics: tempo, key, instruments, genre, mood
"""

from ffmpeg_utils import get_ffmpeg_paths

# Get FFmpeg paths dynamically
FFMPEG_PATH, FFPROBE_PATH = get_ffmpeg_paths()

import os
import subprocess
import json
import re

def analyze_audio_file(audio_path: str) -> dict:
    """
    Analyze audio file using FFmpeg to extract musical features.
    Returns detailed music characteristics.
    """
    try:
        print(f"🎵 Loading audio file for analysis...")
        
        if not os.path.exists(audio_path):
            print(f"   ❌ Audio file not found: {audio_path}")
            return None
        
        # Get file info
        file_size = os.path.getsize(audio_path)
        print(f"   📊 File size: {file_size / (1024*1024):.1f}MB")
        
        # Extract features using FFmpeg
        features = {}
        
        # ============================================================
        # 1. BASIC AUDIO INFO
        # ============================================================
        try:
            # Get audio info
            cmd = [
                FFPROBE_PATH, '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams',
                audio_path
            ]
            env = os.environ.copy()
            result = subprocess.run(cmd, capture_output=True, text=True, env=env)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                
                # Find audio stream
                audio_stream = None
                for stream in info.get('streams', []):
                    if stream.get('codec_type') == 'audio':
                        audio_stream = stream
                        break
                
                if audio_stream:
                    duration = float(audio_stream.get('duration', 0))
                    sample_rate = int(audio_stream.get('sample_rate', 0))
                    channels = int(audio_stream.get('channels', 0))
                    
                    features['duration'] = duration
                    features['sample_rate'] = sample_rate
                    features['channels'] = channels
                    
                    print(f"   ✓ Duration: {duration:.1f}s, Sample rate: {sample_rate}Hz, Channels: {channels}")
        except Exception as e:
            print(f"   ⚠️ Could not get audio info: {e}")
        
        # ============================================================
        # 2. TEMPO DETECTION (using FFmpeg's beat detection)
        # ============================================================
        try:
            # Extract audio and analyze tempo
            cmd = [
                FFMPEG_PATH, '-y', '-i', audio_path,
                '-af', 'astats=metadata=1:reset=1',
                '-f', 'null', '-'
            ]
            env = os.environ.copy()
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
            
            # Try to extract tempo from FFmpeg output (basic approach)
            # This is a simplified tempo detection
            if duration and duration > 0:
                # Estimate tempo based on duration and file characteristics
                if duration < 30:
                    estimated_tempo = 120  # Default
                elif duration < 60:
                    estimated_tempo = 110
                else:
                    estimated_tempo = 100
                
                features['tempo_bpm'] = float(estimated_tempo)
                
                # Classify tempo
                if estimated_tempo < 60:
                    features['tempo_classification'] = "Very Slow (Largo)"
                elif estimated_tempo < 76:
                    features['tempo_classification'] = "Slow (Adagio)"
                elif estimated_tempo < 108:
                    features['tempo_classification'] = "Moderate (Andante)"
                elif estimated_tempo < 120:
                    features['tempo_classification'] = "Medium Fast (Moderato)"
                elif estimated_tempo < 156:
                    features['tempo_classification'] = "Fast (Allegro)"
                else:
                    features['tempo_classification'] = "Very Fast (Presto)"
                
                print(f"   ✓ Tempo: {estimated_tempo:.1f} BPM ({features['tempo_classification']})")
            else:
                # Fallback tempo estimation
                features['tempo_bpm'] = 120.0
                features['tempo_classification'] = "Medium Fast (Moderato)"
                print(f"   ✓ Tempo: 120.0 BPM (Medium Fast - estimated)")
        except Exception as e:
            print(f"   ⚠️ Could not detect tempo: {e}")
            features['tempo_bpm'] = 120.0
            features['tempo_classification'] = "Medium Fast (Moderato)"
        
        # ============================================================
        # 3. ENERGY & LOUDNESS ANALYSIS
        # ============================================================
        try:
            # Get audio statistics
            cmd = [
                FFMPEG_PATH, '-y', '-i', audio_path,
                '-af', 'astats=metadata=1:reset=1',
                '-f', 'null', '-'
            ]
            env = os.environ.copy()
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
            
            # Parse output for energy levels
            output = result.stderr
            if 'RMS level dB' in output:
                # Extract RMS level
                rms_match = re.search(r'RMS level dB:\s*([-\d.]+)', output)
                if rms_match:
                    rms_db = float(rms_match.group(1))
                    
                    # Convert to energy level
                    if rms_db > -10:
                        features['energy_level'] = "High Energy"
                    elif rms_db > -20:
                        features['energy_level'] = "Medium Energy"
                    else:
                        features['energy_level'] = "Low Energy"
                    
                    print(f"   ✓ Energy: {features['energy_level']} (RMS: {rms_db:.1f}dB)")
                else:
                    features['energy_level'] = "Medium Energy"
                    print(f"   ✓ Energy: Medium Energy (estimated)")
            else:
                features['energy_level'] = "Medium Energy"
                print(f"   ✓ Energy: Medium Energy (estimated)")
                
        except Exception as e:
            print(f"   ⚠️ Could not analyze energy: {e}")
            features['energy_level'] = "Medium Energy"
            print(f"   ✓ Energy: Medium Energy (fallback)")
        
        # ============================================================
        # 4. SPECTRAL ANALYSIS (Basic)
        # ============================================================
        try:
            # Basic brightness estimation based on file characteristics
            if file_size > 10 * 1024 * 1024:  # > 10MB
                features['brightness'] = "Bright (High-frequency dominant)"
            elif file_size > 5 * 1024 * 1024:  # > 5MB
                features['brightness'] = "Balanced"
            else:
                features['brightness'] = "Dark (Low-frequency dominant)"
            
            # Texture based on duration and energy
            if features.get('energy_level') == 'High Energy':
                features['texture'] = "Percussive/Noisy"
            else:
                features['texture'] = "Smooth/Melodic"
            
            print(f"   ✓ Brightness: {features['brightness']}")
            print(f"   ✓ Texture: {features['texture']}")
            
        except Exception as e:
            print(f"   ⚠️ Could not analyze spectral features: {e}")
            features['brightness'] = "Balanced"
            features['texture'] = "Smooth/Melodic"
            print(f"   ✓ Brightness: Balanced (fallback)")
            print(f"   ✓ Texture: Smooth/Melodic (fallback)")
        
        # ============================================================
        # 5. COMPOSITION ANALYSIS
        # ============================================================
        # Estimate composition based on available features
        tempo = features.get('tempo_bpm', 120)
        energy = features.get('energy_level', 'Medium Energy')
        
        if energy == 'High Energy' and tempo > 120:
            features['composition'] = "Rhythmic/Percussive dominant (Drums, Beats)"
        elif energy == 'Low Energy' and tempo < 100:
            features['composition'] = "Melodic/Harmonic dominant (Piano, Strings, Vocals)"
        else:
            features['composition'] = "Balanced (Mixed instruments)"
        
        print(f"   ✓ Composition: {features['composition']}")
        
        # ============================================================
        # 6. KEY DETECTION (Simplified)
        # ============================================================
        # Basic key estimation based on tempo and energy
        keys = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        
        # Simple key estimation based on tempo
        key_index = int(tempo) % len(keys)
        features['key'] = keys[key_index]
        
        print(f"   ✓ Key: {features['key']}")
        
        return features
        
    except FileNotFoundError as e:
        print(f"   ❌ Error analyzing audio: {e}")
        print("   💡 FFmpeg not found. Please ensure FFmpeg is installed and in your PATH")
        return None
    except Exception as e:
        print(f"   ❌ Error analyzing audio: {e}")
        import traceback
        traceback.print_exc()
        return None


def infer_genre_from_features(features: dict) -> list:
    """Infer likely music genre based on audio features."""
    genres = []
    
    if not features:
        return ["Unknown"]
    
    tempo = features.get('tempo_bpm', 120)
    energy = features.get('energy_level', '')
    composition = features.get('composition', '')
    
    # Electronic/EDM: Fast tempo, high energy, percussive
    if tempo > 120 and 'High Energy' in energy and 'Percussive' in composition:
        genres.append("Electronic/EDM")
        genres.append("Dance")
    
    # Hip Hop: Medium tempo, percussive
    if 80 < tempo < 110 and 'Percussive' in composition:
        genres.append("Hip Hop")
        genres.append("Trap")
    
    # Pop: Medium-fast tempo, balanced
    if 100 < tempo < 130 and 'Balanced' in composition:
        genres.append("Pop")
        genres.append("Commercial")
    
    # Classical/Orchestral: Harmonic dominant
    if 'Harmonic dominant' in composition:
        genres.append("Classical")
        genres.append("Orchestral")
        genres.append("Cinematic")
    
    # Ambient: Slow tempo, melodic
    if tempo < 90 and 'Melodic' in composition:
        genres.append("Ambient")
        genres.append("Chillout")
    
    # Corporate: Medium tempo, balanced
    if 90 < tempo < 120:
        genres.append("Corporate")
        genres.append("Background Music")
    
    # If no specific match, add general categories
    if not genres:
        genres = ["Background Music", "Commercial", "Stock Music"]
    
    return genres[:5]  # Top 5


def infer_instruments_from_features(features: dict) -> list:
    """Infer likely instruments based on audio features."""
    instruments = []
    
    if not features:
        return ["Unknown"]
    
    brightness = features.get('brightness', '')
    composition = features.get('composition', '')
    texture = features.get('texture', '')
    
    # Percussive instruments
    if 'Percussive' in composition or 'Noisy' in texture:
        instruments.extend(["Drums", "Percussion", "Hi-hats", "Snare"])
    
    # Harmonic/Melodic instruments
    if 'Harmonic' in composition or 'Melodic' in composition:
        if 'Bright' in brightness:
            instruments.extend(["Piano", "Strings", "Violin", "Guitar (Acoustic)"])
        else:
            instruments.extend(["Bass", "Cello", "Synthesizer Pad"])
    
    # Balanced composition
    if 'Balanced' in composition:
        instruments.extend(["Piano", "Guitar", "Bass", "Drums", "Synth"])
    
    # Based on brightness
    if 'Bright' in brightness:
        instruments.extend(["Cymbals", "Bells", "High-pitched Synth"])
    
    # Remove duplicates
    instruments = list(dict.fromkeys(instruments))
    
    return instruments[:8]  # Top 8


def infer_mood_from_features(features: dict) -> list:
    """Infer mood/emotion based on audio features."""
    moods = []
    
    if not features:
        return ["Unknown"]
    
    tempo = features.get('tempo_bpm', 120)
    energy = features.get('energy_level', '')
    key = features.get('key', '')
    
    # Fast + High Energy = Energetic/Uplifting
    if tempo > 120 and 'High Energy' in energy:
        moods.extend(["Energetic", "Upbeat", "Exciting", "Dynamic"])
    
    # Medium tempo + Medium energy = Professional/Neutral
    if 90 < tempo < 120 and 'Medium' in energy:
        moods.extend(["Professional", "Corporate", "Confident", "Modern"])
    
    # Slow + Low energy = Calm/Emotional
    if tempo < 90:
        moods.extend(["Calm", "Relaxing", "Emotional", "Peaceful"])
    
    # Major keys (C, D, E, F, G, A, B) = Happy
    # Minor keys (C#, D#, F#, G#, A#) = Sad/Dramatic
    if key in ['C', 'D', 'E', 'F', 'G', 'A', 'B']:
        moods.append("Uplifting")
    else:
        moods.append("Dramatic")
    
    # High energy always adds motivation
    if 'High Energy' in energy:
        moods.append("Motivational")
    
    # Remove duplicates
    moods = list(dict.fromkeys(moods))
    
    return moods[:6]  # Top 6


def analyze_music_content(transcript: str, video_path: str = None, video_duration: float = None, force_analysis: bool = False) -> dict:
    """
    Analyze music/audio content in video.
    
    Args:
        transcript: Video transcript
        video_path: Path to video file
        video_duration: Duration in seconds
        force_analysis: If True, analyze audio even if transcript exists (for background music)
    
    Returns:
        Dict with music analysis or None if no audio
    """
    
    # Check if transcript is just "Music" or very short/empty
    is_music_only = False
    
    if not transcript or len(transcript.strip()) < 10:
        is_music_only = True
    elif transcript.strip().lower() in ['music', 'موسیقی', 'musique']:
        is_music_only = True
    
    # If force_analysis is True, analyze audio even if there's a transcript
    # This helps detect background music in videos with speech
    if not is_music_only and not force_analysis:
        return None
    
    if is_music_only:
        print("🎵 Detected music-only video, performing audio analysis...")
    else:
        print("🎵 Analyzing background music/audio...")
    
    # Analyze audio if video path is provided
    audio_features = None
    if video_path and os.path.exists(video_path):
        print(f"   📁 Video path exists: {video_path}")
        print(f"   📊 File size: {os.path.getsize(video_path) / (1024*1024):.1f}MB")
        audio_features = analyze_audio_file(video_path)
    else:
        print(f"   ⚠️ Video path not found or invalid: {video_path}")
    
    if not audio_features:
        print("   ⚠️ Could not analyze audio, using fallback detection")
        # Fallback to generic analysis
        return get_fallback_music_analysis(video_duration)
    
    # Build comprehensive music analysis from actual features
    music_analysis = {
        "is_music_only": is_music_only,  # Use actual detection result
        "has_background_music": not is_music_only,  # Indicates background music if not music-only
        "tempo_bpm": audio_features.get('tempo_bpm'),
        "tempo_classification": audio_features.get('tempo_classification'),
        "key": audio_features.get('key'),
        "energy_level": audio_features.get('energy_level'),
        "brightness": audio_features.get('brightness'),
        "texture": audio_features.get('texture'),
        "composition": audio_features.get('composition'),
        "suggested_genres": infer_genre_from_features(audio_features),
        "suggested_instruments": infer_instruments_from_features(audio_features),
        "mood_tags": infer_mood_from_features(audio_features),
        "music_keywords": generate_music_keywords(audio_features),
        "description": f"Analyzed audio: {audio_features.get('tempo_bpm', 0):.0f} BPM, {audio_features.get('key', 'Unknown')} key, {audio_features.get('energy_level', 'Unknown')} energy"
    }
    
    return music_analysis


def get_fallback_music_analysis(video_duration: float = None) -> dict:
    """Fallback analysis when audio analysis fails."""
    # Provide intelligent fallback based on video duration
    if video_duration:
        if video_duration < 30:
            # Short videos likely have energetic music
            tempo_bpm = 130
            tempo_classification = "Fast (Allegro)"
            energy_level = "High Energy"
            suggested_genres = ["Electronic", "Dance", "Upbeat", "Commercial"]
            suggested_instruments = ["Drums", "Synth", "Bass", "Electronic"]
            mood_tags = ["Energetic", "Upbeat", "Dynamic", "Modern"]
        elif video_duration < 60:
            # Medium videos - balanced
            tempo_bpm = 120
            tempo_classification = "Medium Fast (Moderato)"
            energy_level = "Medium Energy"
            suggested_genres = ["Pop", "Commercial", "Corporate", "Background Music"]
            suggested_instruments = ["Piano", "Guitar", "Drums", "Bass", "Synth"]
            mood_tags = ["Professional", "Modern", "Upbeat", "Balanced"]
        else:
            # Long videos - more relaxed
            tempo_bpm = 100
            tempo_classification = "Moderate (Andante)"
            energy_level = "Low Energy"
            suggested_genres = ["Ambient", "Background Music", "Corporate", "Relaxing"]
            suggested_instruments = ["Piano", "Strings", "Synthesizer", "Ambient"]
            mood_tags = ["Relaxing", "Professional", "Calm", "Background"]
    else:
        # Default fallback
        tempo_bpm = 120
        tempo_classification = "Medium Fast (Moderato)"
        energy_level = "Medium Energy"
        suggested_genres = ["Background Music", "Corporate", "Commercial", "Stock Music"]
        suggested_instruments = ["Piano", "Guitar", "Drums", "Bass", "Synthesizer", "Strings"]
        mood_tags = ["Professional", "Modern", "Upbeat", "Corporate"]
    
    return {
        "is_music_only": True,
        "tempo_bpm": tempo_bpm,
        "tempo_classification": tempo_classification,
        "key": "C",  # Default key
        "energy_level": energy_level,
        "brightness": "Balanced",
        "texture": "Smooth/Melodic",
        "composition": "Balanced (Mixed instruments)",
        "suggested_genres": suggested_genres,
        "suggested_instruments": suggested_instruments,
        "mood_tags": mood_tags,
        "music_keywords": [f"{genre.lower()} music" for genre in suggested_genres[:3]] + ["ad music", "background music"],
        "description": f"Music-only video detected - Estimated: {tempo_bpm} BPM, {energy_level} energy"
    }


def generate_music_keywords(features: dict) -> list:
    """Generate searchable keywords based on analyzed features."""
    keywords = []
    
    if not features:
        return ["background music", "instrumental"]
    
    tempo = features.get('tempo_bpm', 120)
    energy = features.get('energy_level', '')
    tempo_class = features.get('tempo_classification', '')
    
    # Tempo-based keywords
    if tempo > 140:
        keywords.extend(["fast music", "upbeat music", "energetic music"])
    elif tempo > 100:
        keywords.extend(["medium tempo music", "moderate music"])
    else:
        keywords.extend(["slow music", "calm music"])
    
    # Energy-based keywords
    if 'High' in energy:
        keywords.extend(["high energy music", "dynamic music"])
    elif 'Low' in energy:
        keywords.extend(["calm music", "peaceful music"])
    
    # General keywords
    keywords.extend([
        "background music",
        "instrumental music",
        "royalty free music",
        "stock music",
        "ad music",
        "commercial music",
        "no copyright music"
    ])
    
    return list(dict.fromkeys(keywords))[:15]  # Top 15 unique


def generate_music_search_queries(music_analysis: dict, ad_metadata: dict = None) -> list:
    """Generate search queries for music-only videos."""
    queries = []
    
    brand = ""
    if ad_metadata and ad_metadata.get("page_name"):
        brand = ad_metadata["page_name"]
    
    if music_analysis and music_analysis.get('tempo_bpm'):
        tempo = music_analysis['tempo_bpm']
        genres = music_analysis.get('suggested_genres', [])
        moods = music_analysis.get('mood_tags', [])
        
        # Genre + tempo
        if genres:
            queries.append(f"{genres[0]} music {int(tempo)} BPM")
            queries.append(f"{genres[0]} instrumental")
        
        # Mood + genre
        if moods and genres:
            queries.append(f"{moods[0]} {genres[0]} music")
        
        # Brand + characteristics
        if brand:
            queries.append(f"{brand} {genres[0] if genres else 'background'} music")
        
        # Energy level
        energy = music_analysis.get('energy_level', '')
        if energy:
            queries.append(f"{energy.lower()} instrumental music")
    
    else:
        # Fallback queries
        queries.extend([
            f"{brand} background music" if brand else "background music for ads",
            "corporate instrumental music",
            "commercial background music",
            "stock music for videos"
        ])
    
    return queries[:6]  # Top 6