"""
Video Similarity Engine - Multimodal Embeddings Approach
Finds truly similar videos using visual, audio, and text embeddings
"""

import os
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
import tempfile
import json
from pathlib import Path
import torch
from PIL import Image
import openai
from dotenv import load_dotenv
from token_tracker import track_openai_call

load_dotenv()

class VideoSimilarityEngine:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.clip_model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🔧 Video Similarity Engine initialized (Device: {self.device})")
    
    def _load_clip_model(self):
        """Lazy load CLIP model when needed."""
        if self.clip_model is None:
            try:
                import clip
                print("📦 Loading CLIP model for visual embeddings...")
                self.clip_model, self.clip_preprocess = clip.load("ViT-B/32", device=self.device)
                print("✅ CLIP model loaded successfully")
            except ImportError:
                print("⚠️ CLIP not installed. Installing now...")
                import subprocess
                subprocess.check_call(["pip", "install", "git+https://github.com/openai/CLIP.git"])
                import clip
                self.clip_model, self.clip_preprocess = clip.load("ViT-B/32", device=self.device)
                print("✅ CLIP model loaded successfully")
    
    def extract_video_embedding(self, video_path: str, transcript: str = "", music_analysis: Dict = None) -> Dict[str, np.ndarray]:
        """
        Extract multimodal embeddings from video.
        
        Args:
            video_path: Path to video file
            transcript: Video transcript
            music_analysis: Music/audio analysis
            
        Returns:
            Dict with visual, audio, text, and combined embeddings
        """
        
        print(f"\n🎬 Extracting multimodal embeddings from video...")
        
        embeddings = {
            "visual": None,
            "audio": None,
            "text": None,
            "combined": None,
            "metadata": {}
        }
        
        try:
            # 1. Extract Visual Embeddings (CLIP)
            print("   📸 Extracting visual embeddings...")
            embeddings["visual"] = self._extract_visual_embedding(video_path)
            
            # 2. Extract Audio Embeddings
            print("   🎵 Extracting audio embeddings...")
            embeddings["audio"] = self._extract_audio_embedding(music_analysis)
            
            # 3. Extract Text Embeddings
            print("   📝 Extracting text embeddings...")
            embeddings["text"] = self._extract_text_embedding(transcript)
            
            # 4. Combine into unified embedding
            print("   🔗 Combining embeddings...")
            embeddings["combined"] = self._combine_embeddings(
                embeddings["visual"],
                embeddings["audio"],
                embeddings["text"]
            )
            
            # Store metadata
            embeddings["metadata"] = {
                "has_visual": embeddings["visual"] is not None,
                "has_audio": embeddings["audio"] is not None,
                "has_text": embeddings["text"] is not None,
                "embedding_dim": len(embeddings["combined"]) if embeddings["combined"] is not None else 0
            }
            
            print(f"✅ Embeddings extracted successfully (dim: {embeddings['metadata']['embedding_dim']})")
            
        except Exception as e:
            print(f"❌ Error extracting embeddings: {e}")
            import traceback
            traceback.print_exc()
        
        return embeddings
    
    def _extract_visual_embedding(self, video_path: str) -> Optional[np.ndarray]:
        """Extract visual embeddings using CLIP."""
        
        try:
            self._load_clip_model()
            
            # Extract key frames
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Sample 10 frames evenly distributed
            frame_positions = [int(total_frames * i / 10) for i in range(1, 10)]
            
            frame_embeddings = []
            
            for pos in frame_positions:
                cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
                ret, frame = cap.read()
                
                if ret:
                    # Convert BGR to RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_image = Image.fromarray(frame_rgb)
                    
                    # Preprocess and get embedding
                    image_input = self.clip_preprocess(pil_image).unsqueeze(0).to(self.device)
                    
                    with torch.no_grad():
                        image_features = self.clip_model.encode_image(image_input)
                        image_features = image_features / image_features.norm(dim=-1, keepdim=True)
                        frame_embeddings.append(image_features.cpu().numpy()[0])
            
            cap.release()
            
            if frame_embeddings:
                # Average embeddings across frames
                visual_embedding = np.mean(frame_embeddings, axis=0)
                print(f"      ✓ Extracted visual embedding from {len(frame_embeddings)} frames")
                return visual_embedding
            
        except Exception as e:
            print(f"      ⚠️ Visual embedding failed: {e}")
        
        return None
    
    def _extract_audio_embedding(self, music_analysis: Dict) -> Optional[np.ndarray]:
        """Extract audio embeddings from music analysis."""
        
        try:
            if not music_analysis:
                return None
            
            # Create feature vector from music analysis
            features = []
            
            # Tempo (normalized to 0-1)
            tempo_bpm = music_analysis.get('tempo_bpm', 120)
            features.append(min(tempo_bpm / 200.0, 1.0))
            
            # Energy level (one-hot encoding)
            energy_map = {'Low Energy': 0.2, 'Medium Energy': 0.5, 'High Energy': 0.8}
            energy = music_analysis.get('energy_level', 'Medium Energy')
            features.append(energy_map.get(energy, 0.5))
            
            # Genre encoding (multi-hot)
            all_genres = ['Pop', 'Electronic', 'Hip-Hop', 'Rock', 'Classical', 'Jazz', 'Ambient', 'Country']
            suggested_genres = music_analysis.get('suggested_genres', [])
            genre_vector = [1.0 if g in suggested_genres else 0.0 for g in all_genres]
            features.extend(genre_vector)
            
            # Mood encoding (multi-hot)
            all_moods = ['Energetic', 'Calm', 'Happy', 'Sad', 'Motivational', 'Relaxing', 'Upbeat', 'Dark']
            mood_tags = music_analysis.get('mood_tags', [])
            mood_vector = [1.0 if m in mood_tags else 0.0 for m in all_moods]
            features.extend(mood_vector)
            
            # Brightness/Texture
            brightness_map = {'Bright': 0.8, 'Balanced': 0.5, 'Dark': 0.2}
            brightness = music_analysis.get('brightness', 'Balanced')
            features.append(brightness_map.get(brightness, 0.5))
            
            audio_embedding = np.array(features, dtype=np.float32)
            print(f"      ✓ Extracted audio embedding (dim: {len(audio_embedding)})")
            return audio_embedding
            
        except Exception as e:
            print(f"      ⚠️ Audio embedding failed: {e}")
        
        return None
    
    def _extract_text_embedding(self, transcript: str) -> Optional[np.ndarray]:
        """Extract text embeddings using OpenAI embeddings API."""
        
        try:
            if not transcript or len(transcript.strip()) < 10:
                return None
            
            # Use OpenAI embeddings
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=transcript[:8000]  # Limit to 8000 chars
            )
            
            track_openai_call("text-embedding-3-small", "extract_text_embedding", None, f"Text length: {len(transcript)}")
            
            text_embedding = np.array(response.data[0].embedding, dtype=np.float32)
            print(f"      ✓ Extracted text embedding (dim: {len(text_embedding)})")
            return text_embedding
            
        except Exception as e:
            print(f"      ⚠️ Text embedding failed: {e}")
        
        return None
    
    def _combine_embeddings(self, visual: np.ndarray, audio: np.ndarray, text: np.ndarray) -> np.ndarray:
        """Combine multiple embeddings into unified representation."""
        
        embeddings_list = []
        weights = []
        
        # Visual embedding (highest weight)
        if visual is not None:
            embeddings_list.append(visual)
            weights.append(0.5)  # 50% weight
        
        # Text embedding (medium weight)
        if text is not None:
            embeddings_list.append(text)
            weights.append(0.35)  # 35% weight
        
        # Audio embedding (lower weight)
        if audio is not None:
            # Pad audio embedding to match dimensions
            if text is not None:
                target_dim = len(text)
                audio_padded = np.pad(audio, (0, max(0, target_dim - len(audio))), mode='constant')[:target_dim]
                embeddings_list.append(audio_padded)
            else:
                embeddings_list.append(audio)
            weights.append(0.15)  # 15% weight
        
        if not embeddings_list:
            return None
        
        # Normalize weights
        weights = np.array(weights) / sum(weights)
        
        # Combine embeddings with weights
        # First, ensure all embeddings have same dimension
        max_dim = max(len(emb) for emb in embeddings_list)
        
        padded_embeddings = []
        for emb in embeddings_list:
            if len(emb) < max_dim:
                padded = np.pad(emb, (0, max_dim - len(emb)), mode='constant')
            else:
                padded = emb[:max_dim]
            padded_embeddings.append(padded)
        
        # Weighted average
        combined = np.average(padded_embeddings, axis=0, weights=weights)
        
        # Normalize
        combined = combined / (np.linalg.norm(combined) + 1e-8)
        
        return combined
    
    def calculate_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Returns:
            Similarity score (0-1, where 1 is identical)
        """
        
        if embedding1 is None or embedding2 is None:
            return 0.0
        
        # Ensure same dimensions
        min_dim = min(len(embedding1), len(embedding2))
        emb1 = embedding1[:min_dim]
        emb2 = embedding2[:min_dim]
        
        # Cosine similarity
        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = dot_product / (norm1 * norm2)
        
        # Ensure in range [0, 1]
        similarity = (similarity + 1) / 2
        
        return float(similarity)
    
    def search_and_rank_similar_videos(
        self,
        source_video_path: str,
        source_transcript: str,
        source_music_analysis: Dict,
        search_queries: List[str],
        max_candidates: int = 50,
        similarity_threshold: float = 0.75
    ) -> List[Dict]:
        """
        Search for similar videos and rank by embedding similarity.
        
        Args:
            source_video_path: Path to source video
            source_transcript: Source video transcript
            source_music_analysis: Source music analysis
            search_queries: List of search queries to use
            max_candidates: Maximum candidate videos to analyze (default: 50)
            similarity_threshold: Minimum similarity score (default: 0.75)
            
        Returns:
            List of similar videos ranked by similarity score
        """
        
        print("\n" + "="*80)
        print("🔍 SEARCHING FOR SIMILAR VIDEOS USING EMBEDDINGS")
        print("="*80)
        
        # Step 1: Extract source video embedding
        print("\n📊 Step 1: Extracting source video embedding...")
        source_embedding = self.extract_video_embedding(
            source_video_path,
            source_transcript,
            source_music_analysis
        )
        
        if source_embedding["combined"] is None:
            print("❌ Failed to extract source video embedding")
            return []
        
        # Step 2: Search for candidate videos
        print(f"\n🔎 Step 2: Searching for up to {max_candidates} candidate videos...")
        candidates = self._search_candidate_videos(search_queries, max_candidates)
        print(f"✅ Found {len(candidates)} candidate videos")
        
        if not candidates:
            print("⚠️ No candidate videos found")
            return []
        
        # Step 3: Download and analyze candidates (WITH CACHING)
        print(f"\n📥 Step 3: Analyzing {len(candidates)} candidates...")
        
        from embedding_cache import get_cache
        cache = get_cache()
        
        analyzed_candidates = []
        cached_count = 0
        processed_count = 0
        
        for i, candidate in enumerate(candidates, 1):
            print(f"\n   [{i}/{len(candidates)}] {candidate['title'][:50]}...")
            
            try:
                # Check cache first
                cached_embedding = cache.load_embedding(candidate['url'])
                
                if cached_embedding and cached_embedding.get("combined") is not None:
                    print(f"      💾 Loaded from cache")
                    candidate_embedding = cached_embedding
                    cached_count += 1
                else:
                    # Download and process video
                    print(f"      📥 Downloading...")
                    video_path = self._download_video(candidate['url'])
                    
                    if not video_path:
                        continue
                    
                    # Extract embedding
                    print(f"      🔄 Extracting embeddings...")
                    candidate_embedding = self.extract_video_embedding(video_path, "", None)
                    
                    # Save to cache
                    if candidate_embedding["combined"] is not None:
                        cache.save_embedding(candidate['url'], candidate_embedding)
                        processed_count += 1
                    
                    # Cleanup
                    try:
                        os.remove(video_path)
                    except:
                        pass
                
                # Calculate similarity
                if candidate_embedding["combined"] is not None:
                    similarity = self.calculate_similarity(
                        source_embedding["combined"],
                        candidate_embedding["combined"]
                    )
                    
                    candidate['similarity_score'] = similarity
                    candidate['embedding'] = candidate_embedding
                    
                    print(f"      ✓ Similarity: {similarity:.3f}")
                    
                    if similarity >= similarity_threshold:
                        analyzed_candidates.append(candidate)
                        print(f"      ✅ Added to results")
                    else:
                        print(f"      ⚠️ Below threshold")
                        
            except Exception as e:
                print(f"      ❌ Error: {e}")
                continue
        
        print(f"\n📊 Cache Stats: {cached_count} cached, {processed_count} processed")
        
        # Step 4: Rank by similarity
        print(f"\n📊 Step 4: Ranking {len(analyzed_candidates)} similar videos...")
        analyzed_candidates.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Step 5: Return top results
        top_results = analyzed_candidates[:10]
        
        print("\n" + "="*80)
        print(f"✅ FOUND {len(top_results)} HIGHLY SIMILAR VIDEOS")
        print("="*80)
        
        for i, result in enumerate(top_results, 1):
            print(f"{i}. {result['title'][:60]}")
            print(f"   Similarity: {result['similarity_score']:.3f} | Platform: {result['platform']}")
        
        return top_results
    
    def _search_candidate_videos(self, search_queries: List[str], max_candidates: int) -> List[Dict]:
        """Search for candidate videos using provided queries."""
        
        from video_search_api import search_candidate_videos
        
        print(f"   🔎 Using {len(search_queries)} search queries...")
        print(f"   📋 Sample queries: {search_queries[:3]}...")
        
        candidates = search_candidate_videos(search_queries, max_candidates)
        
        return candidates
    
    def _download_video(self, url: str) -> Optional[str]:
        """Download video from URL."""
        
        from video_downloader import download_video
        
        return download_video(url)


def find_similar_videos(
    video_path: str,
    transcript: str,
    music_analysis: Dict,
    search_queries: List[str],
    max_candidates: int = 50,
    similarity_threshold: float = 0.75
) -> List[Dict]:
    """
    Main function to find similar videos using multimodal embeddings.
    
    Args:
        video_path: Path to source video
        transcript: Video transcript
        music_analysis: Music analysis dict
        search_queries: Search queries to use
        max_candidates: Max videos to analyze (default: 50)
        similarity_threshold: Min similarity score (default: 0.75)
        
    Returns:
        List of similar videos ranked by similarity
    """
    
    engine = VideoSimilarityEngine()
    return engine.search_and_rank_similar_videos(
        video_path,
        transcript,
        music_analysis,
        search_queries,
        max_candidates,
        similarity_threshold
    )
