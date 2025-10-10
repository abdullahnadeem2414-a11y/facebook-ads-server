"""
Visual Content Analyzer - Analyzes actual video content without relying on metadata
Uses computer vision and audio analysis to understand what's actually in the video
"""

import os
import cv2
import numpy as np
from typing import Dict, List, Optional, Tuple
import tempfile
import subprocess
import json
from dotenv import load_dotenv
import openai
from token_tracker import track_openai_call

# Load environment variables
load_dotenv()

class VisualContentAnalyzer:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def analyze_video_content(self, video_path: str) -> Dict[str, any]:
        """
        Analyze actual video content using computer vision and audio analysis.
        
        Args:
            video_path: Path to the video file
            
        Returns:
            Dict with visual and audio content analysis
        """
        
        analysis = {
            "visual_content": {},
            "audio_content": {},
            "content_type": "Unknown",
            "detected_objects": [],
            "scene_description": "",
            "color_analysis": {},
            "motion_analysis": {},
            "audio_features": {}
        }
        
        try:
            # Analyze visual content
            analysis["visual_content"] = self._analyze_visual_content(video_path)
            
            # Analyze audio content
            analysis["audio_content"] = self._analyze_audio_content(video_path)
            
            # Generate AI description of content
            analysis["scene_description"] = self._generate_content_description(analysis)
            
            return analysis
            
        except Exception as e:
            print(f"Error analyzing video content: {e}")
            return analysis
    
    def _analyze_visual_content(self, video_path: str) -> Dict[str, any]:
        """Analyze visual content using OpenCV."""
        
        visual_analysis = {
            "frames_analyzed": 0,
            "dominant_colors": [],
            "brightness_level": "Unknown",
            "scene_changes": 0,
            "motion_level": "Unknown",
            "detected_objects": [],
            "text_detected": False,
            "faces_detected": 0,
            "scene_type": "Unknown"
        }
        
        try:
            # Open video
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                raise Exception("Could not open video file")
            
            # Get video properties
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            # Sample frames for analysis (every 30th frame for efficiency)
            frame_interval = max(1, total_frames // 10)  # Analyze up to 10 frames
            
            frame_count = 0
            analyzed_frames = 0
            prev_frame = None
            scene_changes = 0
            
            while cap.isOpened() and analyzed_frames < 10:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                if frame_count % frame_interval == 0:
                    # Analyze this frame
                    frame_analysis = self._analyze_frame(frame, prev_frame)
                    
                    # Update analysis
                    visual_analysis["dominant_colors"].extend(frame_analysis["colors"])
                    visual_analysis["detected_objects"].extend(frame_analysis["objects"])
                    visual_analysis["faces_detected"] += frame_analysis["faces"]
                    visual_analysis["text_detected"] = visual_analysis["text_detected"] or frame_analysis["text"]
                    
                    # Detect scene changes
                    if prev_frame is not None:
                        if self._detect_scene_change(prev_frame, frame):
                            scene_changes += 1
                    
                    prev_frame = frame.copy()
                    analyzed_frames += 1
                
                frame_count += 1
            
            cap.release()
            
            # Finalize analysis
            visual_analysis["frames_analyzed"] = analyzed_frames
            visual_analysis["scene_changes"] = scene_changes
            visual_analysis["brightness_level"] = self._analyze_brightness(visual_analysis["dominant_colors"])
            visual_analysis["motion_level"] = self._analyze_motion_level(scene_changes, analyzed_frames)
            visual_analysis["scene_type"] = self._classify_scene_type(visual_analysis)
            
            return visual_analysis
            
        except Exception as e:
            print(f"Error in visual analysis: {e}")
            return visual_analysis
    
    def _analyze_frame(self, frame: np.ndarray, prev_frame: np.ndarray = None) -> Dict[str, any]:
        """Analyze a single frame."""
        
        frame_analysis = {
            "colors": [],
            "objects": [],
            "faces": 0,
            "text": False
        }
        
        try:
            # Resize frame for faster processing
            height, width = frame.shape[:2]
            if width > 640:
                scale = 640 / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
            
            # Analyze dominant colors
            frame_analysis["colors"] = self._get_dominant_colors(frame)
            
            # Detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            frame_analysis["faces"] = len(faces)
            
            # Detect text (simple approach)
            frame_analysis["text"] = self._detect_text_in_frame(frame)
            
            # Simple object detection based on color and shape
            frame_analysis["objects"] = self._detect_objects_simple(frame)
            
            return frame_analysis
            
        except Exception as e:
            print(f"Error analyzing frame: {e}")
            return frame_analysis
    
    def _get_dominant_colors(self, frame: np.ndarray, k: int = 5) -> List[str]:
        """Get dominant colors in the frame."""
        
        try:
            # Reshape frame to list of pixels
            pixels = frame.reshape(-1, 3)
            
            # Convert to float
            pixels = np.float32(pixels)
            
            # Apply k-means clustering
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
            _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
            
            # Convert centers to uint8
            centers = np.uint8(centers)
            
            # Get color names
            colors = []
            for center in centers:
                color_name = self._rgb_to_color_name(center)
                colors.append(color_name)
            
            return colors
            
        except Exception as e:
            print(f"Error getting dominant colors: {e}")
            return []
    
    def _rgb_to_color_name(self, rgb: np.ndarray) -> str:
        """Convert RGB values to color names."""
        
        r, g, b = rgb
        
        # Simple color classification
        if r > 200 and g > 200 and b > 200:
            return "White"
        elif r < 50 and g < 50 and b < 50:
            return "Black"
        elif r > g and r > b:
            return "Red"
        elif g > r and g > b:
            return "Green"
        elif b > r and b > g:
            return "Blue"
        elif r > 150 and g > 150 and b < 100:
            return "Yellow"
        elif r > 150 and g < 100 and b > 150:
            return "Magenta"
        elif r < 100 and g > 150 and b > 150:
            return "Cyan"
        else:
            return "Mixed"
    
    def _detect_text_in_frame(self, frame: np.ndarray) -> bool:
        """Simple text detection in frame."""
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply threshold to find text-like regions
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Find contours
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Check for text-like contours (rectangular shapes)
            text_like_contours = 0
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h if h > 0 else 0
                area = cv2.contourArea(contour)
                
                # Text-like characteristics
                if 2 < aspect_ratio < 10 and area > 100:
                    text_like_contours += 1
            
            return text_like_contours > 3
            
        except Exception as e:
            print(f"Error detecting text: {e}")
            return False
    
    def _detect_objects_simple(self, frame: np.ndarray) -> List[str]:
        """Simple object detection based on color and shape."""
        
        objects = []
        
        try:
            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Detect common objects by color
            # Red objects (like products, logos)
            red_mask = cv2.inRange(hsv, (0, 50, 50), (10, 255, 255))
            red_pixels = cv2.countNonZero(red_mask)
            if red_pixels > 1000:
                objects.append("Red Objects")
            
            # Blue objects (like tech products, water)
            blue_mask = cv2.inRange(hsv, (100, 50, 50), (130, 255, 255))
            blue_pixels = cv2.countNonZero(blue_mask)
            if blue_pixels > 1000:
                objects.append("Blue Objects")
            
            # Green objects (like nature, food)
            green_mask = cv2.inRange(hsv, (40, 50, 50), (80, 255, 255))
            green_pixels = cv2.countNonZero(green_mask)
            if green_pixels > 1000:
                objects.append("Green Objects")
            
            # Detect circular objects (like products, faces)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=30, minRadius=10, maxRadius=100)
            if circles is not None:
                objects.append("Circular Objects")
            
            return objects
            
        except Exception as e:
            print(f"Error detecting objects: {e}")
            return objects
    
    def _detect_scene_change(self, frame1: np.ndarray, frame2: np.ndarray) -> bool:
        """Detect if there's a scene change between two frames."""
        
        try:
            # Convert to grayscale
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
            
            # Calculate histogram difference
            hist1 = cv2.calcHist([gray1], [0], None, [256], [0, 256])
            hist2 = cv2.calcHist([gray2], [0], None, [256], [0, 256])
            
            # Calculate correlation
            correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
            
            # Scene change if correlation is low
            return correlation < 0.7
            
        except Exception as e:
            print(f"Error detecting scene change: {e}")
            return False
    
    def _analyze_brightness(self, colors: List[str]) -> str:
        """Analyze overall brightness level."""
        
        bright_colors = ["White", "Yellow", "Cyan", "Magenta"]
        dark_colors = ["Black", "Blue", "Red"]
        
        bright_count = sum(1 for color in colors if color in bright_colors)
        dark_count = sum(1 for color in colors if color in dark_colors)
        
        if bright_count > dark_count:
            return "Bright"
        elif dark_count > bright_count:
            return "Dark"
        else:
            return "Medium"
    
    def _analyze_motion_level(self, scene_changes: int, frames_analyzed: int) -> str:
        """Analyze motion level based on scene changes."""
        
        if frames_analyzed == 0:
            return "Unknown"
        
        change_rate = scene_changes / frames_analyzed
        
        if change_rate > 0.5:
            return "High Motion"
        elif change_rate > 0.2:
            return "Medium Motion"
        else:
            return "Low Motion"
    
    def _classify_scene_type(self, visual_analysis: Dict) -> str:
        """Classify the type of scene based on visual analysis."""
        
        faces = visual_analysis.get("faces_detected", 0)
        objects = visual_analysis.get("detected_objects", [])
        text = visual_analysis.get("text_detected", False)
        motion = visual_analysis.get("motion_level", "Unknown")
        
        if faces > 0:
            return "People/Portrait"
        elif text:
            return "Text/Graphics"
        elif "Circular Objects" in objects:
            return "Product/Object Focus"
        elif motion == "High Motion":
            return "Action/Dynamic"
        else:
            return "Static/Scene"
    
    def _analyze_audio_content(self, video_path: str) -> Dict[str, any]:
        """Analyze audio content of the video."""
        
        audio_analysis = {
            "has_audio": False,
            "audio_type": "Unknown",
            "volume_level": "Unknown",
            "audio_quality": "Unknown"
        }
        
        try:
            # Use ffprobe to analyze audio
            cmd = [
                'ffprobe', '-v', 'quiet', '-print_format', 'json',
                '-show_streams', '-select_streams', 'a:0', video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                probe_data = json.loads(result.stdout)
                
                if 'streams' in probe_data and len(probe_data['streams']) > 0:
                    audio_stream = probe_data['streams'][0]
                    audio_analysis["has_audio"] = True
                    audio_analysis["audio_type"] = audio_stream.get('codec_name', 'Unknown')
                    audio_analysis["sample_rate"] = audio_stream.get('sample_rate', 'Unknown')
                    audio_analysis["channels"] = audio_stream.get('channels', 'Unknown')
            
            return audio_analysis
            
        except Exception as e:
            print(f"Error analyzing audio: {e}")
            return audio_analysis
    
    def _generate_content_description(self, analysis: Dict) -> str:
        """Generate AI description of the video content."""
        
        visual = analysis.get("visual_content", {})
        audio = analysis.get("audio_content", {})
        
        # Build description
        description_parts = []
        
        # Visual elements
        if visual.get("scene_type"):
            description_parts.append(f"Scene type: {visual['scene_type']}")
        
        if visual.get("dominant_colors"):
            colors = list(set(visual["dominant_colors"]))[:3]  # Top 3 unique colors
            description_parts.append(f"Dominant colors: {', '.join(colors)}")
        
        if visual.get("faces_detected", 0) > 0:
            description_parts.append(f"Contains {visual['faces_detected']} faces")
        
        if visual.get("text_detected"):
            description_parts.append("Contains text/graphics")
        
        if visual.get("detected_objects"):
            objects = list(set(visual["detected_objects"]))[:3]
            description_parts.append(f"Objects: {', '.join(objects)}")
        
        if visual.get("motion_level"):
            description_parts.append(f"Motion level: {visual['motion_level']}")
        
        # Audio elements
        if audio.get("has_audio"):
            description_parts.append("Has audio track")
        else:
            description_parts.append("Silent video")
        
        return ". ".join(description_parts) if description_parts else "Unable to analyze content"
    
    def predict_category_from_visual_content(self, video_path: str, music_analysis: Dict = None) -> Dict[str, any]:
        """
        Predict category based on actual video content analysis.
        
        Args:
            video_path: Path to the video file
            music_analysis: Music analysis if available
            
        Returns:
            Dict with category prediction based on visual/audio content
        """
        
        try:
            print("   🎬 Step 1: Using GPT-4 Vision to analyze video frames...")
            # First, use GPT-4 Vision to actually "see" what's in the video
            gpt_vision_result = self._analyze_frames_with_gpt_vision(video_path)
            
            if gpt_vision_result:
                print(f"   ✅ GPT Vision detected: {', '.join(gpt_vision_result.get('detected_products', ['Unknown']))}")
            else:
                print("   ⚠️ GPT Vision analysis unavailable, using basic computer vision")
            
            print("   🎬 Step 2: Running basic computer vision analysis...")
            # Also do basic visual analysis
            visual_analysis = self.analyze_video_content(video_path)
            
            # Build context for AI
            context = self._build_visual_context(visual_analysis, music_analysis)
            
            print("   🎬 Step 3: Getting AI category prediction...")
            # Get AI prediction with GPT Vision results prioritized
            prediction = self._get_visual_category_prediction(context, gpt_vision_result)
            
            return prediction
            
        except Exception as e:
            print(f"   ❌ Error predicting category from visual content: {e}")
            import traceback
            traceback.print_exc()
            return {
                "main_category": "Unknown",
                "subcategory": "General",
                "confidence_score": 0,
                "reasoning": f"Visual analysis failed: {str(e)}",
                "method": "visual_analysis_failed"
            }
    
    def _build_visual_context(self, visual_analysis: Dict, music_analysis: Dict = None) -> str:
        """Build context for AI based on visual and audio analysis."""
        
        context_parts = []
        
        # Visual content
        visual = visual_analysis.get("visual_content", {})
        context_parts.append(f"Visual Analysis:")
        context_parts.append(f"- Scene Type: {visual.get('scene_type', 'Unknown')}")
        context_parts.append(f"- Dominant Colors: {', '.join(visual.get('dominant_colors', []))}")
        context_parts.append(f"- Faces Detected: {visual.get('faces_detected', 0)}")
        context_parts.append(f"- Text Detected: {visual.get('text_detected', False)}")
        context_parts.append(f"- Objects: {', '.join(visual.get('detected_objects', []))}")
        context_parts.append(f"- Motion Level: {visual.get('motion_level', 'Unknown')}")
        context_parts.append(f"- Brightness: {visual.get('brightness_level', 'Unknown')}")
        
        # Audio content
        audio = visual_analysis.get("audio_content", {})
        context_parts.append(f"Audio Analysis:")
        context_parts.append(f"- Has Audio: {audio.get('has_audio', False)}")
        context_parts.append(f"- Audio Type: {audio.get('audio_type', 'Unknown')}")
        
        # Music analysis
        if music_analysis:
            context_parts.append(f"Music Analysis:")
            context_parts.append(f"- Genre: {', '.join(music_analysis.get('suggested_genres', []))}")
            context_parts.append(f"- Mood: {', '.join(music_analysis.get('mood_tags', []))}")
            context_parts.append(f"- Tempo: {music_analysis.get('tempo_classification', 'Unknown')}")
        
        # Scene description
        if visual_analysis.get("scene_description"):
            context_parts.append(f"Content Description: {visual_analysis['scene_description']}")
        
        return "\n".join(context_parts)
    
    def _analyze_frames_with_gpt_vision(self, video_path: str) -> Dict[str, any]:
        """Use GPT-4 Vision to analyze video frames and identify objects/products."""
        
        try:
            import base64
            
            # Extract 3-5 key frames from video
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Get frames at different points (start, middle, end)
            frame_positions = [
                int(total_frames * 0.1),   # 10%
                int(total_frames * 0.5),   # 50%
                int(total_frames * 0.9)    # 90%
            ]
            
            frames_base64 = []
            for pos in frame_positions:
                cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
                ret, frame = cap.read()
                if ret:
                    # Resize for API efficiency
                    frame = cv2.resize(frame, (512, 512))
                    # Convert to JPEG
                    _, buffer = cv2.imencode('.jpg', frame)
                    # Convert to base64
                    frame_b64 = base64.b64encode(buffer).decode('utf-8')
                    frames_base64.append(frame_b64)
            
            cap.release()
            
            if not frames_base64:
                return None
            
            # Analyze frames with GPT-4 Vision
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert product and content analyst. Analyze these video frames and identify EXACTLY what products, objects, or items are shown. Be extremely specific about brands, product types, and categories."
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """You are analyzing frames from a video advertisement. Identify EXACTLY what products are being advertised.

CRITICAL INSTRUCTIONS:
1. Look at what's ACTUALLY shown in the frames - not what the brand name suggests
2. If you see clothing/fashion items → It's Fashion/Apparel (even if brand name suggests toys)
3. If you see toys/blocks → It's Toys (even if brand name suggests fashion)
4. If you see food/drinks → It's Food & Beverage
5. If you see electronics → It's Electronics
6. Be HYPER-SPECIFIC about product types

ANALYZE THESE FRAMES:
1. What SPECIFIC products are physically shown? (e.g., "Women's dress", "Athletic shoes", "Building blocks", "Smartphone")
2. What is the EXACT category based on what you SEE? (e.g., "Fashion - Women's Clothing", "Footwear - Sneakers", "Toys - Building Sets")
3. What brand/text is visible in the frames?
4. What is happening in the video? (e.g., "Model wearing dress", "Child playing with toys", "Person holding phone")
5. What is the setting? (e.g., "Fashion studio", "Playroom", "Outdoor")

IMPORTANT: Base your category on what's SHOWN, not on brand names!

Respond ONLY with this JSON format (no markdown, no extra text):
{
    "detected_products": ["specific product 1", "specific product 2"],
    "product_category": "Exact Category - Subcategory",
    "brand_visible": "Brand name or null",
    "activity": "What's happening in the video",
    "setting": "Where this is taking place",
    "confidence": 85,
    "detailed_description": "Comprehensive description of what you see"
}"""
                        }
                    ] + [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}} for img in frames_base64]
                }
            ]
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                max_tokens=500,
                temperature=0.1
            )
            
            track_openai_call("gpt-4o-mini", "gpt_vision_analysis", None, f"Analyzed {len(frames_base64)} frames")
            
            response_text = response.choices[0].message.content.strip()
            
            # Debug: Show raw response
            print(f"📝 GPT Vision Raw Response:\n{response_text[:500]}...")
            
            # Parse JSON - handle markdown code blocks
            try:
                # Remove markdown code blocks if present
                if '```json' in response_text:
                    response_text = response_text.split('```json')[1].split('```')[0].strip()
                elif '```' in response_text:
                    response_text = response_text.split('```')[1].split('```')[0].strip()
                
                # Find JSON object
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response_text[start_idx:end_idx]
                    vision_result = json.loads(json_str)
                    print(f"🔍 GPT Vision Detected Products: {vision_result.get('detected_products', [])}")
                    print(f"🔍 GPT Vision Category: {vision_result.get('product_category', 'Unknown')}")
                    print(f"🔍 GPT Vision Brand: {vision_result.get('brand_visible', 'None')}")
                    return vision_result
                else:
                    print(f"⚠️ No JSON object found in response")
                    return None
            except json.JSONDecodeError as e:
                print(f"⚠️ Failed to parse GPT Vision JSON: {e}")
                print(f"   Attempted to parse: {json_str[:200] if 'json_str' in locals() else 'N/A'}...")
                return None
            except Exception as e:
                print(f"⚠️ GPT Vision parsing error: {e}")
                return None
                
        except Exception as e:
            print(f"⚠️ GPT Vision analysis failed: {e}")
            return None
    
    def _get_visual_category_prediction(self, context: str, gpt_vision_result: Dict = None) -> Dict[str, any]:
        """Get category prediction from AI based on visual content."""
        
        # If we have GPT Vision results, use them prominently
        vision_context = ""
        if gpt_vision_result:
            vision_context = f"""
=== GPT-4 VISION ANALYSIS (MOST RELIABLE) ===
Detected Products: {', '.join(gpt_vision_result.get('detected_products', []))}
Product Category: {gpt_vision_result.get('product_category', 'Unknown')}
Brand Visible: {gpt_vision_result.get('brand_visible', 'None')}
Activity: {gpt_vision_result.get('activity', 'Unknown')}
Setting: {gpt_vision_result.get('setting', 'Unknown')}
Detailed Description: {gpt_vision_result.get('detailed_description', 'None')}
Vision Confidence: {gpt_vision_result.get('confidence', 0)}/100

"""
        
        prompt = f"""
        Analyze this video content to predict the most accurate category.
        
        {vision_context}
        
        Additional Context:
        {context}
        
        CRITICAL INSTRUCTIONS:
        1. **PRIORITIZE GPT-4 VISION ANALYSIS ABOVE ALL** - This shows what's ACTUALLY in the video
        2. If GPT Vision detected specific products (e.g., "shoes", "phone"), use that as the PRIMARY category
        3. Be HYPER-SPECIFIC: Not just "Fashion" but "Footwear - Athletic Shoes"
        4. Extract exact product names and brands from the vision analysis
        5. High confidence (80+) if vision analysis is clear
        
        Respond with JSON only:
        {{
            "main_category": "Exact Category from Vision Analysis",
            "subcategory": "Specific Product Type",
            "product_name": "Exact product name if visible or null",
            "brand_name": "Brand if visible or null",
            "content_type": "Advertisement/Demo/Review/etc",
            "confidence_score": 85,
            "reasoning": "Explanation based primarily on what GPT Vision saw",
            "visual_indicators": ["specific item 1", "specific item 2"],
            "analysis_method": "gpt_vision_based"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an elite product analyst. When GPT-4 Vision identifies specific products, ALWAYS use that as the primary basis for categorization. Be hyper-specific about product categories."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.1
            )
            
            track_openai_call("gpt-4o-mini", "visual_category_prediction", None, f"Context length: {len(context)} chars")
            
            response_text = response.choices[0].message.content.strip()
            
            # Parse JSON
            try:
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    prediction = json.loads(json_str)
                    return prediction
            except:
                pass
                
        except Exception as e:
            print(f"Error getting visual category prediction: {e}")
        
        return {
            "main_category": "Unknown",
            "subcategory": "General",
            "confidence_score": 0,
            "reasoning": "Visual analysis failed",
            "method": "visual_analysis_failed"
        }

def analyze_video_visual_content(video_path: str, music_analysis: Dict = None) -> Dict[str, any]:
    """
    Main function to analyze video content visually and predict category.
    
    Args:
        video_path: Path to the video file
        music_analysis: Music analysis if available
        
    Returns:
        Dict with visual content analysis and category prediction
    """
    
    analyzer = VisualContentAnalyzer()
    return analyzer.predict_category_from_visual_content(video_path, music_analysis)
