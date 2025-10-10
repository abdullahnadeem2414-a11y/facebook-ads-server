"""
Video Search API Integration
Searches YouTube, TikTok, and Instagram for candidate videos
"""

import os
import requests
from typing import List, Dict
from dotenv import load_dotenv
import time

load_dotenv()

class VideoSearchAPI:
    def __init__(self):
        self.youtube_api_key = os.getenv("YOUTUBE_API_KEY")
        self.results_per_query = 10  # Get 10 results per query
    
    def search_youtube(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search YouTube for videos using yt-dlp (no API key needed).
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of video dicts with url, title, thumbnail, etc.
        """
        
        try:
            import subprocess
            import json
            
            # Use yt-dlp to search YouTube (no API key required!)
            search_url = f"ytsearch{max_results}:{query}"
            
            cmd = [
                "yt-dlp",
                "--dump-json",
                "--skip-download",
                "--no-warnings",
                "--quiet",
                search_url
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode != 0:
                print(f"      ⚠️ yt-dlp search failed")
                return []
            
            # Parse JSON output (one JSON object per line)
            videos = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        data = json.loads(line)
                        videos.append({
                            "platform": "YouTube",
                            "url": data.get("webpage_url", ""),
                            "video_id": data.get("id", ""),
                            "title": data.get("title", "Unknown"),
                            "description": data.get("description", "")[:200],
                            "thumbnail": data.get("thumbnail", ""),
                            "channel": data.get("uploader", "Unknown"),
                            "duration": data.get("duration", 0),
                            "view_count": data.get("view_count", 0)
                        })
                    except json.JSONDecodeError:
                        continue
            
            return videos
            
        except subprocess.TimeoutExpired:
            print(f"      ⚠️ YouTube search timeout")
            return []
        except Exception as e:
            print(f"      ⚠️ YouTube search error: {e}")
            return []
    
    def search_tiktok(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search TikTok for videos.
        
        Note: TikTok API requires approval. This is a placeholder.
        Alternative: Use TikTok scraping libraries like TikTokApi
        """
        
        print("⚠️ TikTok API integration pending (requires API approval)")
        
        # TODO: Implement TikTok search
        # Options:
        # 1. Official TikTok API (requires approval)
        # 2. TikTokApi library (unofficial)
        # 3. Web scraping (not recommended)
        
        return []
    
    def search_instagram(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Search Instagram for reels.
        
        Note: Instagram API has limitations. This is a placeholder.
        """
        
        print("⚠️ Instagram API integration pending")
        
        # TODO: Implement Instagram search
        # Options:
        # 1. Instagram Graph API (limited)
        # 2. Instaloader library
        
        return []
    
    def search_all_platforms(self, queries: List[str], max_total: int = 50) -> List[Dict]:
        """
        Search all platforms and return combined results.
        
        Args:
            queries: List of search queries
            max_total: Maximum total results across all platforms
            
        Returns:
            Combined list of videos from all platforms
        """
        
        print(f"\n🔎 Searching across platforms with {len(queries)} queries...")
        
        all_videos = []
        videos_per_query = max(1, max_total // len(queries))
        
        for i, query in enumerate(queries, 1):
            print(f"\n   Query {i}/{len(queries)}: '{query}'")
            
            # Search YouTube
            print(f"      🔴 Searching YouTube...")
            youtube_results = self.search_youtube(query, videos_per_query)
            print(f"         Found {len(youtube_results)} videos")
            all_videos.extend(youtube_results)
            
            # Search TikTok (when implemented)
            # tiktok_results = self.search_tiktok(query, videos_per_query // 2)
            # all_videos.extend(tiktok_results)
            
            # Search Instagram (when implemented)
            # instagram_results = self.search_instagram(query, videos_per_query // 2)
            # all_videos.extend(instagram_results)
            
            # Rate limiting
            time.sleep(0.5)
            
            # Stop if we have enough
            if len(all_videos) >= max_total:
                break
        
        # Remove duplicates
        seen_urls = set()
        unique_videos = []
        for video in all_videos:
            if video['url'] not in seen_urls:
                seen_urls.add(video['url'])
                unique_videos.append(video)
        
        print(f"\n✅ Total unique videos found: {len(unique_videos)}")
        
        return unique_videos[:max_total]


def search_candidate_videos(search_queries: List[str], max_candidates: int = 50) -> List[Dict]:
    """
    Main function to search for candidate videos.
    
    Args:
        search_queries: List of search queries
        max_candidates: Maximum videos to return
        
    Returns:
        List of candidate videos
    """
    
    api = VideoSearchAPI()
    return api.search_all_platforms(search_queries, max_candidates)
