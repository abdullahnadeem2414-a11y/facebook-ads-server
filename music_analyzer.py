"""
Advanced Music Analysis using Librosa
Analyzes actual music characteristics: tempo, key, instruments, genre, mood
"""

import numpy as np
import os

def analyze_audio_file(audio_path: str) -> dict:
    """
    Analyze audio file using librosa to extract musical features.
    Returns detailed music characteristics.
    """
    try:
        import librosa
        import soundfile as sf
        
        print(f"🎵 Loading audio file for analysis...")
        
        # Load audio file
        y, sr = librosa.load(audio_path, duration=30)  # Load first 30 seconds
        
        if len(y) == 0:
            return None
            
        print(f"   Sample rate: {sr} Hz, Duration: {len(y)/sr:.2f}s")
        
        # Extract features
        features = {}
        
        # ============================================================
        # 1. TEMPO (BPM) - Speed of music
        # ============================================================
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        features['tempo_bpm'] = float(tempo)
        features['beat_count'] = len(beats)
        
        # Classify tempo
        if tempo < 60:
            features['tempo_classification'] = "Very Slow (Largo)"
        elif tempo < 76:
            features['tempo_classification'] = "Slow (Adagio)"
        elif tempo < 108:
            features['tempo_classification'] = "Moderate (Andante)"
        elif tempo < 120:
            features['tempo_classification'] = "Medium Fast (Moderato)"
        elif tempo < 156:
            features['tempo_classification'] = "Fast (Allegro)"
        else:
            features['tempo_classification'] = "Very Fast (Presto)"
        
        print(f"   ✓ Tempo: {tempo:.1f} BPM ({features['tempo_classification']})")
        
        # ============================================================
        # 2. KEY & SCALE - Musical key detection
        # ============================================================
        try:
            chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
            key_index = np.argmax(np.sum(chroma, axis=1))
            keys = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            features['key'] = keys[key_index]
            print(f"   ✓ Key: {features['key']}")
        except:
            features['key'] = "Unknown"
        
        # ============================================================
        # 3. ENERGY & LOUDNESS
        # ============================================================
        rms = librosa.feature.rms(y=y)[0]
        features['energy_mean'] = float(np.mean(rms))
        features['energy_std'] = float(np.std(rms))
        
        if features['energy_mean'] > 0.1:
            features['energy_level'] = "High Energy"
        elif features['energy_mean'] > 0.05:
            features['energy_level'] = "Medium Energy"
        else:
            features['energy_level'] = "Low Energy"
        
        print(f"   ✓ Energy: {features['energy_level']}")
        
        # ============================================================
        # 4. SPECTRAL FEATURES - Instrument hints
        # ============================================================
        # Spectral centroid (brightness)
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        features['spectral_centroid_mean'] = float(np.mean(spectral_centroids))
        
        # High centroid = bright sounds (cymbals, hi-hats, strings)
        # Low centroid = dark sounds (bass, drums)
        if features['spectral_centroid_mean'] > 3000:
            features['brightness'] = "Bright (High-frequency dominant)"
        elif features['spectral_centroid_mean'] > 1500:
            features['brightness'] = "Balanced"
        else:
            features['brightness'] = "Dark (Low-frequency dominant)"
        
        # Spectral rolloff
        rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        features['spectral_rolloff_mean'] = float(np.mean(rolloff))
        
        # Zero crossing rate (percussive vs melodic)
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        features['zero_crossing_rate'] = float(np.mean(zcr))
        
        if features['zero_crossing_rate'] > 0.1:
            features['texture'] = "Percussive/Noisy"
        else:
            features['texture'] = "Smooth/Melodic"
        
        print(f"   ✓ Brightness: {features['brightness']}")
        print(f"   ✓ Texture: {features['texture']}")
        
        # ============================================================
        # 5. MFCC - Timbre/Instrument characteristics
        # ============================================================
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        features['mfcc_mean'] = [float(x) for x in np.mean(mfccs, axis=1)]
        
        # ============================================================
        # 6. HARMONIC & PERCUSSIVE SEPARATION
        # ============================================================
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        harmonic_energy = np.sum(y_harmonic**2)
        percussive_energy = np.sum(y_percussive**2)
        total_energy = harmonic_energy + percussive_energy
        
        features['harmonic_ratio'] = float(harmonic_energy / total_energy if total_energy > 0 else 0)
        features['percussive_ratio'] = float(percussive_energy / total_energy if total_energy > 0 else 0)
        
        if features['harmonic_ratio'] > 0.7:
            features['composition'] = "Melodic/Harmonic dominant (Piano, Strings, Vocals)"
        elif features['percussive_ratio'] > 0.6:
            features['composition'] = "Rhythmic/Percussive dominant (Drums, Beats)"
        else:
            features['composition'] = "Balanced (Mixed instruments)"
        
        print(f"   ✓ Composition: {features['composition']}")
        
        return features
        
    except Exception as e:
        print(f"   ❌ Error analyzing audio: {e}")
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


def analyze_music_content(transcript: str, video_path: str = None, video_duration: float = None) -> dict:
    """
    Detect if video is music-only and provide REAL music analysis using librosa.
    """
    
    # Check if transcript is just "Music" or very short/empty
    is_music_only = False
    
    if not transcript or len(transcript.strip()) < 10:
        is_music_only = True
    elif transcript.strip().lower() in ['music', 'موسیقی', 'musique']:
        is_music_only = True
    
    if not is_music_only:
        return None
    
    print("🎵 Detected music-only video, performing audio analysis...")
    
    # Analyze audio if video path is provided
    audio_features = None
    if video_path and os.path.exists(video_path):
        audio_features = analyze_audio_file(video_path)
    
    if not audio_features:
        print("   ⚠️ Could not analyze audio, using fallback detection")
        # Fallback to generic analysis
        return get_fallback_music_analysis(video_duration)
    
    # Build comprehensive music analysis from actual features
    music_analysis = {
        "is_music_only": True,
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
    """Fallback analysis when librosa fails."""
    return {
        "is_music_only": True,
        "tempo_bpm": None,
        "tempo_classification": "Unknown",
        "key": "Unknown",
        "energy_level": "Unknown",
        "suggested_genres": ["Background Music", "Corporate", "Commercial", "Stock Music"],
        "suggested_instruments": ["Piano", "Guitar", "Drums", "Bass", "Synthesizer", "Strings"],
        "mood_tags": ["Professional", "Modern", "Upbeat", "Corporate"],
        "music_keywords": ["background music", "corporate music", "ad music", "stock music"],
        "description": "Music-only video detected (analysis unavailable)"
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