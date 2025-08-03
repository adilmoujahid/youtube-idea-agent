#!/usr/bin/env python3
"""
Start both FastAPI backend and Streamlit frontend
"""

import subprocess
import sys
import time
import threading
import signal
import os
from app.config import settings

def start_fastapi():
    """Start the FastAPI backend server."""
    print("🚀 Starting FastAPI backend...")
    try:
        # Validate environment variables
        if not settings.YOUTUBE_API_KEY:
            print("❌ ERROR: YOUTUBE_API_KEY not found in environment variables!")
            return False
            
        if not settings.OPENAI_API_KEY:
            print("❌ ERROR: OPENAI_API_KEY not found in environment variables!")
            return False
        
        # Start FastAPI server
        subprocess.run([
            "uv", "run", "uvicorn", 
            "app.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
        
    except Exception as e:
        print(f"❌ Error starting FastAPI: {e}")
        return False

def start_streamlit():
    """Start the Streamlit frontend."""
    print("🎨 Starting Streamlit frontend...")
    try:
        # Wait a bit for FastAPI to start
        time.sleep(3)
        
        subprocess.run([
            "uv", "run", "streamlit", "run", 
            "streamlit_app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--browser.gatherUsageStats=false"
        ])
        
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")

def main():
    print("🚀 YouTube AI Agent - Full Stack Startup")
    print("=" * 50)
    print("🔧 Starting both FastAPI backend and Streamlit frontend...")
    print()
    print("📱 Services will be available at:")
    print("   • FastAPI Backend: http://localhost:8000")
    print("   • API Documentation: http://localhost:8000/docs")
    print("   • Streamlit Frontend: http://localhost:8501")
    print()
    print("⚠️  Press Ctrl+C to stop both services")
    print("=" * 50)
    print()
    
    try:
        # Start FastAPI in a separate thread
        fastapi_thread = threading.Thread(target=start_fastapi, daemon=True)
        fastapi_thread.start()
        
        # Wait a moment for FastAPI to initialize
        time.sleep(5)
        
        # Start Streamlit in the main thread
        start_streamlit()
        
    except KeyboardInterrupt:
        print("\n")
        print("🛑 Shutting down services...")
        print("👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 