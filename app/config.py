"""Configuration settings for the YouTube AI Agent API."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings."""
    
    # API Keys
    YOUTUBE_API_KEY: str = os.getenv('YOUTUBE_API_KEY')
    OPENAI_API_KEY: str = os.getenv('OPENAI_API_KEY')
    
    # API Configuration
    API_TITLE: str = "YouTube AI Agent API"
    API_DESCRIPTION: str = "AI-powered YouTube content analysis and video idea generation"
    API_VERSION: str = "1.0.0"
    
    # Model Configuration
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_TEMPERATURE: float = 0.7
    
    # YouTube API Configuration
    DEFAULT_MAX_RESULTS: int = 25
    
    def __post_init__(self):
        """Validate required settings."""
        if not self.YOUTUBE_API_KEY:
            raise ValueError("YOUTUBE_API_KEY not found in environment variables")
        if not self.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

# Global settings instance
settings = Settings() 