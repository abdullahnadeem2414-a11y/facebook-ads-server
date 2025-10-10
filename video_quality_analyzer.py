"""
Comprehensive Video Quality Analyzer for Facebook Ads
Analyzes visual quality, audio quality, marketing effectiveness, and platform fit
"""

import cv2
import numpy as np
from collections import Counter
import os

class VideoQualityAnalyzer:
    """Analyzes video quality across multiple dimensions."""
    
    def __init__(self, video_path: str):
        self.video_path = video_path
        self.cap = None
        self.fps = 0
        self.frame_count = 0
        self.width = 0
        self.height = 0
        self.duration = 0
        
    def analyze_complete_video(self) -> dict:
        """Run complete video quality analysis."""
        try:
            self.cap = cv2.VideoCapture(self.video_path)
            
            if not self.cap.isOpened():
                return {"error": "Could not open video file"}
            
            # Get video properties
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.duration = self.frame_count / self.fps if self.fps > 0 else 0
            
            print(f"🎬 Analyzing video: {self.width}x{self.height} @ {self.fps:.1f}fps, {self.duration:.1f}s")
            
            analysis = {
                "visual_quality": self.analyze_visual_quality(),
                "visual_consistency": self.analyze_visual_consistency(),
                "technical_quality": self.analyze_technical_quality(),
                "platform_fit": self.analyze_platform_fit(),
                "engagement_potential": self.analyze_engagement_potential(),
                "flaws_detected": [],
                "improvement_suggestions": []
            }
            
            # Generate flaws and suggestions
            analysis["flaws_detected"], analysis["improvement_suggestions"] = self.generate_flaws_and_suggestions(analysis)
            
            self.cap.release()
            return analysis
            
        except Exception as e:
            print(f"❌ Error analyzing video: {e}")
            return {"error": str(e)}
    
    def analyze_visual_quality(self) -> dict:
        """Analyze visual quality metrics."""
        print("   Analyzing visual quality...")
        
        # Sample frames for analysis (every 1 second)
        sample_interval = int(self.fps) if self.fps > 0 else 30
        frames_to_analyze = min(10, int(self.frame_count / sample_interval))
        
        brightness_values = []
        contrast_values = []
        sharpness_values = []
        color_balance_values = []
        
        for i in range(frames_to_analyze):
            frame_number = i * sample_interval
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = self.cap.read()
            
            if not ret:
                break
            
            # Convert to grayscale for analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Brightness (mean pixel value)
            brightness = np.mean(gray)
            brightness_values.append(brightness)
            
            # Contrast (standard deviation)
            contrast = np.std(gray)
            contrast_values.append(contrast)
            
            # Sharpness (Laplacian variance)
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            sharpness = laplacian.var()
            sharpness_values.append(sharpness)
            
            # Color balance (RGB channel analysis)
            b, g, r = cv2.split(frame)
            color_balance = {
                'red': float(np.mean(r)),
                'green': float(np.mean(g)),
                'blue': float(np.mean(b))
            }
            color_balance_values.append(color_balance)
        
        # Calculate averages
        avg_brightness = np.mean(brightness_values)
        avg_contrast = np.mean(contrast_values)
        avg_sharpness = np.mean(sharpness_values)
        
        # Determine resolution quality
        resolution = f"{self.width}x{self.height}"
        if self.height >= 2160:
            resolution_quality = "4K (Excellent)"
        elif self.height >= 1080:
            resolution_quality = "1080p (Full HD - Very Good)"
        elif self.height >= 720:
            resolution_quality = "720p (HD - Good)"
        elif self.height >= 480:
            resolution_quality = "480p (SD - Acceptable)"
        else:
            resolution_quality = "Low Resolution (Poor)"
        
        # Assess brightness
        if avg_brightness < 80:
            brightness_assessment = "Too Dark"
        elif avg_brightness > 180:
            brightness_assessment = "Overexposed"
        else:
            brightness_assessment = "Good"
        
        # Assess contrast
        if avg_contrast < 30:
            contrast_assessment = "Low Contrast (Flat)"
        elif avg_contrast > 70:
            contrast_assessment = "High Contrast (Good)"
        else:
            contrast_assessment = "Medium Contrast (Acceptable)"
        
        # Assess sharpness
        if avg_sharpness < 100:
            sharpness_assessment = "Blurry"
        elif avg_sharpness < 500:
            sharpness_assessment = "Soft"
        else:
            sharpness_assessment = "Sharp"
        
        # Assess frame rate
        if self.fps >= 50:
            fps_assessment = "High FPS (Smooth, 50-60fps)"
        elif self.fps >= 25:
            fps_assessment = "Standard FPS (25-30fps)"
        else:
            fps_assessment = "Low FPS (Choppy, <25fps)"
        
        return {
            "resolution": resolution,
            "resolution_quality": resolution_quality,
            "brightness": float(avg_brightness),
            "brightness_assessment": brightness_assessment,
            "contrast": float(avg_contrast),
            "contrast_assessment": contrast_assessment,
            "sharpness": float(avg_sharpness),
            "sharpness_assessment": sharpness_assessment,
            "fps": float(self.fps),
            "fps_assessment": fps_assessment,
            "duration_seconds": float(self.duration)
        }
    
    def analyze_visual_consistency(self) -> dict:
        """Analyze visual consistency across frames."""
        print("   Analyzing visual consistency...")
        
        # Sample frames
        sample_interval = int(self.fps * 2) if self.fps > 0 else 60  # Every 2 seconds
        frames_analyzed = 0
        
        scene_changes = []
        color_consistency = []
        previous_frame = None
        
        for frame_number in range(0, self.frame_count, sample_interval):
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = self.cap.read()
            
            if not ret:
                break
            
            frames_analyzed += 1
            
            if previous_frame is not None:
                # Detect scene changes (frame difference)
                diff = cv2.absdiff(frame, previous_frame)
                scene_change_score = np.mean(diff)
                scene_changes.append(scene_change_score)
                
                # Color consistency
                prev_mean_color = np.mean(previous_frame, axis=(0, 1))
                curr_mean_color = np.mean(frame, axis=(0, 1))
                color_diff = np.linalg.norm(curr_mean_color - prev_mean_color)
                color_consistency.append(color_diff)
            
            previous_frame = frame.copy()
        
        # Assess scene changes
        if scene_changes:
            avg_scene_change = np.mean(scene_changes)
            if avg_scene_change > 50:
                scene_assessment = "Many abrupt cuts"
            elif avg_scene_change > 20:
                scene_assessment = "Moderate transitions"
            else:
                scene_assessment = "Smooth transitions"
            
            # Count significant scene changes
            significant_cuts = sum(1 for x in scene_changes if x > 40)
        else:
            scene_assessment = "No scene changes detected"
            significant_cuts = 0
        
        # Assess color consistency
        if color_consistency:
            avg_color_diff = np.mean(color_consistency)
            if avg_color_diff > 30:
                color_assessment = "Inconsistent color grading"
            elif avg_color_diff > 15:
                color_assessment = "Slight color variations"
            else:
                color_assessment = "Consistent color grading"
        else:
            color_assessment = "Unknown"
        
        return {
            "scene_changes": significant_cuts,
            "scene_assessment": scene_assessment,
            "color_consistency": color_assessment,
            "frames_analyzed": frames_analyzed
        }
    
    def analyze_technical_quality(self) -> dict:
        """Analyze technical aspects."""
        print("   Analyzing technical quality...")
        
        # File size
        file_size_mb = os.path.getsize(self.video_path) / (1024 * 1024)
        
        # Bitrate estimation
        if self.duration > 0:
            bitrate_mbps = (file_size_mb * 8) / self.duration
        else:
            bitrate_mbps = 0
        
        # Compression quality assessment
        if bitrate_mbps > 10:
            compression_quality = "High Quality (Minimal compression)"
        elif bitrate_mbps > 5:
            compression_quality = "Good Quality"
        elif bitrate_mbps > 2:
            compression_quality = "Medium Quality (Visible compression)"
        else:
            compression_quality = "Low Quality (Heavy compression artifacts)"
        
        # Assess file size for platform
        if file_size_mb > 100:
            size_assessment = "Too large (may cause slow loading)"
        elif file_size_mb > 50:
            size_assessment = "Large file (consider compression)"
        elif file_size_mb > 10:
            size_assessment = "Good file size"
        else:
            size_assessment = "Optimized file size"
        
        return {
            "file_size_mb": float(file_size_mb),
            "bitrate_mbps": float(bitrate_mbps),
            "compression_quality": compression_quality,
            "file_size_assessment": size_assessment
        }
    
    def analyze_platform_fit(self) -> dict:
        """Analyze suitability for different platforms."""
        print("   Analyzing platform fit...")
        
        # Aspect ratio
        aspect_ratio = self.width / self.height if self.height > 0 else 0
        
        # Determine best platforms
        platform_recommendations = []
        aspect_ratio_name = ""
        
        if 0.55 <= aspect_ratio <= 0.58:  # 9:16
            aspect_ratio_name = "9:16 (Vertical)"
            platform_recommendations = ["TikTok", "Instagram Reels", "YouTube Shorts", "Facebook Reels"]
        elif 0.95 <= aspect_ratio <= 1.05:  # 1:1
            aspect_ratio_name = "1:1 (Square)"
            platform_recommendations = ["Instagram Feed", "Facebook Feed"]
        elif 1.75 <= aspect_ratio <= 1.80:  # 16:9
            aspect_ratio_name = "16:9 (Landscape)"
            platform_recommendations = ["YouTube", "Facebook Video", "LinkedIn"]
        elif 1.90 <= aspect_ratio <= 1.92:  # 1.91:1
            aspect_ratio_name = "1.91:1 (Facebook Landscape)"
            platform_recommendations = ["Facebook Feed"]
        else:
            aspect_ratio_name = f"Custom ({aspect_ratio:.2f}:1)"
            platform_recommendations = ["May need cropping for optimal display"]
        
        # Duration recommendations
        duration_fit = {}
        if self.duration <= 15:
            duration_fit = {
                "TikTok": "Perfect (6-15s)",
                "Instagram Reels": "Perfect (under 15s)",
                "Facebook": "Good for Reels",
                "YouTube Shorts": "Perfect (under 60s)"
            }
        elif self.duration <= 30:
            duration_fit = {
                "Instagram Reels": "Good (under 60s)",
                "TikTok": "Acceptable (but shorter is better)",
                "Facebook": "Good",
                "YouTube Shorts": "Perfect"
            }
        elif self.duration <= 60:
            duration_fit = {
                "Instagram Reels": "Maximum length",
                "Facebook": "Good",
                "YouTube": "Short video",
                "TikTok": "Too long (trim to 15-30s)"
            }
        else:
            duration_fit = {
                "YouTube": "Good for longer content",
                "Facebook": "Acceptable",
                "TikTok": "Too long - not recommended",
                "Instagram Reels": "Too long - trim to under 60s"
            }
        
        return {
            "aspect_ratio": float(aspect_ratio),
            "aspect_ratio_name": aspect_ratio_name,
            "recommended_platforms": platform_recommendations,
            "duration_fit_per_platform": duration_fit
        }
    
    def analyze_engagement_potential(self) -> dict:
        """Analyze potential for engagement."""
        print("   Analyzing engagement potential...")
        
        # Hook assessment (first 3 seconds)
        hook_frames = int(self.fps * 3) if self.fps > 0 else 90
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, first_frame = self.cap.read()
        
        hook_assessment = "Unknown"
        if ret and first_frame is not None:
            # Analyze first frame brightness and contrast
            gray = cv2.cvtColor(first_frame, cv2.COLOR_BGR2GRAY)
            first_frame_brightness = np.mean(gray)
            first_frame_contrast = np.std(gray)
            
            if first_frame_contrast > 50 and 80 < first_frame_brightness < 180:
                hook_assessment = "Strong visual hook (high contrast, good brightness)"
            elif first_frame_contrast > 30:
                hook_assessment = "Moderate hook (decent contrast)"
            else:
                hook_assessment = "Weak hook (low contrast, may not grab attention)"
        
        # Length assessment for engagement
        if self.duration < 10:
            length_engagement = "Very short - may not convey full message"
        elif self.duration < 30:
            length_engagement = "Optimal for social media engagement"
        elif self.duration < 60:
            length_engagement = "Good length for detailed product showcase"
        else:
            length_engagement = "Long - ensure strong content throughout"
        
        return {
            "hook_assessment": hook_assessment,
            "video_length_engagement": length_engagement,
            "first_3_seconds_critical": self.duration >= 3
        }
    
    def generate_flaws_and_suggestions(self, analysis: dict) -> tuple:
        """Generate list of detected flaws and improvement suggestions."""
        flaws = []
        suggestions = []
        
        vq = analysis.get("visual_quality", {})
        vc = analysis.get("visual_consistency", {})
        tq = analysis.get("technical_quality", {})
        pf = analysis.get("platform_fit", {})
        ep = analysis.get("engagement_potential", {})
        
        # Visual Quality Flaws
        if "Low Resolution" in vq.get("resolution_quality", ""):
            flaws.append("❌ Low video resolution (poor quality)")
            suggestions.append("✅ Re-export video in at least 720p (1080p recommended)")
        
        if vq.get("brightness_assessment") == "Too Dark":
            flaws.append("❌ Video is too dark")
            suggestions.append("✅ Increase brightness in video editor or improve lighting during filming")
        
        if vq.get("brightness_assessment") == "Overexposed":
            flaws.append("❌ Video is overexposed (too bright)")
            suggestions.append("✅ Reduce exposure or add color grading to balance brightness")
        
        if vq.get("sharpness_assessment") == "Blurry":
            flaws.append("❌ Video is blurry/out of focus")
            suggestions.append("✅ Use better camera, enable autofocus, or apply sharpening filter")
        
        if vq.get("fps_assessment") == "Low FPS (Choppy, <25fps)":
            flaws.append("❌ Low frame rate (choppy playback)")
            suggestions.append("✅ Re-export at 25fps or 30fps minimum")
        
        # Visual Consistency Flaws
        if "abrupt cuts" in vc.get("scene_assessment", "").lower():
            flaws.append("❌ Too many abrupt scene changes")
            suggestions.append("✅ Add smooth transitions between scenes")
        
        if "inconsistent" in vc.get("color_consistency", "").lower():
            flaws.append("❌ Inconsistent color grading across scenes")
            suggestions.append("✅ Apply uniform color grading/LUT to all clips")
        
        # Technical Quality Flaws
        if "Heavy compression" in tq.get("compression_quality", ""):
            flaws.append("❌ Heavy compression artifacts visible")
            suggestions.append("✅ Export with higher bitrate or less compression")
        
        if "Too large" in tq.get("file_size_assessment", ""):
            flaws.append("❌ File size too large (slow loading)")
            suggestions.append("✅ Compress video while maintaining quality (H.264 codec recommended)")
        
        # Platform Fit Flaws
        if "Custom" in pf.get("aspect_ratio_name", ""):
            flaws.append("❌ Non-standard aspect ratio")
            suggestions.append("✅ Crop to 9:16 (TikTok/Reels), 1:1 (Instagram), or 16:9 (YouTube)")
        
        duration = vq.get("duration_seconds", 0)
        if duration > 60:
            flaws.append("❌ Video too long for TikTok/Reels")
            suggestions.append("✅ Trim to under 30 seconds for maximum engagement")
        
        # Engagement Flaws
        if "Weak hook" in ep.get("hook_assessment", ""):
            flaws.append("❌ Weak visual hook in first 3 seconds")
            suggestions.append("✅ Start with eye-catching visuals, text, or motion in first 3 seconds")
        
        if duration < 10:
            flaws.append("⚠️ Very short duration - may not convey complete message")
            suggestions.append("✅ Consider extending to 15-30 seconds for better storytelling")
        
        return flaws, suggestions


