"""
Embedding Cache System
Stores and retrieves video embeddings to avoid reprocessing
"""

import os
import json
import hashlib
import numpy as np
from pathlib import Path
from typing import Optional, Dict

class EmbeddingCache:
    def __init__(self, cache_dir: str = "embedding_cache"):
        """
        Initialize embedding cache.
        
        Args:
            cache_dir: Directory to store cached embeddings
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        print(f"📁 Embedding cache: {self.cache_dir.absolute()}")
    
    def _get_cache_key(self, video_url: str) -> str:
        """Generate cache key from video URL."""
        return hashlib.md5(video_url.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> Path:
        """Get path to cache file."""
        return self.cache_dir / f"{cache_key}.npz"
    
    def has_embedding(self, video_url: str) -> bool:
        """Check if embedding exists in cache."""
        cache_key = self._get_cache_key(video_url)
        cache_path = self._get_cache_path(cache_key)
        return cache_path.exists()
    
    def save_embedding(self, video_url: str, embedding_data: Dict) -> bool:
        """
        Save embedding to cache.
        
        Args:
            video_url: Video URL (used as key)
            embedding_data: Dict with embeddings and metadata
            
        Returns:
            True if saved successfully
        """
        try:
            cache_key = self._get_cache_key(video_url)
            cache_path = self._get_cache_path(cache_key)
            
            # Save embeddings as numpy arrays
            save_dict = {}
            
            if embedding_data.get("visual") is not None:
                save_dict["visual"] = embedding_data["visual"]
            
            if embedding_data.get("audio") is not None:
                save_dict["audio"] = embedding_data["audio"]
            
            if embedding_data.get("text") is not None:
                save_dict["text"] = embedding_data["text"]
            
            if embedding_data.get("combined") is not None:
                save_dict["combined"] = embedding_data["combined"]
            
            # Save metadata as JSON
            metadata = {
                "url": video_url,
                "has_visual": embedding_data.get("visual") is not None,
                "has_audio": embedding_data.get("audio") is not None,
                "has_text": embedding_data.get("text") is not None,
                "embedding_dim": len(embedding_data.get("combined", [])) if embedding_data.get("combined") is not None else 0
            }
            
            save_dict["metadata"] = json.dumps(metadata)
            
            # Save to file
            np.savez_compressed(cache_path, **save_dict)
            
            return True
            
        except Exception as e:
            print(f"⚠️ Failed to save embedding to cache: {e}")
            return False
    
    def load_embedding(self, video_url: str) -> Optional[Dict]:
        """
        Load embedding from cache.
        
        Args:
            video_url: Video URL
            
        Returns:
            Dict with embeddings or None if not found
        """
        try:
            cache_key = self._get_cache_key(video_url)
            cache_path = self._get_cache_path(cache_key)
            
            if not cache_path.exists():
                return None
            
            # Load from file
            data = np.load(cache_path, allow_pickle=True)
            
            embedding_data = {
                "visual": data.get("visual") if "visual" in data else None,
                "audio": data.get("audio") if "audio" in data else None,
                "text": data.get("text") if "text" in data else None,
                "combined": data.get("combined") if "combined" in data else None,
                "metadata": json.loads(str(data.get("metadata", "{}")))
            }
            
            return embedding_data
            
        except Exception as e:
            print(f"⚠️ Failed to load embedding from cache: {e}")
            return None
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics."""
        cache_files = list(self.cache_dir.glob("*.npz"))
        total_size = sum(f.stat().st_size for f in cache_files)
        
        return {
            "total_embeddings": len(cache_files),
            "total_size_mb": total_size / (1024 * 1024),
            "cache_dir": str(self.cache_dir.absolute())
        }
    
    def clear_cache(self) -> int:
        """Clear all cached embeddings."""
        cache_files = list(self.cache_dir.glob("*.npz"))
        count = 0
        
        for f in cache_files:
            try:
                f.unlink()
                count += 1
            except:
                pass
        
        return count


# Global cache instance
_cache = None

def get_cache() -> EmbeddingCache:
    """Get global cache instance."""
    global _cache
    if _cache is None:
        _cache = EmbeddingCache()
    return _cache

