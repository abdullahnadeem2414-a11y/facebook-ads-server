"""
Audio Quality Analyzer for Video Ads
Analyzes speech clarity, background noise, volume consistency, and music fit
"""

import numpy as np
import os

try:
    import librosa
    import soundfile as sf
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

def analyze_audio_quality(video_path: str, transcript: str = "", music_analysis: dict = None) -> dict:
    """Comprehensive audio quality analysis."""
    if not LIBROSA_AVAILABLE:
        print("⚠️ Librosa not available for audio analysis")
        return {
            "error": "Audio analysis requires librosa library",
            "install_command": "pip install librosa soundfile"
        }
    
    try:
        print("🔊 Analyzing audio quality...")
        
        # Load audio from video
        y, sr = librosa.load(video_path, duration=60)  # First 60 seconds
        
        if len(y) == 0:
            return {"error": "No audio found in video"}
        
        analysis = {
            "audio_present": True,
            "sample_rate": sr,
            "duration_seconds": len(y) / sr,
            "speech_clarity": analyze_speech_clarity(y, sr, transcript),
            "volume_analysis": analyze_volume(y, sr),
            "noise_analysis": analyze_noise(y, sr),
            "music_audio_fit": analyze_music_fit(y, sr, music_analysis),
            "audio_sync": "Visual sync analysis requires video frames (manual check recommended)",
            "flaws": [],
            "suggestions": []
        }
        
        # Generate flaws and suggestions
        analysis["flaws"], analysis["suggestions"] = generate_audio_flaws_and_suggestions(analysis, transcript, music_analysis)
        
        return analysis
        
    except Exception as e:
        print(f"❌ Error analyzing audio: {e}")
        return {"error": str(e)}


def analyze_speech_clarity(y: np.ndarray, sr: int, transcript: str) -> dict:
    """Analyze speech clarity and intelligibility."""
    
    # Calculate RMS energy (volume)
    rms = librosa.feature.rms(y=y)[0]
    avg_rms = float(np.mean(rms))
    
    # Calculate zero-crossing rate (voice characteristic)
    zcr = librosa.feature.zero_crossing_rate(y)[0]
    avg_zcr = float(np.mean(zcr))
    
    # Spectral analysis for voice frequency range (80-300 Hz fundamental)
    spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    avg_centroid = float(np.mean(spectral_centroids))
    
    # Determine if speech is present and clear
    has_speech = len(transcript) > 10 and "no speech detected" not in transcript.lower()
    
    if has_speech:
        if avg_rms < 0.02:
            clarity_assessment = "Very Low Volume (Speech barely audible)"
        elif avg_rms < 0.05:
            clarity_assessment = "Low Volume (May be hard to hear)"
        elif avg_rms > 0.2:
            clarity_assessment = "Very Loud (May be distorted)"
        else:
            clarity_assessment = "Good Volume Level"
        
        # Voice clarity based on spectral centroid
        if 1000 < avg_centroid < 3000:
            voice_clarity = "Clear voice frequency range"
        else:
            voice_clarity = "Voice may be muffled or distorted"
    else:
        clarity_assessment = "No Speech Detected"
        voice_clarity = "N/A"
    
    return {
        "has_speech": has_speech,
        "average_volume": avg_rms,
        "clarity_assessment": clarity_assessment,
        "voice_clarity": voice_clarity,
        "spectral_centroid": avg_centroid
    }


def analyze_volume(y: np.ndarray, sr: int) -> dict:
    """Analyze volume consistency and dynamics."""
    
    # Calculate RMS over time
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
    
    avg_volume = float(np.mean(rms))
    volume_std = float(np.std(rms))
    max_volume = float(np.max(rms))
    min_volume = float(np.min(rms))
    
    # Assess consistency
    if volume_std < 0.02:
        consistency = "Very Consistent (May sound flat)"
    elif volume_std < 0.05:
        consistency = "Good Consistency"
    else:
        consistency = "Inconsistent Volume (Jumps between loud and quiet)"
    
    # Check for clipping (distortion)
    clipping_threshold = 0.95
    clipping_samples = np.sum(np.abs(y) > clipping_threshold)
    clipping_percentage = (clipping_samples / len(y)) * 100
    
    if clipping_percentage > 1:
        clipping_assessment = "Severe Audio Clipping (Distorted)"
    elif clipping_percentage > 0.1:
        clipping_assessment = "Some Audio Clipping Detected"
    else:
        clipping_assessment = "No Clipping (Clean Audio)"
    
    return {
        "average_volume": avg_volume,
        "volume_consistency": consistency,
        "volume_range": {
            "min": min_volume,
            "max": max_volume,
            "std": volume_std
        },
        "clipping_percentage": float(clipping_percentage),
        "clipping_assessment": clipping_assessment
    }


