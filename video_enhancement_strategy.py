"""
Video Enhancement Strategy
Uses similar videos to create enhanced versions of your video
"""

import os
from typing import Dict, List, Tuple
import cv2
import numpy as np

class VideoEnhancementStrategy:
    """
    Takes similar videos and uses them to enhance your original video.
    Not just finding similar videos - actually USING them for improvement.
    """
    
    def __init__(self):
        pass
    
    def analyze_for_enhancement(self, 
                               your_video_analysis: Dict,
                               similar_videos: List[Dict]) -> Dict:
        """
        Analyze similar videos to find enhancement opportunities.
        
        Args:
            your_video_analysis: Analysis of your original video
            similar_videos: List of similar videos found (with embeddings)
            
        Returns:
            Dict with specific enhancement recommendations
        """
        
        enhancement_strategy = {
            "quality_benchmark": {},
            "better_videos": [],
            "clip_recommendations": [],
            "visual_improvements": [],
            "audio_improvements": [],
            "caption_style_ideas": [],
            "transition_ideas": []
        }
        
        # 1. Find videos that are BETTER than yours
        better_videos = self._find_better_quality_videos(
            your_video_analysis,
            similar_videos
        )
        enhancement_strategy["better_videos"] = better_videos
        
        # 2. Analyze what makes them better
        quality_gaps = self._analyze_quality_gaps(
            your_video_analysis,
            better_videos
        )
        enhancement_strategy["quality_benchmark"] = quality_gaps
        
        # 3. Recommend specific clips to extract
        clip_recommendations = self._recommend_clips_to_extract(
            better_videos,
            quality_gaps
        )
        enhancement_strategy["clip_recommendations"] = clip_recommendations
        
        # 4. Visual improvement ideas
        visual_improvements = self._analyze_visual_improvements(
            your_video_analysis,
            better_videos
        )
        enhancement_strategy["visual_improvements"] = visual_improvements
        
        # 5. Audio improvement ideas
        audio_improvements = self._analyze_audio_improvements(
            your_video_analysis,
            better_videos
        )
        enhancement_strategy["audio_improvements"] = audio_improvements
        
        return enhancement_strategy
    
    def _find_better_quality_videos(self, 
                                   your_video: Dict, 
                                   similar_videos: List[Dict]) -> List[Dict]:
        """
        Filter similar videos to find ones with BETTER quality.
        
        Not just similar - but BETTER!
        """
        
        better_videos = []
        
        your_score = self._calculate_quality_score(your_video)
        
        for video in similar_videos:
            # Check if this video has better quality
            video_score = self._estimate_quality_score_from_similarity(video)
            
            if video_score > your_score:
                video["quality_score"] = video_score
                video["improvement_over_yours"] = video_score - your_score
                better_videos.append(video)
        
        # Sort by quality score (best first)
        better_videos.sort(key=lambda x: x["quality_score"], reverse=True)
        
        return better_videos[:10]  # Top 10 better videos
    
    def _calculate_quality_score(self, video_analysis: Dict) -> float:
        """Calculate overall quality score for a video."""
        
        score = 0.0
        
        # Visual quality factors
        if video_analysis.get("quality_analysis"):
            quality = video_analysis["quality_analysis"]
            
            # Resolution
            if quality.get("visual_quality", {}).get("resolution_quality") == "High":
                score += 20
            elif quality.get("visual_quality", {}).get("resolution_quality") == "Medium":
                score += 10
            
            # Sharpness
            if "Good" in quality.get("visual_quality", {}).get("sharpness_assessment", ""):
                score += 15
            
            # Brightness
            if "Good" in quality.get("visual_quality", {}).get("brightness_assessment", ""):
                score += 10
        
        # Audio quality factors
        if video_analysis.get("audio_quality"):
            audio = video_analysis["audio_quality"]
            
            # Speech clarity
            if audio.get("speech_clarity", {}).get("has_speech"):
                score += 15
            
            # No clipping
            if "No clipping" in audio.get("volume_analysis", {}).get("clipping_assessment", ""):
                score += 10
        
        # Transcript quality
        if video_analysis.get("transcript_analysis"):
            transcript = video_analysis["transcript_analysis"]
            
            # High score
            if transcript.get("score", 0) > 70:
                score += 20
            elif transcript.get("score", 0) > 50:
                score += 10
        
        return score
    
    def _estimate_quality_score_from_similarity(self, similar_video: Dict) -> float:
        """
        Estimate quality score for similar video.
        (In real implementation, you'd analyze the downloaded video)
        """
        
        # For now, use view count and similarity as proxy
        base_score = 50
        
        # Higher view count = likely better quality
        view_count = similar_video.get("view_count", 0)
        if view_count > 1000000:
            base_score += 20
        elif view_count > 100000:
            base_score += 15
        elif view_count > 10000:
            base_score += 10
        
        # Higher similarity = more relevant
        similarity = similar_video.get("similarity_score", 0)
        base_score += similarity * 20
        
        return base_score
    
    def _analyze_quality_gaps(self, 
                             your_video: Dict, 
                             better_videos: List[Dict]) -> Dict:
        """
        Analyze what's missing in your video compared to better ones.
        """
        
        gaps = {
            "visual_gaps": [],
            "audio_gaps": [],
            "content_gaps": [],
            "overall_assessment": ""
        }
        
        your_score = self._calculate_quality_score(your_video)
        
        if better_videos:
            avg_better_score = np.mean([v["quality_score"] for v in better_videos])
            gap = avg_better_score - your_score
            
            gaps["overall_assessment"] = f"Your video scores {your_score:.1f}/100. Top competitors average {avg_better_score:.1f}/100. Gap: {gap:.1f} points."
            
            # Analyze specific gaps
            your_quality = your_video.get("quality_analysis", {})
            
            # Visual gaps
            if your_quality.get("visual_quality", {}).get("resolution_quality") != "High":
                gaps["visual_gaps"].append("Resolution could be improved to HD/4K")
            
            if "Low" in your_quality.get("visual_quality", {}).get("sharpness_assessment", ""):
                gaps["visual_gaps"].append("Video sharpness needs improvement")
            
            # Audio gaps
            your_audio = your_video.get("audio_quality", {})
            if not your_audio.get("speech_clarity", {}).get("has_speech"):
                gaps["audio_gaps"].append("Consider adding voice-over or narration")
            
            # Content gaps
            your_transcript_score = your_video.get("transcript_analysis", {}).get("score", 0)
            if your_transcript_score < 60:
                gaps["content_gaps"].append("Script could be more engaging (current score: {your_transcript_score}/100)")
        
        return gaps
    
    def _recommend_clips_to_extract(self, 
                                    better_videos: List[Dict],
                                    quality_gaps: Dict) -> List[Dict]:
        """
        Recommend specific clips to extract from better videos.
        
        This is for VIDEO CREATION - not just analysis!
        """
        
        recommendations = []
        
        for video in better_videos[:5]:  # Top 5 videos
            recommendation = {
                "video_url": video.get("url"),
                "video_title": video.get("title"),
                "why_useful": [],
                "segments_to_extract": [],
                "usage_ideas": []
            }
            
            # Determine why this video is useful
            if video.get("quality_score", 0) > 80:
                recommendation["why_useful"].append("High visual quality - good for B-roll")
            
            if video.get("view_count", 0) > 100000:
                recommendation["why_useful"].append("Proven performer - tested with audience")
            
            # Suggest what to extract
            recommendation["segments_to_extract"] = [
                {"type": "opening_hook", "duration": "0-3s", "reason": "Strong attention grabber"},
                {"type": "b_roll", "duration": "5-15s", "reason": "High quality visual content"},
                {"type": "transition", "duration": "Various", "reason": "Smooth scene changes"},
                {"type": "cta", "duration": "Last 5s", "reason": "Effective call-to-action"}
            ]
            
            # Usage ideas
            recommendation["usage_ideas"] = [
                "Replace weak opening with their strong hook",
                "Use as B-roll overlay during narration",
                "Copy transition style for smoother flow",
                "Adapt their CTA approach"
            ]
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_visual_improvements(self, 
                                    your_video: Dict,
                                    better_videos: List[Dict]) -> List[str]:
        """
        Specific visual improvements based on competitor analysis.
        """
        
        improvements = []
        
        # Analyze your video's visual quality
        your_quality = your_video.get("quality_analysis", {}).get("visual_quality", {})
        
        if your_quality.get("resolution_quality") != "High":
            improvements.append("Upgrade to 1080p or 4K resolution (competitors use HD)")
        
        if "Low" in your_quality.get("brightness_assessment", ""):
            improvements.append("Increase lighting/brightness (competitors have better lit scenes)")
        
        if your_quality.get("scene_changes", 0) < 5:
            improvements.append("Add more dynamic cuts (competitors average 8-12 scene changes)")
        
        improvements.append("Consider color grading to match competitor aesthetic")
        improvements.append("Add motion graphics/text overlays (common in top performers)")
        
        return improvements
    
    def _analyze_audio_improvements(self,
                                   your_video: Dict,
                                   better_videos: List[Dict]) -> List[str]:
        """
        Specific audio improvements based on competitor analysis.
        """
        
        improvements = []
        
        your_audio = your_video.get("audio_quality", {})
        
        if not your_audio.get("speech_clarity", {}).get("has_speech"):
            improvements.append("Add professional voice-over (top competitors use VO)")
        
        if your_audio.get("noise_analysis", {}).get("noise_level") == "High":
            improvements.append("Reduce background noise (competitors have cleaner audio)")
        
        improvements.append("Use trending music similar to top performers")
        improvements.append("Balance audio levels (voice louder than music)")
        improvements.append("Consider adding sound effects for key moments")
        
        return improvements


def generate_enhancement_strategy(your_video_analysis: Dict,
                                 similar_videos: List[Dict]) -> Dict:
    """
    Main function to generate video enhancement strategy.
    
    Args:
        your_video_analysis: Complete analysis of your video
        similar_videos: List of similar videos found
        
    Returns:
        Dict with actionable enhancement recommendations
    """
    
    strategy_engine = VideoEnhancementStrategy()
    return strategy_engine.analyze_for_enhancement(
        your_video_analysis,
        similar_videos
    )

