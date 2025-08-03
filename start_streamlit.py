#!/usr/bin/env python3
"""
Start script for YouTube AI Agent Streamlit Frontend
"""

import subprocess
import sys
import requests
import time

def check_api_running():
    """Check if the FastAPI backend is running."""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def main():
    print("🚀 Starting YouTube AI Agent Streamlit Frontend")
    print("=" * 50)
    
    # Check if FastAPI backend is running
    if not check_api_running():
        print("⚠️  WARNING: FastAPI backend is not running!")
        print("📌 Please start the API server first:")
        print("   python start_api.py")
        print()
        
        response = input("Continue anyway? (y/n): ").lower().strip()
        if response != 'y':
            print("👋 Goodbye!")
            return
    else:
        print("✅ FastAPI backend is running")
    
    print("🌐 Starting Streamlit app...")
    print("📱 App will be available at: http://localhost:8501")
    print("🔄 Auto-reload enabled for development")
    print()
    
    try:
        # Start Streamlit
        subprocess.run([
            "uv", "run", "streamlit", "run", 
            "streamlit_app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--browser.gatherUsageStats=false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Streamlit app stopped")
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")

if __name__ == "__main__":
    main() 