"""Pydantic models for the YouTube AI Agent API."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

# Core Analysis Models

class VideoAnalysis(BaseModel):
    """Individual video analysis results."""
    video_id: str = Field(description="YouTube video ID")
    title: str = Field(description="Video title")
    channel_title: str = Field(description="Channel name")
    view_count: int = Field(description="Number of views")
    subscriber_count: int = Field(description="Channel subscriber count")
    duration_seconds: int = Field(description="Video duration in seconds")
    view_to_subscriber_ratio: float = Field(description="Views divided by subscriber count")
    published_at: str = Field(description="Publication date")
    youtube_url: str = Field(description="Full YouTube URL")

class QueryAnalysis(BaseModel):
    """Analysis results for a single search query."""
    query: str = Field(description="Search query used")
    total_videos: int = Field(description="Number of videos analyzed")
    avg_views: float = Field(description="Average view count")
    avg_duration_seconds: float = Field(description="Average duration in seconds")
    avg_subscriber_count: float = Field(description="Average subscriber count")
    avg_view_to_subscriber_ratio: float = Field(description="Average view-to-subscriber ratio")
    top_videos: List[VideoAnalysis] = Field(description="Top 5 performing videos", max_items=5)

class ContentInsights(BaseModel):
    """AI-generated insights about content patterns."""
    optimal_duration_range: str = Field(description="Recommended duration range for videos")
    successful_topics: List[str] = Field(description="Topics/themes that perform well")
    format_recommendations: List[str] = Field(description="Recommended video formats/styles")
    audience_engagement_patterns: str = Field(description="Patterns in audience engagement")
    content_strategy_tips: List[str] = Field(description="Actionable content strategy recommendations")

class CompetitionAnalysis(BaseModel):
    """Analysis of competitive landscape."""
    market_saturation: str = Field(description="Assessment of market saturation level")
    opportunity_gaps: List[str] = Field(description="Identified content gaps/opportunities")
    top_performing_channels: List[str] = Field(description="Most successful channels in this space")
    viral_potential_indicators: List[str] = Field(description="Characteristics of viral content")

class YouTubeAgentResult(BaseModel):
    """Complete structured output from the YouTube AI agent."""
    original_topic: str = Field(description="Original topic provided by user")
    generated_queries: List[str] = Field(description="AI-generated search query variations")
    query_analyses: List[QueryAnalysis] = Field(description="Analysis results for each query")
    content_insights: ContentInsights = Field(description="AI-generated content insights")
    competition_analysis: CompetitionAnalysis = Field(description="Competitive landscape analysis")
    summary_statistics: Dict[str, Any] = Field(description="Overall summary statistics")
    recommendations: List[str] = Field(description="Top actionable recommendations")

# Video Idea Generation Models

class VideoIdea(BaseModel):
    """Individual video idea with title, description, and recommended length."""
    title: str = Field(description="Engaging video title optimized for YouTube")
    description: str = Field(description="Detailed video description explaining the content")
    recommended_length_minutes: int = Field(description="Recommended video length in minutes")
    target_audience: str = Field(description="Primary target audience for this video")
    content_type: str = Field(description="Type of content (tutorial, review, explanation, etc.)")
    key_topics: List[str] = Field(description="Main topics/keywords covered in the video")

class VideoIdeasResponse(BaseModel):
    """Response model for video ideas generation."""
    ideas: List[VideoIdea] = Field(description="List of generated video ideas")

class IdeaCriticism(BaseModel):
    """Criticism and improvement suggestions for a video idea."""
    idea_index: int = Field(description="Index of the idea being criticized")
    title_feedback: str = Field(description="Feedback on the title effectiveness")
    description_feedback: str = Field(description="Feedback on the description quality")
    length_feedback: str = Field(description="Feedback on the recommended length")
    overall_score: int = Field(description="Overall score from 1-10", ge=1, le=10)
    improvement_suggestions: List[str] = Field(description="Specific suggestions for improvement")
    strengths: List[str] = Field(description="Strengths of the current idea")

class RefinedVideoIdea(VideoIdea):
    """Refined video idea after incorporating criticism."""
    original_title: str = Field(description="Original title before refinement")
    refinement_notes: str = Field(description="Notes explaining what was changed and why")
    criticism_addressed: List[str] = Field(description="List of criticism points that were addressed")

class VideoIdeaGenerationResult(BaseModel):
    """Complete result including original analysis and generated video ideas."""
    # Original analysis results
    original_topic: str = Field(description="Original topic provided by user")
    generated_queries: List[str] = Field(description="AI-generated search query variations")
    query_analyses: List[QueryAnalysis] = Field(description="Analysis results for each query")
    content_insights: ContentInsights = Field(description="AI-generated content insights")
    competition_analysis: CompetitionAnalysis = Field(description="Competitive landscape analysis")
    summary_statistics: Dict[str, Any] = Field(description="Overall summary statistics")
    recommendations: List[str] = Field(description="Top actionable recommendations")
    
    # Video idea generation results
    idea_generation_instructions: str = Field(description="Instructions provided for idea generation")
    number_of_ideas_requested: int = Field(description="Number of ideas that were requested")
    initial_ideas: List[VideoIdea] = Field(description="Initial generated video ideas")
    idea_criticisms: List[IdeaCriticism] = Field(description="AI criticism of each idea")
    refined_ideas: List[RefinedVideoIdea] = Field(description="Final refined video ideas")
    generation_insights: str = Field(description="Insights about the idea generation process")

# API Request Models

class AnalysisRequest(BaseModel):
    """Request model for basic YouTube analysis."""
    topic: str = Field(description="Topic to analyze", min_length=1, max_length=100)

class IdeaGenerationRequest(BaseModel):
    """Request model for video idea generation."""
    topic: str = Field(description="Topic to analyze", min_length=1, max_length=100)
    number_of_ideas: int = Field(description="Number of video ideas to generate", ge=1, le=10, default=5)
    instructions: str = Field(
        description="Instructions for idea generation (e.g., 'hands-on tutorials', 'domain specific use cases')",
        min_length=1,
        max_length=500,
        default="Generate diverse, engaging video ideas"
    ) 