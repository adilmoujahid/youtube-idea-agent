"""
Streamlit Frontend for YouTube AI Agent API
"""

import streamlit as st
import requests
import json
import time
import pandas as pd
from typing import Dict, Any, Optional

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="YouTube AI Agent",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

def check_api_connection() -> bool:
    """Check if the FastAPI backend is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def call_analyze_api(topic: str) -> Optional[Dict[str, Any]]:
    """Call the basic analysis API endpoint."""
    try:
        with st.spinner("🔍 Analyzing YouTube content... This may take 1-2 minutes."):
            response = requests.post(
                f"{API_BASE_URL}/analyze",
                json={"topic": topic},
                timeout=180
            )
            
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error {response.status_code}: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        st.error("⏰ Request timed out. The analysis is taking longer than expected.")
        return None
    except Exception as e:
        st.error(f"❌ Error calling API: {str(e)}")
        return None

def call_generate_ideas_api(topic: str, num_ideas: int, instructions: str) -> Optional[Dict[str, Any]]:
    """Call the video idea generation API endpoint."""
    try:
        with st.spinner("🧠 Generating video ideas... This may take 2-3 minutes."):
            response = requests.post(
                f"{API_BASE_URL}/generate-ideas",
                json={
                    "topic": topic,
                    "number_of_ideas": num_ideas,
                    "instructions": instructions
                },
                timeout=300
            )
            
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error {response.status_code}: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        st.error("⏰ Request timed out. The idea generation is taking longer than expected.")
        return None
    except Exception as e:
        st.error(f"❌ Error calling API: {str(e)}")
        return None

def display_youtube_results(data: Dict[str, Any]):
    """Display YouTube search and analysis results."""
    st.header("📊 YouTube Analysis Results")
    
    # Summary statistics
    stats = data.get("summary_statistics", {})
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Videos Analyzed", stats.get("total_videos_analyzed", 0))
    with col2:
        st.metric("Avg Views", f"{stats.get('avg_views_per_video', 0):,.0f}")
    with col3:
        st.metric("Avg Duration", f"{stats.get('avg_duration_seconds', 0)/60:.1f} min")
    with col4:
        st.metric("Top Video Views", f"{stats.get('top_video_views', 0):,.0f}")
    
    # Generated queries
    st.subheader("🔍 Search Query Variations")
    queries = data.get("generated_queries", [])
    for i, query in enumerate(queries, 1):
        st.write(f"{i}. `{query}`")
    
    # Query analysis results
    st.subheader("📈 Analysis by Query")
    query_analyses = data.get("query_analyses", [])
    
    if query_analyses:
        # Create a DataFrame for query results
        query_data = []
        for analysis in query_analyses:
            query_data.append({
                "Query": analysis["query"],
                "Videos Found": analysis["total_videos"],
                "Avg Views": f"{analysis['avg_views']:,.0f}",
                "Avg Duration (min)": f"{analysis['avg_duration_seconds']/60:.1f}",
                "Avg Subscribers": f"{analysis['avg_subscriber_count']:,.0f}",
                "Avg Ratio": f"{analysis['avg_view_to_subscriber_ratio']:.2f}"
            })
        
        df = pd.DataFrame(query_data)
        st.dataframe(df, use_container_width=True)
        
        # Top videos from all queries
        st.subheader("🏆 Top Performing Videos")
        all_videos = []
        for analysis in query_analyses:
            all_videos.extend(analysis.get("top_videos", []))
        
        if all_videos:
            # Sort by view count and take top 10
            top_videos = sorted(all_videos, key=lambda x: x["view_count"], reverse=True)[:10]
            
            for i, video in enumerate(top_videos, 1):
                with st.expander(f"#{i} {video['title'][:60]}..." if len(video['title']) > 60 else f"#{i} {video['title']}"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**Channel:** {video['channel_title']}")
                        st.write(f"**Views:** {video['view_count']:,}")
                        st.write(f"**Duration:** {video['duration_seconds']//60}:{video['duration_seconds']%60:02d}")
                        st.write(f"**Subscribers:** {video['subscriber_count']:,}")
                        st.write(f"**Ratio:** {video['view_to_subscriber_ratio']:.2f}")
                    with col2:
                        st.link_button("📺 Watch", video['youtube_url'])

def display_insights(data: Dict[str, Any]):
    """Display content insights and analysis."""
    st.header("💡 Content Insights")
    
    insights = data.get("content_insights", {})
    competition = data.get("competition_analysis", {})
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📝 Content Strategy")
        st.write(f"**Optimal Duration:** {insights.get('optimal_duration_range', 'N/A')}")
        st.write(f"**Engagement Patterns:** {insights.get('audience_engagement_patterns', 'N/A')}")
        
        st.write("**Successful Topics:**")
        for topic in insights.get("successful_topics", []):
            st.write(f"• {topic}")
            
        st.write("**Recommended Formats:**")
        for format_rec in insights.get("format_recommendations", []):
            st.write(f"• {format_rec}")
            
        st.write("**Strategy Tips:**")
        for tip in insights.get("content_strategy_tips", []):
            st.write(f"• {tip}")
    
    with col2:
        st.subheader("🏆 Competition Analysis")
        st.write(f"**Market Saturation:** {competition.get('market_saturation', 'N/A')}")
        
        st.write("**Top Performing Channels:**")
        for channel in competition.get("top_performing_channels", []):
            st.write(f"• {channel}")
            
        st.write("**Opportunity Gaps:**")
        for gap in competition.get("opportunity_gaps", []):
            st.write(f"• {gap}")
            
        st.write("**Viral Potential Indicators:**")
        for indicator in competition.get("viral_potential_indicators", []):
            st.write(f"• {indicator}")
    
    # Recommendations
    st.subheader("🎯 Strategic Recommendations")
    recommendations = data.get("recommendations", [])
    for i, rec in enumerate(recommendations, 1):
        st.write(f"{i}. {rec}")

def display_initial_ideas(data: Dict[str, Any]):
    """Display initial generated video ideas."""
    st.header("💡 Initial Video Ideas")
    
    initial_ideas = data.get("initial_ideas", [])
    
    if not initial_ideas:
        st.warning("No initial ideas generated.")
        return
    
    for i, idea in enumerate(initial_ideas, 1):
        with st.expander(f"💡 Idea {i}: {idea['title']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Description:** {idea['description']}")
                st.write(f"**Target Audience:** {idea['target_audience']}")
                st.write(f"**Content Type:** {idea['content_type']}")
                
                st.write("**Key Topics:**")
                for topic in idea.get("key_topics", []):
                    st.write(f"• {topic}")
            
            with col2:
                st.metric("Length", f"{idea['recommended_length_minutes']} min")

def display_criticisms(data: Dict[str, Any]):
    """Display AI criticism of video ideas."""
    st.header("🔍 Idea Criticism & Analysis")
    
    criticisms = data.get("idea_criticisms", [])
    initial_ideas = data.get("initial_ideas", [])
    
    if not criticisms:
        st.warning("No criticism data available.")
        return
    
    # Summary of scores
    scores = [c["overall_score"] for c in criticisms]
    avg_score = sum(scores) / len(scores) if scores else 0
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Average Score", f"{avg_score:.1f}/10")
    with col2:
        st.metric("Highest Score", f"{max(scores)}/10")
    with col3:
        st.metric("Lowest Score", f"{min(scores)}/10")
    
    # Individual criticisms
    for criticism in criticisms:
        idea_idx = criticism["idea_index"]
        idea = initial_ideas[idea_idx] if idea_idx < len(initial_ideas) else None
        
        if idea:
            with st.expander(f"📝 Criticism for: {idea['title']} (Score: {criticism['overall_score']}/10)"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Feedback:**")
                    st.write(f"**Title:** {criticism['title_feedback']}")
                    st.write(f"**Description:** {criticism['description_feedback']}")
                    st.write(f"**Length:** {criticism['length_feedback']}")
                    
                    st.write("**Strengths:**")
                    for strength in criticism.get("strengths", []):
                        st.success(f"✅ {strength}")
                
                with col2:
                    st.write("**Improvement Suggestions:**")
                    for suggestion in criticism.get("improvement_suggestions", []):
                        st.info(f"💡 {suggestion}")

def display_refined_ideas(data: Dict[str, Any]):
    """Display final refined video ideas."""
    st.header("✨ Refined Video Ideas")
    
    refined_ideas = data.get("refined_ideas", [])
    generation_insights = data.get("generation_insights", "")
    
    if not refined_ideas:
        st.warning("No refined ideas available.")
        return
    
    # Generation insights
    if generation_insights:
        with st.expander("📊 Generation Process Insights"):
            st.write(generation_insights)
    
    # Refined ideas
    for i, idea in enumerate(refined_ideas, 1):
        with st.expander(f"🎬 Final Idea {i}: {idea['title']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**Description:** {idea['description']}")
                st.write(f"**Target Audience:** {idea['target_audience']}")
                st.write(f"**Content Type:** {idea['content_type']}")
                
                if idea.get("original_title") != idea["title"]:
                    st.write(f"**Original Title:** {idea['original_title']}")
                    st.info(f"**What Changed:** {idea.get('refinement_notes', 'N/A')}")
                
                st.write("**Key Topics:**")
                for topic in idea.get("key_topics", []):
                    st.write(f"• {topic}")
                
                if idea.get("criticism_addressed"):
                    st.write("**Issues Addressed:**")
                    for issue in idea["criticism_addressed"]:
                        st.write(f"• {issue}")
            
            with col2:
                st.metric("Length", f"{idea['recommended_length_minutes']} min")

def main():
    """Main Streamlit application."""
    
    # Header
    st.title("🎥 YouTube AI Agent")
    st.markdown("**AI-Powered YouTube Content Analysis & Video Idea Generation**")
    
    # Check API connection
    if not check_api_connection():
        st.error("❌ Cannot connect to the FastAPI backend. Please ensure it's running on http://localhost:8000")
        st.info("Start the API server with: `python start_api.py`")
        return
    
    st.success("✅ Connected to FastAPI backend")
    
    # Sidebar for inputs
    with st.sidebar:
        st.header("📝 Configuration")
        
        # Topic input
        topic = st.text_input(
            "Topic to Analyze",
            value="AI Agents",
            help="Enter the YouTube topic you want to analyze"
        )
        
        # Instructions for idea generation
        instructions = st.text_area(
            "Idea Generation Instructions",
            value="hands-on tutorials for marketing professionals",
            help="Provide specific instructions for the type of video ideas you want"
        )
        
        # Number of videos to analyze (this affects the API internally)
        st.write("**Analysis Settings:**")
        num_videos_info = st.info("📊 The system analyzes ~20-25 videos per search query (5 queries total)")
        
        # Number of ideas to generate
        num_ideas = st.selectbox(
            "Number of Ideas to Generate",
            options=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            index=4,  # Default to 5
            help="Choose how many video ideas to generate"
        )
        
        st.markdown("---")
        
        # Action buttons
        col1, col2 = st.columns(2)
        
        with col1:
            analyze_only = st.button(
                "📊 Analyze Only",
                help="Run basic YouTube analysis without idea generation",
                use_container_width=True
            )
        
        with col2:
            generate_ideas = st.button(
                "🧠 Generate Ideas",
                help="Run full analysis with AI-powered idea generation",
                use_container_width=True,
                type="primary"
            )
    
    # Main content area
    if not topic.strip():
        st.info("👈 Enter a topic in the sidebar to get started!")
        
        # Show example topics
        st.subheader("💡 Example Topics")
        example_topics = [
            "Machine Learning", "Web Development", "Digital Marketing", 
            "Cryptocurrency", "Fitness", "Cooking", "Travel Vlogging",
            "Personal Finance", "Python Programming", "Entrepreneurship"
        ]
        
        cols = st.columns(3)
        for i, example in enumerate(example_topics):
            with cols[i % 3]:
                if st.button(f"📝 {example}", key=f"example_{i}"):
                    st.rerun()
        
        return
    
    # Handle analyze only button
    if analyze_only:
        st.session_state.analysis_data = call_analyze_api(topic)
        st.session_state.full_data = None
    
    # Handle generate ideas button
    if generate_ideas:
        st.session_state.full_data = call_generate_ideas_api(topic, num_ideas, instructions)
        st.session_state.analysis_data = None
    
    # Display results in tabs
    if hasattr(st.session_state, 'analysis_data') and st.session_state.analysis_data:
        data = st.session_state.analysis_data
        
        tab1, tab2 = st.tabs(["📊 YouTube Results", "💡 Insights"])
        
        with tab1:
            display_youtube_results(data)
        
        with tab2:
            display_insights(data)
    
    elif hasattr(st.session_state, 'full_data') and st.session_state.full_data:
        data = st.session_state.full_data
        
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 YouTube Results", 
            "💡 Insights", 
            "🎬 Initial Ideas", 
            "🔍 Criticism", 
            "✨ Final Ideas"
        ])
        
        with tab1:
            display_youtube_results(data)
        
        with tab2:
            display_insights(data)
        
        with tab3:
            display_initial_ideas(data)
        
        with tab4:
            display_criticisms(data)
        
        with tab5:
            display_refined_ideas(data)
    
    # Footer
    st.markdown("---")
    st.markdown("**Built with ❤️ using Streamlit and FastAPI**")

if __name__ == "__main__":
    main() 