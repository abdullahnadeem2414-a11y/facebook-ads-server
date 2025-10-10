"""
Video Downloader
Downloads videos from YouTube, TikTok, Instagram using yt-dlp
"""

import os
import tempfile
import subprocess
from typing import Optional, List
import shutil

class VideoDownloader:
    def __init__(self):
        self.yt_dlp_path = self._find_yt_dlp()
    
    def _find_yt_dlp(self) -> str:
        """Find yt-dlp executable."""
        
        # Check if yt-dlp is installed
        if shutil.which("yt-dlp"):
            return "yt-dlp"
        
        # Try to install it
        print("📦 yt-dlp not found, installing...")
        try:
            subprocess.check_call(["pip", "install", "yt-dlp"], stdout=subprocess.DEVNULL)
            return "yt-dlp"
        except:
            print("⚠️ Failed to install yt-dlp")
            return None
    
    def download_video(self, url: str, max_duration: int = 180) -> Optional[str]:
        """
        Download video from URL.
        
        Args:
            url: Video URL (YouTube, TikTok, Instagram)
            max_duration: Maximum video duration in seconds (default: 180)
            
        Returns:
            Path to downloaded video file or None if failed
        """
        
        if not self.yt_dlp_path:
            print("❌ yt-dlp not available")
            return None
        
        try:
            # Create temp file
            temp_dir = tempfile.gettempdir()
            output_template = os.path.join(temp_dir, f"candidate_%(id)s.%(ext)s")
            
            # Download with yt-dlp
            cmd = [
                self.yt_dlp_path,
                url,
                "-f", "best[height<=720]",  # Max 720p to save bandwidth
                "--max-filesize", "50M",  # Max 50MB
                "--no-playlist",
                "-o", output_template,
                "--quiet",
                "--no-warnings"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                # Find the downloaded file
                video_id = url.split("=")[-1].split("/")[-1][:11]
                
                # Check for common extensions
                for ext in ['mp4', 'webm', 'mkv']:
                    potential_path = os.path.join(temp_dir, f"candidate_{video_id}.{ext}")
                    if os.path.exists(potential_path):
                        file_size = os.path.getsize(potential_path) / (1024 * 1024)
                        print(f"         ✓ Downloaded ({file_size:.1f}MB)")
                        return potential_path
                
                # Fallback: find any file matching pattern
                import glob
                pattern = os.path.join(temp_dir, f"candidate_*.mp4")
                files = glob.glob(pattern)
                if files:
                    return files[0]
            
            print(f"         ⚠️ Download failed")
            return None
            
        except subprocess.TimeoutExpired:
            print(f"         ⚠️ Download timeout")
            return None
        except Exception as e:
            print(f"         ⚠️ Download error: {e}")
            return None
    
    def download_batch(self, urls: List[str], max_videos: int = 50) -> List[str]:
        """
        Download multiple videos.
        
        Args:
            urls: List of video URLs
            max_videos: Maximum videos to download
            
        Returns:
            List of downloaded video paths
        """
        
        downloaded = []
        
        for i, url in enumerate(urls[:max_videos], 1):
            print(f"   [{i}/{min(len(urls), max_videos)}] Downloading...")
            
            video_path = self.download_video(url)
            if video_path:
                downloaded.append(video_path)
        
        return downloaded


def download_video(url: str) -> Optional[str]:
    """
    Main function to download a video.
    
    Args:
        url: Video URL
        
    Returns:
        Path to downloaded video or None
    """
    
    downloader = VideoDownloader()
    return downloader.download_video(url)