def analyze_noise(y: np.ndarray, sr: int) -> dict:
    """Detect background noise and audio quality issues."""
    
    # Separate harmonic and percussive components
    y_harmonic, y_percussive = librosa.effects.hpss(y)
    
    # Calculate signal-to-noise ratio approximation
    signal_power = np.sum(y_harmonic**2)
    noise_power = np.sum(y_percussive**2)
    
    if signal_power + noise_power > 0:
        snr_ratio = signal_power / (signal_power + noise_power)
    else:
        snr_ratio = 0
    
    # Spectral flatness (noise indicator)
    spectral_flatness = librosa.feature.spectral_flatness(y=y)[0]
    avg_flatness = float(np.mean(spectral_flatness))
    
    # High flatness = more noise-like
    if avg_flatness > 0.5:
        noise_level = "High Background Noise (Hissing/Static)"
    elif avg_flatness > 0.3:
        noise_level = "Moderate Background Noise"
    else:
        noise_level = "Low Background Noise (Clean)"
    
    # Signal quality
    if snr_ratio > 0.8:
        signal_quality = "Excellent (Clean audio)"
    elif snr_ratio > 0.6:
        signal_quality = "Good"
    elif snr_ratio > 0.4:
        signal_quality = "Fair (Some noise present)"
    else:
        signal_quality = "Poor (High noise levels)"
    
    return {
        "noise_level": noise_level,
        "signal_quality": signal_quality,
        "snr_ratio": float(snr_ratio),
        "spectral_flatness": avg_flatness
    }


def analyze_music_fit(y: np.ndarray, sr: int, music_analysis: dict) -> dict:
    """Analyze how well music fits the ad."""
    
    if not music_analysis or not music_analysis.get("is_music_only"):
        # Mixed audio (speech + music)
        # Separate harmonic (music/voice) and percussive (beats)
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        music_presence = float(np.sum(y_harmonic**2) / (np.sum(y**2) + 1e-6))
        
        if music_presence > 0.7:
            music_fit = "Music dominates (may overpower voice)"
        elif music_presence > 0.3:
            music_fit = "Balanced music and voice"
        else:
            music_fit = "Minimal background music"
        
        return {
            "music_presence": music_presence,
            "music_fit_assessment": music_fit,
            "recommendation": "Ensure music doesn't overpower speech (voice should be 2-3x louder than music)"
        }
    
    # Music-only video
    if music_analysis:
        tempo = music_analysis.get("tempo_bpm")
        genres = music_analysis.get("suggested_genres", [])
        mood = music_analysis.get("mood_tags", [])
        
        # Assess tempo fit for ad length
        duration = len(y) / sr
        
        if tempo and duration:
            if duration < 15 and tempo > 120:
                tempo_fit = "Fast tempo matches short ad (Good)"
            elif duration > 30 and tempo < 90:
                tempo_fit = "Slow tempo may feel too long"
            else:
                tempo_fit = "Tempo fits ad duration"
        else:
            tempo_fit = "Unknown"
        
        return {
            "music_only": True,
            "tempo_fit": tempo_fit,
            "detected_genre": ", ".join(genres[:2]) if genres else "Unknown",
            "detected_mood": ", ".join(mood[:2]) if mood else "Unknown",
            "recommendation": "Ensure music genre matches brand identity"
        }
    
    return {"error": "Unable to analyze music fit"}


def generate_audio_flaws_and_suggestions(analysis: dict, transcript: str, music_analysis: dict) -> tuple:
    """Generate audio-specific flaws and improvement suggestions."""
    flaws = []
    suggestions = []
    
    # Speech Clarity Issues
    speech = analysis.get("speech_clarity", {})
    if speech.get("has_speech"):
        if "Very Low Volume" in speech.get("clarity_assessment", ""):
            flaws.append("❌ Speech volume too low (hard to hear)")
            suggestions.append("✅ Increase voice volume or use audio normalization")
        
        if "Very Loud" in speech.get("clarity_assessment", ""):
            flaws.append("❌ Speech too loud (may distort)")
            suggestions.append("✅ Reduce voice volume to prevent distortion")
        
        if "muffled" in speech.get("voice_clarity", "").lower():
            flaws.append("❌ Muffled voice (unclear speech)")
            suggestions.append("✅ Use better microphone, reduce background noise, apply EQ to boost mid frequencies")
    
    # Volume Consistency Issues
    volume = analysis.get("volume_analysis", {})
    if "Inconsistent" in volume.get("volume_consistency", ""):
        flaws.append("❌ Inconsistent volume levels throughout video")
        suggestions.append("✅ Apply audio compression/limiting to even out volume")
    
    if "Clipping" in volume.get("clipping_assessment", "") and "No Clipping" not in volume.get("clipping_assessment", ""):
        flaws.append("❌ Audio clipping detected (distorted sound)")
        suggestions.append("✅ Reduce overall volume and re-export to prevent clipping")
    
    # Noise Issues
    noise = analysis.get("noise_analysis", {})
    if "High Background Noise" in noise.get("noise_level", ""):
        flaws.append("❌ High background noise (hissing/static)")
        suggestions.append("✅ Use noise reduction filter or record in quieter environment")
    
    if "Poor" in noise.get("signal_quality", ""):
        flaws.append("❌ Poor audio signal quality")
        suggestions.append("✅ Re-record with better microphone or apply audio restoration")
    
    # Music Fit Issues
    music_fit = analysis.get("music_audio_fit", {})
    if "overpower" in music_fit.get("music_fit_assessment", "").lower():
        flaws.append("❌ Background music too loud (overpowers voice)")
        suggestions.append("✅ Lower music volume to 20-30% of voice level")
    
    if music_fit.get("tempo_fit") == "Slow tempo may feel too long":
        flaws.append("⚠️ Slow music tempo for ad length")
        suggestions.append("✅ Consider using faster-paced music for short ads")
    
    return flaws, suggestions
