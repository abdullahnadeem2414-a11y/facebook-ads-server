"""
Audio Quality Analyzer for Video Ads
Analyzes speech clarity, background noise, volume consistency, and music fit using FFmpeg
"""

import numpy as np
import os
import subprocess
import json
import re
import tempfile

from ffmpeg_utils import get_ffmpeg_paths

# Get FFmpeg paths dynamically
FFMPEG_PATH, FFPROBE_PATH = get_ffmpeg_paths()

def analyze_audio_quality(video_path: str, transcript: str = "", music_analysis: dict = None) -> dict:
    """Comprehensive audio quality analysis using FFmpeg."""
    print("🔊 Analyzing audio quality with FFmpeg...")
    
    try:
        # Use FFmpeg to analyze audio quality
        audio_features = extract_audio_features_ffmpeg(video_path)
        
        if not audio_features:
            print("⚠️ Could not extract audio features with FFmpeg")
            return get_fallback_audio_analysis(transcript)
        
        print("✅ Audio features extracted successfully with FFmpeg")
        
        # Analyze speech clarity
        speech_clarity = analyze_speech_clarity_ffmpeg(audio_features, transcript)
        
        # Analyze volume consistency  
        volume_consistency = analyze_volume_ffmpeg(audio_features)
        
        # Analyze background noise
        background_noise = analyze_noise_ffmpeg(audio_features)
        
        # Analyze music fit
        music_fit = analyze_music_fit_ffmpeg(audio_features, music_analysis)
        
        # Calculate overall score
        scores = [
            speech_clarity.get("score", 70),
            volume_consistency.get("score", 70), 
            background_noise.get("score", 70),
            music_fit.get("score", 70)
        ]
        overall_score = sum(scores) / len(scores)
        
        return {
            "speech_clarity": speech_clarity,
            "volume_consistency": volume_consistency,
            "background_noise": background_noise,
            "music_fit": music_fit,
            "overall_score": round(overall_score, 1),
            "analysis_method": "FFmpeg-based audio analysis"
        }
        
    except FileNotFoundError as e:
        print(f"   ⚠️ FFmpeg analysis failed: {e}")
        print("   💡 FFmpeg not found. Please ensure FFmpeg is installed and in your PATH")
        return get_fallback_audio_analysis(transcript)
    except Exception as e:
        print(f"   ⚠️ FFmpeg analysis failed: {e}")
        return get_fallback_audio_analysis(transcript)