def analyze_video_quality(video_path: str) -> dict:
    """Main function to analyze video quality."""
    analyzer = VideoQualityAnalyzer(video_path)
    return analyzer.analyze_complete_video()


def format_quality_report(analysis: dict) -> str:
    """Format quality analysis as readable report."""
    if "error" in analysis:
        return f"Error: {analysis['error']}"
    
    report = []
    
    # Visual Quality
    vq = analysis.get("visual_quality", {})
    report.append("📊 VISUAL QUALITY")
    report.append(f"  Resolution: {vq.get('resolution')} - {vq.get('resolution_quality')}")
    report.append(f"  Brightness: {vq.get('brightness_assessment')}")
    report.append(f"  Contrast: {vq.get('contrast_assessment')}")
    report.append(f"  Sharpness: {vq.get('sharpness_assessment')}")
    report.append(f"  Frame Rate: {vq.get('fps', 0):.1f} fps - {vq.get('fps_assessment')}")
    report.append("")
    
    # Flaws and Suggestions
    if analysis.get("flaws_detected"):
        report.append("⚠️ DETECTED FLAWS (کمیاں)")
        for flaw in analysis["flaws_detected"]:
            report.append(f"  {flaw}")
        report.append("")
    
    if analysis.get("improvement_suggestions"):
        report.append("💡 IMPROVEMENT SUGGESTIONS")
        for suggestion in analysis["improvement_suggestions"]:
            report.append(f"  {suggestion}")
    
    return "\n".join(report)
