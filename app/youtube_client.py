"""YouTube API client for video analysis."""

import re
from typing import List, Dict, Any
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .config import settings
from .models import VideoAnalysis, QueryAnalysis

class YouTubeClient:
    """Client for interacting with YouTube API."""
    
    def __init__(self):
        """Initialize YouTube client."""
        self.youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)
    
    def parse_duration(self, duration_str: str) -> int:
        """Parse YouTube duration format (PT#M#S) to seconds."""
        if not duration_str.startswith('PT'):
            return 0
        
        duration_str = duration_str[2:]
        hours = minutes = seconds = 0
        
        if 'H' in duration_str:
            hours_match = re.search(r'(\d+)H', duration_str)
            if hours_match:
                hours = int(hours_match.group(1))
                duration_str = duration_str.replace(hours_match.group(0), '')
        
        if 'M' in duration_str:
            minutes_match = re.search(r'(\d+)M', duration_str)
            if minutes_match:
                minutes = int(minutes_match.group(1))
                duration_str = duration_str.replace(minutes_match.group(0), '')
        
        if 'S' in duration_str:
            seconds_match = re.search(r'(\d+)S', duration_str)
            if seconds_match:
                seconds = int(seconds_match.group(1))
        
        return hours * 3600 + minutes * 60 + seconds

    def search_youtube_videos(self, topic: str, max_results: int = 25) -> List[Dict[str, Any]]:
        """Search YouTube for videos on a specific topic."""
        try:
            search_response = self.youtube.search().list(
                q=topic,
                part='id,snippet',
                type='video',
                maxResults=max_results,
                order='relevance'
            ).execute()
            
            videos = []
            for item in search_response['items']:
                videos.append({
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'channel_id': item['snippet']['channelId'],
                    'channel_title': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt']
                })
            
            return videos
            
        except HttpError as e:
            print(f"YouTube API error: {e}")
            raise

    def get_video_details(self, video_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """Get detailed information for a list of video IDs."""
        try:
            video_details = {}
            batch_size = 50
            
            for i in range(0, len(video_ids), batch_size):
                batch_ids = video_ids[i:i + batch_size]
                
                videos_response = self.youtube.videos().list(
                    part='statistics,contentDetails',
                    id=','.join(batch_ids)
                ).execute()
                
                for item in videos_response['items']:
                    video_id = item['id']
                    video_details[video_id] = {
                        'view_count': int(item['statistics'].get('viewCount', 0)),
                        'duration': item['contentDetails']['duration']
                    }
            
            return video_details
            
        except HttpError as e:
            print(f"YouTube API error: {e}")
            raise

    def get_channel_details(self, channel_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """Get channel statistics for a list of channel IDs."""
        try:
            channel_details = {}
            batch_size = 50
            
            for i in range(0, len(channel_ids), batch_size):
                batch_ids = channel_ids[i:i + batch_size]
                
                channels_response = self.youtube.channels().list(
                    part='statistics',
                    id=','.join(batch_ids)
                ).execute()
                
                for item in channels_response['items']:
                    channel_id = item['id']
                    channel_details[channel_id] = {
                        'subscriber_count': int(item['statistics'].get('subscriberCount', 0))
                    }
            
            return channel_details
            
        except HttpError as e:
            print(f"YouTube API error: {e}")
            raise

    def analyze_single_query(self, query: str, max_results: int = 25) -> QueryAnalysis:
        """Analyze YouTube videos for a single search query."""
        # Search for videos
        videos = self.search_youtube_videos(query, max_results)
        if not videos:
            return QueryAnalysis(
                query=query,
                total_videos=0,
                avg_views=0,
                avg_duration_seconds=0,
                avg_subscriber_count=0,
                avg_view_to_subscriber_ratio=0,
                top_videos=[]
            )
        
        # Get video and channel details
        video_ids = [video['video_id'] for video in videos]
        video_details = self.get_video_details(video_ids)
        
        channel_ids = list(set(video['channel_id'] for video in videos))
        channel_details = self.get_channel_details(channel_ids)
        
        # Create VideoAnalysis objects
        video_analyses = []
        
        for video in videos:
            video_id = video['video_id']
            channel_id = video['channel_id']
            
            if video_id not in video_details or channel_id not in channel_details:
                continue
                
            video_info = video_details[video_id]
            channel_info = channel_details[channel_id]
            
            subscriber_count = channel_info['subscriber_count']
            view_count = video_info['view_count']
            
            view_to_subscriber_ratio = view_count / subscriber_count if subscriber_count > 0 else 0.0
            duration_seconds = self.parse_duration(video_info['duration'])
            
            video_analysis = VideoAnalysis(
                video_id=video_id,
                title=video['title'],
                channel_title=video['channel_title'],
                view_count=view_count,
                subscriber_count=subscriber_count,
                duration_seconds=duration_seconds,
                view_to_subscriber_ratio=view_to_subscriber_ratio,
                published_at=video['published_at'],
                youtube_url=f"https://www.youtube.com/watch?v={video_id}"
            )
            
            video_analyses.append(video_analysis)
        
        # Calculate averages
        if video_analyses:
            avg_views = sum(v.view_count for v in video_analyses) / len(video_analyses)
            avg_duration = sum(v.duration_seconds for v in video_analyses) / len(video_analyses)
            avg_subscribers = sum(v.subscriber_count for v in video_analyses) / len(video_analyses)
            avg_ratio = sum(v.view_to_subscriber_ratio for v in video_analyses) / len(video_analyses)
            
            # Get top 5 videos by view count
            top_videos = sorted(video_analyses, key=lambda x: x.view_count, reverse=True)[:5]
        else:
            avg_views = avg_duration = avg_subscribers = avg_ratio = 0
            top_videos = []
        
        return QueryAnalysis(
            query=query,
            total_videos=len(video_analyses),
            avg_views=avg_views,
            avg_duration_seconds=avg_duration,
            avg_subscriber_count=avg_subscribers,
            avg_view_to_subscriber_ratio=avg_ratio,
            top_videos=top_videos
        )

# Global client instance
youtube_client = YouTubeClient() 