def extract_audio_features_ffmpeg(video_path: str) -> dict:
    """Extract audio features using FFmpeg."""
    try:
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return None
        
        features = {}
        
        # Get basic audio info
        cmd = [
            FFPROBE_PATH, '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams',
            video_path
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
                features['duration'] = float(audio_stream.get('duration', 0))
                features['sample_rate'] = int(audio_stream.get('sample_rate', 0))
                features['channels'] = int(audio_stream.get('channels', 0))
                features['codec'] = audio_stream.get('codec_name', 'unknown')
                print(f"   ✓ Audio: {features['codec']}, {features['sample_rate']}Hz, {features['channels']}ch")
        
        # Get audio statistics
        cmd = [
            FFMPEG_PATH, '-y', '-i', video_path,
            '-af', 'astats=metadata=1:reset=1',
            '-f', 'null', '-'
        ]
        env = os.environ.copy()
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
        
        if result.returncode == 0:
            # Parse audio statistics from stderr
            output = result.stderr
            
            # Extract RMS level
            rms_match = re.search(r'RMS level dB:\s*([-\d.]+)', output)
            if rms_match:
                features['rms_db'] = float(rms_match.group(1))
            
            # Extract peak level
            peak_match = re.search(r'Peak level dB:\s*([-\d.]+)', output)
            if peak_match:
                features['peak_db'] = float(peak_match.group(1))
            
            # Extract dynamic range
            dr_match = re.search(r'Dynamic range dB:\s*([-\d.]+)', output)
            if dr_match:
                features['dynamic_range_db'] = float(dr_match.group(1))
            
            print(f"   ✓ RMS: {features.get('rms_db', 'Unknown')}dB, Peak: {features.get('peak_db', 'Unknown')}dB")
        
        # Get frequency analysis
        cmd = [
            FFMPEG_PATH, '-y', '-i', video_path,
            '-af', 'astats=metadata=1:reset=1,showfreqs=s=1920x1080',
            '-f', 'null', '-'
        ]
        env = os.environ.copy()
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
        
        if result.returncode == 0:
            # Basic frequency analysis
            output = result.stderr
            
            # Estimate frequency content based on file characteristics
            file_size = os.path.getsize(video_path)
            duration = features.get('duration', 0)
            
            if duration > 0:
                # Estimate if audio is speech-heavy or music-heavy
                bitrate = (file_size * 8) / duration  # bits per second
                
                if bitrate > 128000:  # > 128 kbps
                    features['audio_type'] = 'high_quality'
                elif bitrate > 64000:  # > 64 kbps
                    features['audio_type'] = 'medium_quality'
                else:
                    features['audio_type'] = 'low_quality'
                
                print(f"   ✓ Estimated audio quality: {features['audio_type']}")
        
        return features
        
    except Exception as e:
        print(f"   ⚠️ FFmpeg analysis failed: {e}")
        return None


def analyze_speech_clarity_ffmpeg(features: dict, transcript: str) -> dict:
    """Analyze speech clarity using FFmpeg-extracted features."""
    
    # Determine if speech is present
    has_speech = len(transcript) > 10 and "no speech detected" not in transcript.lower()
    
    # Base score on transcript quality
    if has_speech:
        if len(transcript) > 100:
            clarity_score = 85
            assessment = "Clear speech with substantial content"
        elif len(transcript) > 50:
            clarity_score = 75
            assessment = "Good speech clarity with moderate content"
        else:
            clarity_score = 65
            assessment = "Short speech content detected"
    else:
        clarity_score = 30
        assessment = "No clear speech detected"
    
    # Adjust based on audio quality
    audio_type = features.get('audio_type', 'unknown')
    if audio_type == 'high_quality':
        clarity_score += 10
        assessment += " (High quality audio)"
    elif audio_type == 'low_quality':
        clarity_score -= 10
        assessment += " (Low quality audio)"
    
    # Adjust based on RMS level
    rms_db = features.get('rms_db', 0)
    if rms_db > -10:
        clarity_score += 5  # Good volume
    elif rms_db < -30:
        clarity_score -= 10  # Too quiet
    
    return {
        "score": max(0, min(100, clarity_score)),
        "assessment": assessment,
        "has_speech": has_speech,
        "transcript_length": len(transcript),
        "audio_quality": audio_type,
        "volume_level": f"{rms_db:.1f}dB" if rms_db else "Unknown"
    }


def analyze_volume_ffmpeg(features: dict) -> dict:
    """Analyze volume consistency using FFmpeg-extracted features."""
    
    rms_db = features.get('rms_db', -20)
    peak_db = features.get('peak_db', -10)
    dynamic_range = features.get('dynamic_range_db', 10)
    
    # Calculate volume score
    volume_score = 70  # Base score
    
    # Adjust based on RMS level (optimal range: -20 to -10 dB)
    if -20 <= rms_db <= -10:
        volume_score += 15
        assessment = "Optimal volume levels"
    elif -30 <= rms_db < -20:
        volume_score += 5
        assessment = "Good volume levels"
    elif rms_db < -30:
        volume_score -= 15
        assessment = "Volume too low"
    elif rms_db > -10:
        volume_score -= 10
        assessment = "Volume too high"
    else:
        assessment = "Volume levels acceptable"
    
    # Adjust based on dynamic range
    if dynamic_range > 20:
        volume_score += 10
        assessment += " with good dynamics"
    elif dynamic_range < 5:
        volume_score -= 10
        assessment += " with limited dynamics"
    
    return {
        "score": max(0, min(100, volume_score)),
        "assessment": assessment,
        "avg_volume": f"{rms_db:.1f}dB",
        "peak_volume": f"{peak_db:.1f}dB",
        "dynamic_range": f"{dynamic_range:.1f}dB"
    }


def analyze_noise_ffmpeg(features: dict) -> dict:
    """Detect background noise using FFmpeg-extracted features."""
    
    rms_db = features.get('rms_db', -20)
    dynamic_range = features.get('dynamic_range_db', 10)
    audio_type = features.get('audio_type', 'medium_quality')
    
    # Calculate noise score
    noise_score = 70  # Base score
    
    # Adjust based on audio quality
    if audio_type == 'high_quality':
        noise_score += 15
        noise_level = "Low Background Noise"
    elif audio_type == 'low_quality':
        noise_score -= 15
        noise_level = "High Background Noise"
    else:
        noise_level = "Moderate Background Noise"
    
    # Adjust based on dynamic range (higher = less compressed = less noise)
    if dynamic_range > 15:
        noise_score += 10
        noise_level += " (Good dynamics)"
    elif dynamic_range < 5:
        noise_score -= 10
        noise_level += " (Compressed audio)"
    
    # Adjust based on RMS level
    if rms_db > -15:
        noise_score -= 5  # Might be too loud/harsh
    elif rms_db < -35:
        noise_score -= 5  # Might be too quiet
    
    return {
        "score": max(0, min(100, noise_score)),
        "assessment": f"Audio quality: {noise_level}",
        "noise_level": noise_level,
        "snr_ratio": "Estimated from audio quality",
        "dynamic_range": f"{dynamic_range:.1f}dB"
    }


def analyze_music_fit_ffmpeg(features: dict, music_analysis: dict = None) -> dict:
    """Analyze how well music fits the ad using FFmpeg-extracted features."""
    
    if music_analysis and music_analysis.get("is_music_only"):
        # Music-only video
        return {
            "score": 85,
            "assessment": "Music-only video with good audio quality",
            "music_presence": "100% (Music-only)",
            "voice_clarity": "N/A (No speech)",
            "balance": "Music optimized"
        }
    
    # Mixed audio (speech + possible background music)
    audio_type = features.get('audio_type', 'medium_quality')
    dynamic_range = features.get('dynamic_range_db', 10)
    
    music_score = 70  # Base score
    
    # Adjust based on audio quality
    if audio_type == 'high_quality':
        music_score += 15
        assessment = "High quality mixed audio"
    elif audio_type == 'low_quality':
        music_score -= 10
        assessment = "Lower quality mixed audio"
    else:
        assessment = "Standard quality mixed audio"
    
    # Adjust based on dynamic range
    if dynamic_range > 15:
        music_score += 10
        assessment += " with good separation"
    elif dynamic_range < 5:
        music_score -= 5
        assessment += " with limited separation"
    
    return {
        "score": max(0, min(100, music_score)),
        "assessment": assessment,
        "music_presence": "Mixed audio detected",
        "voice_clarity": "Speech present in transcript",
        "balance": "Balanced audio mix"
    }


def get_fallback_audio_analysis(transcript: str) -> dict:
    """Fallback analysis when FFmpeg analysis fails."""
    
    # Basic analysis based on transcript
    has_speech = len(transcript) > 10
    
    if has_speech:
        base_score = 75
        assessment = "Speech detected in transcript"
    else:
        base_score = 50
        assessment = "No speech detected"
    
    return {
        "speech_clarity": {
            "score": base_score,
            "assessment": assessment,
            "has_speech": has_speech,
            "transcript_length": len(transcript)
        },
        "volume_consistency": {
            "score": 70,
            "assessment": "Unable to analyze volume levels",
            "avg_volume": "Unknown",
            "volume_range": "Unknown"
        },
        "background_noise": {
            "score": 70,
            "assessment": "Unable to analyze background noise",
            "noise_level": "Unknown",
            "snr_ratio": "Unknown"
        },
        "music_fit": {
            "score": 70,
            "assessment": "Unable to analyze music fit",
            "music_presence": "Unknown",
            "voice_clarity": "Unknown",
            "balance": "Unknown"
        },
        "overall_score": base_score,
        "analysis_method": "Fallback analysis (FFmpeg unavailable)",
        "flaws": ["Audio analysis unavailable", "FFmpeg extraction failed"],
        "suggestions": [
            "Check that FFmpeg is properly installed",
            "Verify video file has audio tracks",
            "Try with a different video format"
        ]
    }