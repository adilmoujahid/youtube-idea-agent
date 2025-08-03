#!/usr/bin/env python3
"""
Start script for YouTube AI Agent API
"""

import uvicorn
from app.config import settings

if __name__ == "__main__":
    print(f"🚀 Starting {settings.API_TITLE} v{settings.API_VERSION}")
    print(f"📖 Description: {settings.API_DESCRIPTION}")
    print("🌐 Server will be available at: http://localhost:8000")
    print("📚 API Documentation at: http://localhost:8000/docs")
    print("🔄 Auto-reload enabled for development")
    print()
    
    # Validate environment variables
    try:
        if not settings.YOUTUBE_API_KEY:
            print("❌ ERROR: YOUTUBE_API_KEY not found in environment variables!")
            print("Please set your YouTube API key in the .env file")
            exit(1)
            
        if not settings.OPENAI_API_KEY:
            print("❌ ERROR: OPENAI_API_KEY not found in environment variables!")
            print("Please set your OpenAI API key in the .env file")
            exit(1)
            
        print("✅ API keys configured properly")
        print("🚀 Starting server...")
        print()
        
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        exit(1) 