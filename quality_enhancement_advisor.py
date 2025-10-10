"""
Quality Enhancement Advisor
Analyzes successful similar videos and provides recommendations for improving your video
to match or exceed the quality standards of top-performing content.
"""

import numpy as np
from typing import Dict, List, Optional
import json
from collections import Counter


class QualityEnhancementAdvisor:
    """
    Analyzes top-performing similar videos and generates actionable recommendations
    for enhancing video quality, audio, music, pacing, and overall production value.
    """
    
    def __init__(self):
        pass
    
    def analyze_success_patterns(self, 
                                 your_video_analysis: Dict,
                                 similar_videos: List[Dict],
                                 top_n: int = 5) -> Dict:
        """
        Analyze patterns from successful similar videos and generate enhancement recommendations.
        
        Args:
            your_video_analysis: Complete analysis of your video
            similar_videos: List of similar videos with their analysis
            top_n: Number of top videos to analyze for patterns
            
        Returns:
            Dict with enhancement recommendations
        """
        
        if not similar_videos:
            return {
                "status": "no_reference_videos",
                "message": "No similar videos found for comparison"
            }
        
        # Get top N most similar videos
        top_videos = similar_videos[:top_n]
        
        print(f"\n{'='*80}")
        print(f"🎯 QUALITY ENHANCEMENT ANALYSIS")
        print(f"{'='*80}")
        print(f"📊 Analyzing top {len(top_videos)} similar high-performing videos...")
        
        # Extract patterns
        audio_patterns = self._analyze_audio_patterns(top_videos)
        music_patterns = self._analyze_music_patterns(top_videos)
        visual_patterns = self._analyze_visual_patterns(top_videos)
        engagement_patterns = self._analyze_engagement_patterns(top_videos)
        
        # Compare with your video
        recommendations = self._generate_recommendations(
            your_video_analysis,
            audio_patterns,
            music_patterns,
            visual_patterns,
            engagement_patterns
        )
        
        # Print recommendations
        self._print_recommendations(recommendations)
        
        return recommendations
    
    def _analyze_audio_patterns(self, videos: List[Dict]) -> Dict:
        """Analyze common audio characteristics from successful videos."""
        
        print("\n🎵 Analyzing Audio Patterns...")
        
        patterns = {
            "average_speech_clarity": 0,
            "average_volume_level": 0,
            "average_noise_level": 0,
            "common_audio_quality": [],
            "best_practices": []
        }
        
        clarities = []
        volumes = []
        noises = []
        
        for video in videos:
            # Extract audio data if available
            if video.get('audio_analysis'):
                audio = video['audio_analysis']
                
                # Extract speech clarity (can be nested dict or flat value)
                if audio.get('speech_clarity'):
                    sc = audio['speech_clarity']
                    if isinstance(sc, dict):
                        # Nested structure: {'score': 75, 'assessment': '...'}
                        clarities.append(sc.get('score', 70))
                    else:
                        # Flat value: 75
                        clarities.append(sc)
                
                # Extract volume level (can be nested or flat)
                if audio.get('volume_level'):
                    vl = audio['volume_level']
                    if isinstance(vl, dict):
                        volumes.append(vl.get('level', -16))
                    else:
                        volumes.append(vl)
                elif audio.get('volume_consistency'):
                    # Alternative field name
                    vc = audio['volume_consistency']
                    if isinstance(vc, dict):
                        volumes.append(vc.get('average_db', -16))
                    else:
                        volumes.append(vc)
                
                # Extract noise level (can be nested or flat)
                if audio.get('noise_level'):
                    nl = audio['noise_level']
                    if isinstance(nl, dict):
                        noises.append(nl.get('level', -40))
                    else:
                        noises.append(nl)
                elif audio.get('background_noise'):
                    # Alternative field name
                    bn = audio['background_noise']
                    if isinstance(bn, dict):
                        noises.append(bn.get('noise_floor_db', -40))
                    else:
                        noises.append(bn)
        
        if clarities:
            patterns['average_speech_clarity'] = np.mean(clarities)
            patterns['best_practices'].append(f"Speech clarity target: {np.mean(clarities):.1f}%")
        
        if volumes:
            patterns['average_volume_level'] = np.mean(volumes)
            patterns['best_practices'].append(f"Volume level target: {np.mean(volumes):.1f} dB")
        
        if noises:
            patterns['average_noise_level'] = np.mean(noises)
            patterns['best_practices'].append(f"Keep noise below: {np.mean(noises):.1f} dB")
        
        print(f"   ✓ Speech Clarity Benchmark: {patterns['average_speech_clarity']:.1f}%")
        print(f"   ✓ Volume Level Standard: {patterns['average_volume_level']:.1f} dB")
        print(f"   ✓ Noise Level Limit: {patterns['average_noise_level']:.1f} dB")
        
        return patterns
    
    def _analyze_music_patterns(self, videos: List[Dict]) -> Dict:
        """Analyze common music characteristics from successful videos."""
        
        print("\n🎼 Analyzing Music Patterns...")
        
        patterns = {
            "common_genres": [],
            "average_tempo": 0,
            "common_keys": [],
            "common_moods": [],
            "average_energy": 0,
            "best_practices": []
        }
        
        genres = []
        tempos = []
        keys = []
        moods = []
        energies = []
        
        for video in videos:
            if video.get('music_analysis'):
                music = video['music_analysis']
                
                if music.get('genre'):
                    genres.append(music['genre'])
                if music.get('tempo'):
                    tempos.append(music['tempo'])
                if music.get('key'):
                    keys.append(music['key'])
                if music.get('mood'):
                    moods.append(music['mood'])
                if music.get('energy'):
                    energies.append(music['energy'])
        
        # Find most common patterns
        if genres:
            genre_counts = Counter(genres)
            patterns['common_genres'] = [g for g, _ in genre_counts.most_common(3)]
            patterns['best_practices'].append(f"Top genres: {', '.join(patterns['common_genres'])}")
        
        if tempos:
            patterns['average_tempo'] = np.mean(tempos)
            patterns['best_practices'].append(f"BPM range: {int(np.mean(tempos) - 10)}-{int(np.mean(tempos) + 10)}")
        
        if keys:
            key_counts = Counter(keys)
            patterns['common_keys'] = [k for k, _ in key_counts.most_common(3)]
        
        if moods:
            mood_counts = Counter(moods)
            patterns['common_moods'] = [m for m, _ in mood_counts.most_common(3)]
            patterns['best_practices'].append(f"Top moods: {', '.join(patterns['common_moods'])}")
        
        if energies:
            patterns['average_energy'] = np.mean(energies)
            patterns['best_practices'].append(f"Energy level: {np.mean(energies):.1f}/10")
        
        print(f"   ✓ Popular Genres: {', '.join(patterns['common_genres'][:3])}")
        print(f"   ✓ Tempo Sweet Spot: {patterns['average_tempo']:.0f} BPM")
        print(f"   ✓ Popular Moods: {', '.join(patterns['common_moods'][:3])}")
        print(f"   ✓ Energy Level: {patterns['average_energy']:.1f}/10")
        
        return patterns
    
    def _analyze_visual_patterns(self, videos: List[Dict]) -> Dict:
        """Analyze common visual characteristics from successful videos."""
        
        print("\n📹 Analyzing Visual Patterns...")
        
        patterns = {
            "average_duration": 0,
            "common_styles": [],
            "common_elements": [],
            "best_practices": []
        }
        
        durations = []
        
        for video in videos:
            if video.get('duration'):
                durations.append(video['duration'])
        
        if durations:
            patterns['average_duration'] = np.mean(durations)
            patterns['best_practices'].append(f"Optimal duration: {int(np.mean(durations))} seconds")
        
        print(f"   ✓ Optimal Duration: {patterns['average_duration']:.0f} seconds")
        
        return patterns
    
    def _analyze_engagement_patterns(self, videos: List[Dict]) -> Dict:
        """Analyze engagement metrics from successful videos."""
        
        print("\n📊 Analyzing Engagement Patterns...")
        
        patterns = {
            "average_views": 0,
            "view_ranges": [],
            "best_practices": []
        }
        
        views = []
        
        for video in videos:
            if video.get('view_count'):
                views.append(video['view_count'])
        
        if views:
            patterns['average_views'] = np.mean(views)
            patterns['best_practices'].append(f"These videos average {int(np.mean(views)):,} views")
        
        if views:
            print(f"   ✓ Average Views: {int(np.mean(views)):,}")
        
        return patterns
    
    def _generate_recommendations(self,
                                  your_video: Dict,
                                  audio_patterns: Dict,
                                  music_patterns: Dict,
                                  visual_patterns: Dict,
                                  engagement_patterns: Dict) -> Dict:
        """
        Generate specific recommendations by comparing your video to success patterns.
        """
        
        recommendations = {
            "audio_improvements": [],
            "music_improvements": [],
            "visual_improvements": [],
            "overall_score": 0,
            "priority_actions": [],
            "nca_toolkit_ready": {},
            "detected_flaws": [],  # Raw flaws from analysis
            "all_suggestions": []  # All suggestions including basic analysis
        }
        
        # Add basic flaws and suggestions from analyzers
        if your_video.get('all_flaws'):
            recommendations['detected_flaws'] = your_video['all_flaws']
            
            # Convert flaws to improvement items
            for flaw in your_video['all_flaws']:
                flaw_text = flaw if isinstance(flaw, str) else str(flaw)
                
                # Categorize by keywords
                if any(keyword in flaw_text.lower() for keyword in ['audio', 'volume', 'noise', 'speech', 'sound', 'voice']):
                    recommendations['audio_improvements'].append({
                        "issue": flaw_text,
                        "current": "Detected issue",
                        "target": "Fix required",
                        "action": "Address this issue in your video",
                        "priority": "high",
                        "source": "basic_analysis"
                    })
                elif any(keyword in flaw_text.lower() for keyword in ['music', 'tempo', 'beat', 'rhythm']):
                    recommendations['music_improvements'].append({
                        "issue": flaw_text,
                        "current": "Detected issue",
                        "target": "Fix required",
                        "action": "Address this issue in your video",
                        "priority": "medium",
                        "source": "basic_analysis"
                    })
                else:
                    recommendations['visual_improvements'].append({
                        "issue": flaw_text,
                        "current": "Detected issue",
                        "target": "Fix required",
                        "action": "Address this issue in your video",
                        "priority": "medium",
                        "source": "basic_analysis"
                    })
        
        if your_video.get('all_suggestions'):
            recommendations['all_suggestions'] = your_video['all_suggestions']
        
        # Audio recommendations (from comparison with similar videos)
        your_audio = your_video.get('audio_analysis', {})
        
        if audio_patterns['average_speech_clarity'] > 0:
            # Extract your video's speech clarity (handle nested dict)
            your_clarity_raw = your_audio.get('speech_clarity', 0)
            if isinstance(your_clarity_raw, dict):
                your_clarity = your_clarity_raw.get('score', 0)
            else:
                your_clarity = your_clarity_raw if your_clarity_raw else 0
            
            if your_clarity < audio_patterns['average_speech_clarity']:
                gap = audio_patterns['average_speech_clarity'] - your_clarity
                recommendations['audio_improvements'].append({
                    "issue": "Speech clarity below benchmark",
                    "current": f"{your_clarity:.1f}%",
                    "target": f"{audio_patterns['average_speech_clarity']:.1f}%",
                    "gap": f"{gap:.1f}%",
                    "action": "Use noise reduction and vocal enhancement in NCA toolkit",
                    "priority": "high" if gap > 20 else "medium"
                })
        
        if audio_patterns['average_volume_level'] != 0:
            # Extract your video's volume level (handle nested dict)
            your_volume_raw = your_audio.get('volume_level') or your_audio.get('volume_consistency')
            if isinstance(your_volume_raw, dict):
                your_volume = your_volume_raw.get('average_db') or your_volume_raw.get('level', -16)
            else:
                your_volume = your_volume_raw if your_volume_raw else -16
            
            if abs(your_volume - audio_patterns['average_volume_level']) > 3:
                recommendations['audio_improvements'].append({
                    "issue": "Volume level not optimized",
                    "current": f"{your_volume:.1f} dB",
                    "target": f"{audio_patterns['average_volume_level']:.1f} dB",
                    "action": "Apply volume normalization to match industry standard",
                    "priority": "medium"
                })
        
        # Music recommendations
        your_music = your_video.get('music_analysis', {})
        
        if music_patterns['average_tempo'] > 0:
            your_tempo = your_music.get('tempo', 0)
            if abs(your_tempo - music_patterns['average_tempo']) > 15:
                recommendations['music_improvements'].append({
                    "issue": "Music tempo doesn't match successful videos",
                    "current": f"{your_tempo:.0f} BPM",
                    "target": f"{music_patterns['average_tempo']:.0f} BPM",
                    "action": f"Use music in {int(music_patterns['average_tempo'] - 10)}-{int(music_patterns['average_tempo'] + 10)} BPM range",
                    "priority": "high"
                })
        
        if music_patterns['common_genres']:
            your_genre = your_music.get('genre', 'Unknown')
            if your_genre not in music_patterns['common_genres']:
                recommendations['music_improvements'].append({
                    "issue": "Music genre doesn't match top performers",
                    "current": your_genre,
                    "target": f"{', '.join(music_patterns['common_genres'][:2])}",
                    "action": f"Consider switching to {music_patterns['common_genres'][0]} music",
                    "priority": "medium"
                })
        
        if music_patterns['average_energy'] > 0:
            your_energy = your_music.get('energy', 0)
            if abs(your_energy - music_patterns['average_energy']) > 2:
                recommendations['music_improvements'].append({
                    "issue": "Music energy level mismatch",
                    "current": f"{your_energy:.1f}/10",
                    "target": f"{music_patterns['average_energy']:.1f}/10",
                    "action": "Adjust music energy to match successful videos",
                    "priority": "medium"
                })
        
        # Visual recommendations
        your_quality = your_video.get('quality_analysis', {})
        
        if visual_patterns['average_duration'] > 0:
            your_duration = your_video.get('duration', 0)
            if abs(your_duration - visual_patterns['average_duration']) > 10:
                recommendations['visual_improvements'].append({
                    "issue": "Video duration not optimal",
                    "current": f"{your_duration:.0f} seconds",
                    "target": f"{visual_patterns['average_duration']:.0f} seconds",
                    "action": "Trim or extend video to optimal length",
                    "priority": "low"
                })
        
        # Calculate overall score
        total_issues = (
            len(recommendations['audio_improvements']) +
            len(recommendations['music_improvements']) +
            len(recommendations['visual_improvements'])
        )
        
        if total_issues == 0:
            recommendations['overall_score'] = 100
        else:
            # Penalize based on priority
            high_priority = sum(1 for cat in ['audio_improvements', 'music_improvements', 'visual_improvements']
                              for item in recommendations[cat] if item.get('priority') == 'high')
            medium_priority = sum(1 for cat in ['audio_improvements', 'music_improvements', 'visual_improvements']
                                for item in recommendations[cat] if item.get('priority') == 'medium')
            low_priority = sum(1 for cat in ['audio_improvements', 'music_improvements', 'visual_improvements']
                             for item in recommendations[cat] if item.get('priority') == 'low')
            
            penalty = (high_priority * 15) + (medium_priority * 10) + (low_priority * 5)
            recommendations['overall_score'] = max(0, 100 - penalty)
        
        # Priority actions (top 3 most important)
        all_issues = []
        for category in ['audio_improvements', 'music_improvements', 'visual_improvements']:
            for issue in recommendations[category]:
                if issue.get('priority') == 'high':
                    all_issues.append(issue)
        
        recommendations['priority_actions'] = all_issues[:3]
        
        # Extract current values from your video
        your_clarity_raw = your_audio.get('speech_clarity', 0)
        current_clarity = your_clarity_raw.get('score', 0) if isinstance(your_clarity_raw, dict) else (your_clarity_raw or 0)
        
        your_volume_raw = your_audio.get('volume_level') or your_audio.get('volume_consistency')
        current_volume = (your_volume_raw.get('average_db') or your_volume_raw.get('level', -16)) if isinstance(your_volume_raw, dict) else (your_volume_raw or -16)
        
        your_noise_raw = your_audio.get('noise_level') or your_audio.get('background_noise')
        current_noise = (your_noise_raw.get('level') or your_noise_raw.get('noise_floor_db', -40)) if isinstance(your_noise_raw, dict) else (your_noise_raw or -40)
        
        current_tempo = your_music.get('tempo', 0)
        current_genre = your_music.get('genre', 'Unknown')
        current_mood = your_music.get('mood_tags', [])
        current_energy = your_music.get('energy', 0)
        current_duration = your_video.get('duration', 0)
        
        # NCA Toolkit Ready Data (with BOTH current and target values)
        recommendations['nca_toolkit_ready'] = {
            # Audio data
            "current_audio_clarity": float(current_clarity),
            "target_audio_clarity": float(audio_patterns.get('average_speech_clarity', 0)),
            "current_volume_db": float(current_volume),
            "target_volume_db": float(audio_patterns.get('average_volume_level', 0)),
            "current_noise_level": float(current_noise),
            "target_noise_level": float(audio_patterns.get('average_noise_level', 0)),
            
            # Music data
            "current_music_tempo": float(current_tempo),
            "target_music_tempo": float(music_patterns.get('average_tempo', 0)),
            "current_genre": current_genre,
            "recommended_genres": music_patterns.get('common_genres', []),
            "current_moods": current_mood if isinstance(current_mood, list) else [current_mood] if current_mood else [],
            "recommended_moods": music_patterns.get('common_moods', []),
            "current_energy_level": float(current_energy),
            "target_energy_level": float(music_patterns.get('average_energy', 0)),
            
            # Visual data
            "current_duration": float(current_duration),
            "optimal_duration": float(visual_patterns.get('average_duration', 0))
        }
        
        return recommendations
    
    def _print_recommendations(self, recommendations: Dict):
        """Print recommendations in a user-friendly format."""
        
        print(f"\n{'='*80}")
        print(f"🎯 QUALITY ENHANCEMENT RECOMMENDATIONS")
        print(f"{'='*80}")
        print(f"\n📊 Overall Quality Score: {recommendations['overall_score']}/100")
        
        if recommendations['overall_score'] >= 90:
            print("   ✅ Your video quality matches top performers!")
        elif recommendations['overall_score'] >= 75:
            print("   ⚠️ Good quality, but room for improvement")
        else:
            print("   ❌ Significant improvements needed to match top performers")
        
        # Print priority actions
        if recommendations['priority_actions']:
            print(f"\n🚨 TOP PRIORITY ACTIONS:")
            for i, action in enumerate(recommendations['priority_actions'], 1):
                print(f"\n   {i}. {action['issue']}")
                print(f"      Current: {action['current']}")
                print(f"      Target: {action['target']}")
                print(f"      Action: {action['action']}")
        
        # Audio improvements
        if recommendations['audio_improvements']:
            print(f"\n🎵 AUDIO IMPROVEMENTS ({len(recommendations['audio_improvements'])} issues):")
            for issue in recommendations['audio_improvements']:
                print(f"   • {issue['issue']}")
                print(f"     Current: {issue['current']} → Target: {issue['target']}")
                print(f"     ✓ {issue['action']}")
        
        # Music improvements
        if recommendations['music_improvements']:
            print(f"\n🎼 MUSIC IMPROVEMENTS ({len(recommendations['music_improvements'])} issues):")
            for issue in recommendations['music_improvements']:
                print(f"   • {issue['issue']}")
                print(f"     Current: {issue['current']} → Target: {issue['target']}")
                print(f"     ✓ {issue['action']}")
        
        # Visual improvements
        if recommendations['visual_improvements']:
            print(f"\n📹 VISUAL IMPROVEMENTS ({len(recommendations['visual_improvements'])} issues):")
            for issue in recommendations['visual_improvements']:
                print(f"   • {issue['issue']}")
                print(f"     Current: {issue['current']} → Target: {issue['target']}")
                print(f"     ✓ {issue['action']}")
        
        # Show detected flaws summary
        if recommendations.get('detected_flaws'):
            print(f"\n⚠️ DETECTED FLAWS FROM BASIC ANALYSIS ({len(recommendations['detected_flaws'])} total):")
            for i, flaw in enumerate(recommendations['detected_flaws'][:5], 1):
                print(f"   {i}. {flaw}")
            if len(recommendations['detected_flaws']) > 5:
                print(f"   ... and {len(recommendations['detected_flaws']) - 5} more flaws")
        
        # Show suggestions summary
        if recommendations.get('all_suggestions'):
            print(f"\n💡 ALL SUGGESTIONS ({len(recommendations['all_suggestions'])} total):")
            for i, suggestion in enumerate(recommendations['all_suggestions'][:5], 1):
                print(f"   {i}. {suggestion}")
            if len(recommendations['all_suggestions']) > 5:
                print(f"   ... and {len(recommendations['all_suggestions']) - 5} more suggestions")
        
        print(f"\n{'='*80}")
        print(f"📦 NCA TOOLKIT READY DATA (Current → Target)")
        print(f"{'='*80}")
        nca = recommendations['nca_toolkit_ready']
        
        print(f"   🎵 Audio Metrics:")
        print(f"   • Speech Clarity:  {nca['current_audio_clarity']:.1f}% → {nca['target_audio_clarity']:.1f}%")
        print(f"   • Volume Level:    {nca['current_volume_db']:.1f} dB → {nca['target_volume_db']:.1f} dB")
        print(f"   • Noise Level:     {nca['current_noise_level']:.1f} dB → {nca['target_noise_level']:.1f} dB")
        
        print(f"\n   🎼 Music Metrics:")
        print(f"   • Tempo:           {nca['current_music_tempo']:.0f} BPM → {nca['target_music_tempo']:.0f} BPM")
        print(f"   • Genre:           {nca.get('current_genre', 'Unknown')} → {', '.join(nca['recommended_genres'][:2]) if nca['recommended_genres'] else 'N/A'}")
        
        current_moods_str = ', '.join(nca.get('current_moods', [])[:2]) if nca.get('current_moods') else 'None'
        target_moods_str = ', '.join(nca['recommended_moods'][:2]) if nca['recommended_moods'] else 'N/A'
        print(f"   • Moods:           {current_moods_str} → {target_moods_str}")
        print(f"   • Energy:          {nca['current_energy_level']:.1f}/10 → {nca['target_energy_level']:.1f}/10")
        
        print(f"\n   📹 Visual Metrics:")
        print(f"   • Duration:        {nca['current_duration']:.0f}s → {nca['optimal_duration']:.0f}s")
        
        print(f"\n{'='*80}")
    
    def export_for_nca_toolkit(self, recommendations: Dict, output_file: str = "nca_enhancement_data.json"):
        """
        Export recommendations in a format ready for NCA Toolkit.
        
        Args:
            recommendations: Enhancement recommendations
            output_file: Output JSON file path
        """
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(recommendations, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 NCA Toolkit data exported to: {output_file}")
        return output_file


def generate_enhancement_recommendations(
    your_video_analysis: Dict,
    similar_videos: List[Dict],
    export_for_nca: bool = True
) -> Dict:
    """
    Main function to generate quality enhancement recommendations.
    
    Args:
        your_video_analysis: Complete analysis of your video
        similar_videos: List of similar high-performing videos
        export_for_nca: Whether to export data for NCA Toolkit
        
    Returns:
        Dict with recommendations
    """
    
    advisor = QualityEnhancementAdvisor()
    recommendations = advisor.analyze_success_patterns(your_video_analysis, similar_videos)
    
    if export_for_nca and recommendations.get('nca_toolkit_ready'):
        advisor.export_for_nca_toolkit(recommendations)
    
    return recommendations

