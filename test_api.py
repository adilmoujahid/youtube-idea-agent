#!/usr/bin/env python3
"""
Test script for YouTube AI Agent API
"""

import requests
import json
import time

API_BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Health check passed: {result['status']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_basic_analysis():
    """Test the basic YouTube analysis endpoint."""
    print("\n📊 Testing basic analysis endpoint...")
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/analyze",
            json={"topic": "machine learning"},
            timeout=120  # 2 minute timeout
        )
        
        if response.status_code == 200:
            result = response.json()
            duration = time.time() - start_time
            
            print(f"✅ Analysis completed in {duration:.1f} seconds")
            print(f"   📹 Videos analyzed: {result['summary_statistics'].get('total_videos_analyzed', 0)}")
            print(f"   🔍 Queries generated: {len(result['generated_queries'])}")
            print(f"   💡 Recommendations: {len(result['recommendations'])}")
            print(f"   ⏱️  Optimal duration: {result['content_insights']['optimal_duration_range']}")
            return True
        else:
            error_detail = response.json() if response.headers.get('content-type') == 'application/json' else response.text
            print(f"❌ Analysis failed: {response.status_code}")
            print(f"   Error: {error_detail}")
            return False
            
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return False

def test_video_idea_generation():
    """Test the video idea generation endpoint."""
    print("\n💡 Testing video idea generation endpoint...")
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/generate-ideas",
            json={
                "topic": "Python programming",
                "number_of_ideas": 3,
                "instructions": "beginner-friendly tutorials"
            },
            timeout=180  # 3 minute timeout
        )
        
        if response.status_code == 200:
            result = response.json()
            duration = time.time() - start_time
            
            print(f"✅ Idea generation completed in {duration:.1f} seconds")
            print(f"   📹 Videos analyzed: {result['summary_statistics'].get('total_videos_analyzed', 0)}")
            print(f"   💡 Ideas generated: {len(result['initial_ideas'])}")
            print(f"   ✨ Ideas refined: {len(result['refined_ideas'])}")
            print(f"   📊 Average criticism score: {sum(c['overall_score'] for c in result['idea_criticisms']) / len(result['idea_criticisms']):.1f}/10")
            
            # Show the first refined idea
            if result['refined_ideas']:
                first_idea = result['refined_ideas'][0]
                print(f"\n   📝 Sample idea:")
                print(f"      Title: {first_idea['title']}")
                print(f"      Length: {first_idea['recommended_length_minutes']} minutes")
                print(f"      Type: {first_idea['content_type']}")
            
            return True
        else:
            error_detail = response.json() if response.headers.get('content-type') == 'application/json' else response.text
            print(f"❌ Idea generation failed: {response.status_code}")
            print(f"   Error: {error_detail}")
            return False
            
    except Exception as e:
        print(f"❌ Idea generation error: {e}")
        return False

def test_quick_analysis():
    """Test the quick analysis endpoint."""
    print("\n⚡ Testing quick analysis endpoint...")
    try:
        start_time = time.time()
        response = requests.get(
            f"{API_BASE_URL}/topics/data%20science/quick-analysis",
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            duration = time.time() - start_time
            
            print(f"✅ Quick analysis completed in {duration:.1f} seconds")
            print(f"   📹 Videos analyzed: {result['total_videos_analyzed']}")
            print(f"   📊 Average views: {result['avg_views']:,.0f}")
            print(f"   ⏱️  Optimal duration: {result['optimal_duration']}")
            print(f"   💡 Top recommendations: {len(result['top_recommendations'])}")
            return True
        else:
            error_detail = response.json() if response.headers.get('content-type') == 'application/json' else response.text
            print(f"❌ Quick analysis failed: {response.status_code}")
            print(f"   Error: {error_detail}")
            return False
            
    except Exception as e:
        print(f"❌ Quick analysis error: {e}")
        return False

def main():
    """Run all API tests."""
    print("🧪 YouTube AI Agent API Test Suite")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        if response.status_code != 200:
            print("❌ API server is not responding. Please start the server with:")
            print("   python start_api.py")
            return
    except Exception as e:
        print("❌ Cannot connect to API server. Please start the server with:")
        print("   python start_api.py")
        print(f"   Error: {e}")
        return
    
    print("✅ API server is running")
    
    # Run tests
    tests = [
        ("Health Check", test_health_check),
        ("Basic Analysis", test_basic_analysis),
        ("Video Idea Generation", test_video_idea_generation),
        ("Quick Analysis", test_quick_analysis),
    ]
    
    results = []
    total_start_time = time.time()
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        result = test_func()
        results.append((test_name, result))
    
    total_duration = time.time() - total_start_time
    
    # Summary
    print(f"\n{'='*50}")
    print("📋 TEST SUMMARY")
    print(f"{'='*50}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<25} {status}")
    
    print(f"\nTotal time: {total_duration:.1f} seconds")
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed! API is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")
        print("Common issues:")
        print("- API keys not configured in .env file")
        print("- YouTube API quota exceeded")
        print("- OpenAI API key invalid or quota exceeded")
        print("- Network connectivity issues")

if __name__ == "__main__":
    main() 