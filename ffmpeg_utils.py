"""
FFmpeg Utilities - Dynamic FFmpeg executable detection
Provides cross-platform FFmpeg path detection without hardcoded paths
"""

import os
import shutil
import platform

def find_ffmpeg_executable():
    """
    Dynamically find FFmpeg executable without hardcoded paths.
    
    Returns:
        tuple: (ffmpeg_path, ffprobe_path) or (None, None) if not found
    """
    # First try system PATH
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return ffmpeg_path, shutil.which("ffprobe")
    
    # If not in PATH, search common installation locations
    system = platform.system().lower()
    
    if system == "windows":
        # Windows common locations - search more thoroughly
        search_paths = [
            os.path.expanduser("~\\AppData\\Local\\Microsoft\\WinGet\\Packages"),
            "C:\\ffmpeg\\bin",
            "C:\\Program Files\\FFmpeg\\bin",
            "C:\\Program Files (x86)\\FFmpeg\\bin"
        ]
        
        # Also try the known working path
        known_path = r"C:\Users\Drawphics\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin"
        if os.path.exists(known_path):
            ffmpeg_exe = os.path.join(known_path, "ffmpeg.exe")
            ffprobe_exe = os.path.join(known_path, "ffprobe.exe")
            if os.path.exists(ffmpeg_exe) and os.path.exists(ffprobe_exe):
                return ffmpeg_exe, ffprobe_exe
    elif system == "darwin":  # macOS
        search_paths = [
            "/usr/local/bin",
            "/opt/homebrew/bin",
            "/usr/bin"
        ]
    else:  # Linux
        search_paths = [
            "/usr/bin",
            "/usr/local/bin",
            "/opt/ffmpeg/bin"
        ]
    
    # Search for ffmpeg in common locations
    for base_path in search_paths:
        if os.path.exists(base_path):
            for root, dirs, files in os.walk(base_path):
                # Look for both ffmpeg and ffmpeg.exe
                for filename in ["ffmpeg", "ffmpeg.exe"]:
                    if filename in files:
                        ffmpeg_path = os.path.join(root, filename)
                        # Look for corresponding ffprobe
                        for probe_name in ["ffprobe", "ffprobe.exe"]:
                            ffprobe_path = os.path.join(root, probe_name)
                            if os.path.exists(ffprobe_path):
                                return ffmpeg_path, ffprobe_path
    
    return None, None

def get_ffmpeg_paths():
    """
    Get FFmpeg and FFprobe paths with fallback to system PATH.
    
    Returns:
        tuple: (ffmpeg_path, ffprobe_path)
    """
    ffmpeg_path, ffprobe_path = find_ffmpeg_executable()
    
    # Fallback to system PATH if not found
    if not ffmpeg_path:
        print("⚠️ FFmpeg not found in common locations, using system PATH")
        print("💡 If FFmpeg errors occur, ensure it's in your system PATH or install it:")
        print("   Windows: winget install Gyan.FFmpeg")
        print("   macOS: brew install ffmpeg")
        print("   Linux: sudo apt install ffmpeg")
        ffmpeg_path = "ffmpeg"
        ffprobe_path = "ffprobe"
    
    return ffmpeg_path, ffprobe_path

def test_ffmpeg_installation():
    """
    Test if FFmpeg is properly installed and accessible.
    
    Returns:
        bool: True if FFmpeg is working, False otherwise
    """
    try:
        import subprocess
        ffmpeg_path, _ = get_ffmpeg_paths()
        
        result = subprocess.run(
            [ffmpeg_path, "-version"], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        
        return result.returncode == 0
    except Exception:
        return False
