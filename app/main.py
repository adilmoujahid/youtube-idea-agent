"""FastAPI application for YouTube AI Agent API."""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from typing import Dict, Any
import traceback

from .config import settings
from .models import (
    AnalysisRequest, IdeaGenerationRequest,
    YouTubeAgentResult, VideoIdeaGenerationResult
)
from .agent import run_youtube_analysis, run_video_idea_generation

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "YouTube AI Agent API",
        "version": settings.API_VERSION,
        "description": settings.API_DESCRIPTION,
        "endpoints": {
            "analysis": "/analyze",
            "video_ideas": "/generate-ideas",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Basic validation that required environment variables are present
        if not settings.YOUTUBE_API_KEY:
            raise ValueError("YouTube API key not configured")
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")
        
        return {
            "status": "healthy",
            "version": settings.API_VERSION,
            "services": {
                "youtube_api": "configured",
                "openai_api": "configured"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

@app.post("/analyze", response_model=YouTubeAgentResult)
async def analyze_youtube_topic(request: AnalysisRequest):
    """
    Analyze a YouTube topic and provide insights.
    
    This endpoint performs comprehensive YouTube analysis including:
    - Query generation and video search
    - Content pattern analysis
    - Competition analysis
    - Strategic recommendations
    
    Returns structured insights about the topic.
    """
    try:
        logger.info(f"Starting YouTube analysis for topic: {request.topic}")
        
        # Run the analysis
        result = run_youtube_analysis(request.topic)
        
        logger.info(f"Analysis completed successfully for topic: {request.topic}")
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing topic '{request.topic}': {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Return detailed error for debugging
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Analysis failed",
                "message": str(e),
                "topic": request.topic
            }
        )

@app.post("/generate-ideas", response_model=VideoIdeaGenerationResult)
async def generate_video_ideas(request: IdeaGenerationRequest):
    """
    Generate video ideas based on YouTube analysis.
    
    This endpoint performs comprehensive analysis and generates video ideas:
    - Complete YouTube topic analysis
    - AI-powered video idea generation
    - Idea criticism and refinement
    - Strategic insights and recommendations
    
    Returns structured video ideas with analysis insights.
    """
    try:
        logger.info(f"Starting video idea generation for topic: {request.topic}")
        logger.info(f"Parameters: {request.number_of_ideas} ideas, instructions: {request.instructions}")
        
        # Run the extended analysis with idea generation
        result = run_video_idea_generation(
            topic=request.topic,
            number_of_ideas=request.number_of_ideas,
            instructions=request.instructions
        )
        
        logger.info(f"Video idea generation completed successfully for topic: {request.topic}")
        logger.info(f"Generated {len(result.refined_ideas)} refined ideas")
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating ideas for topic '{request.topic}': {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Return detailed error for debugging
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Video idea generation failed",
                "message": str(e),
                "topic": request.topic,
                "parameters": {
                    "number_of_ideas": request.number_of_ideas,
                    "instructions": request.instructions
                }
            }
        )

@app.get("/topics/{topic}/quick-analysis")
async def quick_topic_analysis(topic: str):
    """
    Quick analysis endpoint for simple topic insights.
    
    Provides a simplified version of the analysis for faster responses.
    """
    try:
        logger.info(f"Starting quick analysis for topic: {topic}")
        
        # Run basic analysis (you could create a simplified version)
        result = run_youtube_analysis(topic)
        
        # Return simplified response
        quick_result = {
            "topic": result.original_topic,
            "total_videos_analyzed": result.summary_statistics.get("total_videos_analyzed", 0),
            "avg_views": result.summary_statistics.get("avg_views_per_video", 0),
            "optimal_duration": result.content_insights.optimal_duration_range,
            "top_recommendations": result.recommendations[:3],
            "market_saturation": result.competition_analysis.market_saturation,
            "opportunity_gaps": result.competition_analysis.opportunity_gaps[:3]
        }
        
        logger.info(f"Quick analysis completed for topic: {topic}")
        return quick_result
        
    except Exception as e:
        logger.error(f"Error in quick analysis for topic '{topic}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Quick analysis failed",
                "message": str(e),
                "topic": topic
            }
        )

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {str(exc)}")
    logger.error(f"Request: {request.url}")
    logger.error(f"Traceback: {traceback.format_exc()}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "request_url": str(request.url)
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 