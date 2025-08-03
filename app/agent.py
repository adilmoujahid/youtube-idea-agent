"""AI Agent using Langgraph for YouTube analysis and video idea generation."""

from typing import List, Dict, Any, Optional, TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

from .config import settings
from .models import (
    VideoIdea, VideoIdeasResponse, IdeaCriticism, RefinedVideoIdea,
    ContentInsights, CompetitionAnalysis, QueryAnalysis, VideoAnalysis,
    YouTubeAgentResult, VideoIdeaGenerationResult
)
from .youtube_client import youtube_client

# Initialize OpenAI LLM
llm = ChatOpenAI(
    model=settings.LLM_MODEL,
    temperature=settings.LLM_TEMPERATURE,
    api_key=settings.OPENAI_API_KEY
)

class AgentState(TypedDict):
    """State for the YouTube AI agent workflow."""
    original_topic: str
    generated_queries: List[str]
    query_analyses: List[QueryAnalysis]
    all_videos: List[VideoAnalysis]
    content_insights: Optional[ContentInsights]
    competition_analysis: Optional[CompetitionAnalysis]
    summary_statistics: Dict[str, Any]
    recommendations: List[str]
    messages: List[Any]

class ExtendedAgentState(AgentState):
    """Extended state for the YouTube AI agent with video idea generation."""
    # Idea generation parameters
    idea_generation_instructions: str
    number_of_ideas_requested: int
    
    # Idea generation results
    initial_ideas: List[VideoIdea]
    idea_criticisms: List[IdeaCriticism]
    refined_ideas: List[RefinedVideoIdea]
    generation_insights: str

# Workflow Functions

def generate_query_variations(state: AgentState) -> AgentState:
    """Generate multiple search query variations for the given topic."""
    print(f"🔍 Generating query variations for: '{state['original_topic']}'")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert YouTube content strategist. Given a topic, generate 5 diverse search query variations that would help analyze the YouTube landscape comprehensively.

        Consider different angles:
        - Beginner vs advanced content
        - Different formats (tutorials, reviews, explanations, etc.)
        - Various phrasings and synonyms
        - Trending vs evergreen approaches
        
        Return only the queries, one per line, without numbers or bullets."""),
        ("human", "Topic: {topic}")
    ])
    
    chain = prompt | llm
    response = chain.invoke({"topic": state["original_topic"]})
    
    # Parse the response to get individual queries
    queries = [line.strip() for line in response.content.split('\n') if line.strip()]
    
    # Ensure we have the original topic as one of the queries
    if state["original_topic"] not in queries:
        queries = [state["original_topic"]] + queries[:4]
    
    state["generated_queries"] = queries[:5]  # Limit to 5 queries
    print(f"✅ Generated {len(state['generated_queries'])} query variations")
    
    return state

def analyze_youtube_data(state: AgentState) -> AgentState:
    """Analyze YouTube data for all generated queries."""
    print(f"📊 Analyzing YouTube data for {len(state['generated_queries'])} queries...")
    
    query_analyses = []
    all_videos = []
    
    for i, query in enumerate(state["generated_queries"], 1):
        print(f"  {i}/{len(state['generated_queries'])}: '{query}'")
        
        try:
            analysis = youtube_client.analyze_single_query(query, max_results=20)
            query_analyses.append(analysis)
            all_videos.extend(analysis.top_videos)
            print(f"    ✅ Found {analysis.total_videos} videos")
        except Exception as e:
            print(f"    ❌ Error analyzing '{query}': {e}")
            # Add empty analysis to maintain consistency
            empty_analysis = QueryAnalysis(
                query=query,
                total_videos=0,
                avg_views=0,
                avg_duration_seconds=0,
                avg_subscriber_count=0,
                avg_view_to_subscriber_ratio=0,
                top_videos=[]
            )
            query_analyses.append(empty_analysis)
    
    state["query_analyses"] = query_analyses
    state["all_videos"] = all_videos
    
    # Calculate summary statistics
    if all_videos:
        total_videos = len(all_videos)
        total_views = sum(v.view_count for v in all_videos)
        avg_views = total_views / total_videos
        avg_duration = sum(v.duration_seconds for v in all_videos) / total_videos
        avg_subscribers = sum(v.subscriber_count for v in all_videos) / total_videos
        avg_ratio = sum(v.view_to_subscriber_ratio for v in all_videos) / total_videos
        
        state["summary_statistics"] = {
            "total_videos_analyzed": total_videos,
            "total_views": total_views,
            "avg_views_per_video": avg_views,
            "avg_duration_seconds": avg_duration,
            "avg_subscriber_count": avg_subscribers,
            "avg_view_to_subscriber_ratio": avg_ratio,
            "top_video_views": max(v.view_count for v in all_videos),
            "most_viral_ratio": max(v.view_to_subscriber_ratio for v in all_videos)
        }
    else:
        state["summary_statistics"] = {}
    
    print(f"✅ Analysis complete! Processed {len(all_videos)} total videos")
    return state

def generate_insights(state: AgentState) -> AgentState:
    """Generate AI-powered insights from the analyzed data."""
    print("🧠 Generating AI insights...")
    
    # Prepare data summary for the LLM
    if not state["all_videos"]:
        # Handle case with no data
        state["content_insights"] = ContentInsights(
            optimal_duration_range="Unable to determine due to insufficient data",
            successful_topics=["No data available"],
            format_recommendations=["Gather more data before making recommendations"],
            audience_engagement_patterns="Insufficient data for analysis",
            content_strategy_tips=["Expand search criteria and try again"]
        )
        return state
    
    # Create data summary for AI analysis
    videos = state["all_videos"]
    stats = state["summary_statistics"]
    
    duration_data = sorted([v.duration_seconds for v in videos])
    median_duration = duration_data[len(duration_data)//2] if duration_data else 0
    
    top_channels = {}
    for video in videos:
        if video.channel_title not in top_channels:
            top_channels[video.channel_title] = {"count": 0, "total_views": 0, "subscribers": video.subscriber_count}
        top_channels[video.channel_title]["count"] += 1
        top_channels[video.channel_title]["total_views"] += video.view_count
    
    # Sort channels by performance
    top_channels_list = sorted(
        [(name, data) for name, data in top_channels.items()],
        key=lambda x: x[1]["total_views"],
        reverse=True
    )[:5]
    
    data_summary = f"""
    YOUTUBE ANALYSIS DATA SUMMARY:
    
    Topic: {state['original_topic']}
    Queries analyzed: {', '.join(state['generated_queries'])}
    
    OVERALL STATISTICS:
    - Total videos: {stats.get('total_videos_analyzed', 0)}
    - Average views: {stats.get('avg_views_per_video', 0):,.0f}
    - Average duration: {stats.get('avg_duration_seconds', 0)/60:.1f} minutes
    - Median duration: {median_duration/60:.1f} minutes
    - Average subscribers: {stats.get('avg_subscriber_count', 0):,.0f}
    - Average view-to-subscriber ratio: {stats.get('avg_view_to_subscriber_ratio', 0):.2f}
    - Highest performing video views: {stats.get('top_video_views', 0):,.0f}
    - Most viral ratio: {stats.get('most_viral_ratio', 0):.2f}
    
    TOP PERFORMING CHANNELS:
    {chr(10).join([f"- {name}: {data['count']} videos, {data['total_views']:,.0f} total views, {data['subscribers']:,.0f} subscribers" for name, data in top_channels_list])}
    
    DURATION DISTRIBUTION:
    - Shortest video: {min(duration_data)/60:.1f} minutes
    - Longest video: {max(duration_data)/60:.1f} minutes
    - 25th percentile: {duration_data[len(duration_data)//4]/60:.1f} minutes
    - 75th percentile: {duration_data[3*len(duration_data)//4]/60:.1f} minutes
    """
    
    # Generate content insights
    insights_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert YouTube content strategist and data analyst. Based on the provided YouTube analytics data, generate specific, actionable insights about content patterns and strategies.

        Focus on:
        1. Optimal video duration ranges based on performance data
        2. Successful topics and themes that emerge from the data
        3. Format recommendations (tutorials, reviews, etc.) based on what's working
        4. Audience engagement patterns you can identify
        5. Specific, actionable content strategy tips

        Be specific and data-driven in your recommendations. Avoid generic advice."""),
        ("human", "{data_summary}")
    ])
    
    # Create structured output chain
    insights_chain = insights_prompt | llm.with_structured_output(ContentInsights)
    content_insights = insights_chain.invoke({"data_summary": data_summary})
    
    state["content_insights"] = content_insights
    print("✅ Content insights generated")
    
    return state

def generate_competition_analysis(state: AgentState) -> AgentState:
    """Generate competitive landscape analysis."""
    print("🏆 Generating competition analysis...")
    
    if not state["all_videos"]:
        state["competition_analysis"] = CompetitionAnalysis(
            market_saturation="Unable to assess due to insufficient data",
            opportunity_gaps=["Insufficient data for gap analysis"],
            top_performing_channels=["No data available"],
            viral_potential_indicators=["Gather more data for analysis"]
        )
        return state
    
    videos = state["all_videos"]
    stats = state["summary_statistics"]
    
    # Analyze channel distribution
    channel_performance = {}
    for video in videos:
        channel = video.channel_title
        if channel not in channel_performance:
            channel_performance[channel] = {
                "videos": [],
                "total_views": 0,
                "avg_ratio": 0,
                "subscribers": video.subscriber_count
            }
        channel_performance[channel]["videos"].append(video)
        channel_performance[channel]["total_views"] += video.view_count
    
    # Calculate average ratios
    for channel, data in channel_performance.items():
        ratios = [v.view_to_subscriber_ratio for v in data["videos"]]
        data["avg_ratio"] = sum(ratios) / len(ratios) if ratios else 0
    
    # Get top channels
    top_channels = sorted(
        channel_performance.items(),
        key=lambda x: x[1]["total_views"],
        reverse=True
    )[:10]
    
    competition_data = f"""
    COMPETITIVE LANDSCAPE DATA:
    
    Topic: {state['original_topic']}
    Total unique channels: {len(channel_performance)}
    Videos per channel (avg): {len(videos) / len(channel_performance):.1f}
    
    TOP PERFORMING CHANNELS:
    {chr(10).join([f"- {name}: {data['total_views']:,.0f} views, {len(data['videos'])} videos, {data['subscribers']:,.0f} subs, {data['avg_ratio']:.2f} avg ratio" for name, data in top_channels])}
    
    MARKET CHARACTERISTICS:
    - Channel concentration: {len(top_channels[:3])} top channels account for {sum(data['total_views'] for _, data in top_channels[:3]) / stats.get('total_views', 1) * 100:.1f}% of total views
    - Average view-to-subscriber ratio: {stats.get('avg_view_to_subscriber_ratio', 0):.2f}
    - Performance variance: High ratio = {max(v.view_to_subscriber_ratio for v in videos):.2f}, Low ratio = {min(v.view_to_subscriber_ratio for v in videos):.2f}
    
    VIRAL CONTENT INDICATORS:
    - Videos with ratio > 1.0: {len([v for v in videos if v.view_to_subscriber_ratio > 1.0])}
    - Videos with ratio > 5.0: {len([v for v in videos if v.view_to_subscriber_ratio > 5.0])}
    - Highest ratio video: {max(videos, key=lambda x: x.view_to_subscriber_ratio).title[:50]}... (ratio: {max(v.view_to_subscriber_ratio for v in videos):.2f})
    """
    
    competition_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a competitive intelligence analyst specializing in YouTube markets. Based on the provided data, analyze the competitive landscape and identify opportunities.

        Focus on:
        1. Market saturation level and competitive intensity
        2. Content gaps and opportunities for new creators
        3. Key players dominating the space
        4. Characteristics that make content go viral in this niche

        Provide specific, actionable insights based on the data."""),
        ("human", "{competition_data}")
    ])
    
    competition_chain = competition_prompt | llm.with_structured_output(CompetitionAnalysis)
    competition_analysis = competition_chain.invoke({"competition_data": competition_data})
    
    state["competition_analysis"] = competition_analysis
    print("✅ Competition analysis generated")
    
    return state

def generate_final_recommendations(state: AgentState) -> AgentState:
    """Generate final actionable recommendations."""
    print("📋 Generating final recommendations...")
    
    # Combine all insights to create comprehensive recommendations
    summary_text = f"""
    COMPREHENSIVE YOUTUBE ANALYSIS SUMMARY:
    
    Topic: {state['original_topic']}
    Total videos analyzed: {state['summary_statistics'].get('total_videos_analyzed', 0)}
    
    CONTENT INSIGHTS:
    - Optimal duration: {state['content_insights'].optimal_duration_range}
    - Successful topics: {', '.join(state['content_insights'].successful_topics)}
    - Recommended formats: {', '.join(state['content_insights'].format_recommendations)}
    - Engagement patterns: {state['content_insights'].audience_engagement_patterns}
    
    COMPETITIVE LANDSCAPE:
    - Market saturation: {state['competition_analysis'].market_saturation}
    - Opportunity gaps: {', '.join(state['competition_analysis'].opportunity_gaps)}
    - Top channels: {', '.join(state['competition_analysis'].top_performing_channels)}
    
    KEY METRICS:
    - Average views: {state['summary_statistics'].get('avg_views_per_video', 0):,.0f}
    - Best performing video: {state['summary_statistics'].get('top_video_views', 0):,.0f} views
    - Most viral ratio: {state['summary_statistics'].get('most_viral_ratio', 0):.2f}
    """
    
    recommendations_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a YouTube growth strategist. Based on the comprehensive analysis provided, generate 5-7 specific, actionable recommendations for someone wanting to create successful content in this space.

        Make recommendations:
        - Specific and actionable
        - Based on the data patterns identified
        - Focused on practical content creation strategies
        - Prioritized by potential impact

        Return only the recommendations as a simple list, one per line."""),
        ("human", "{summary_text}")
    ])
    
    chain = recommendations_prompt | llm
    response = chain.invoke({"summary_text": summary_text})
    
    recommendations = [line.strip() for line in response.content.split('\n') if line.strip()]
    state["recommendations"] = recommendations
    
    print(f"✅ Generated {len(recommendations)} final recommendations")
    return state

# Video Idea Generation Functions

def generate_video_ideas(state: ExtendedAgentState) -> ExtendedAgentState:
    """Generate initial video ideas based on analysis insights and instructions."""
    print(f"💡 Generating {state['number_of_ideas_requested']} video ideas...")
    
    # Prepare context from analysis
    insights = state['content_insights']
    competition = state['competition_analysis']
    stats = state['summary_statistics']
    
    context_summary = f"""
    YOUTUBE ANALYSIS CONTEXT:
    
    Topic: {state['original_topic']}
    
    SUCCESSFUL CONTENT PATTERNS:
    - Optimal duration: {insights.optimal_duration_range}
    - Successful topics: {', '.join(insights.successful_topics)}
    - Recommended formats: {', '.join(insights.format_recommendations)}
    - Engagement patterns: {insights.audience_engagement_patterns}
    - Content strategy tips: {', '.join(insights.content_strategy_tips)}
    
    MARKET INSIGHTS:
    - Market saturation: {competition.market_saturation}
    - Opportunity gaps: {', '.join(competition.opportunity_gaps)}
    - Viral indicators: {', '.join(competition.viral_potential_indicators)}
    
    PERFORMANCE DATA:
    - Average views: {stats.get('avg_views_per_video', 0):,.0f}
    - Average duration: {stats.get('avg_duration_seconds', 0)/60:.1f} minutes
    - Top performing video views: {stats.get('top_video_views', 0):,.0f}
    - Most viral ratio: {stats.get('most_viral_ratio', 0):.2f}
    """
    
    ideas_prompt = ChatPromptTemplate.from_messages([
        ("system", f"""You are an expert YouTube content strategist. Based on the provided analysis data and user instructions, generate {state['number_of_ideas_requested']} specific, actionable video ideas.

        For each video idea, provide:
        1. An engaging, clickable title optimized for YouTube
        2. A detailed description explaining what the video will cover
        3. Recommended length in minutes based on the analysis data
        4. Target audience identification
        5. Content type (tutorial, review, explanation, case study, etc.)
        6. Key topics/keywords to cover

        Consider the following user instructions: {state['idea_generation_instructions']}

        Make sure each idea:
        - Leverages the successful content patterns identified
        - Addresses opportunity gaps in the market
        - Uses optimal duration ranges from the data
        - Is unique and differentiated from existing content
        - Has clear value proposition for viewers

        Base your recommendations on the analysis data provided."""),
        ("human", "{context_summary}")
    ])
    
    # Generate ideas using structured output with Pydantic model
    ideas_chain = ideas_prompt | llm.with_structured_output(VideoIdeasResponse)
    
    try:
        response = ideas_chain.invoke({"context_summary": context_summary})
        initial_ideas = response.ideas
        state["initial_ideas"] = initial_ideas
        
        print(f"✅ Generated {len(initial_ideas)} video ideas")
        for i, idea in enumerate(initial_ideas, 1):
            print(f"  {i}. {idea.title} ({idea.recommended_length_minutes} min)")
            
    except Exception as e:
        print(f"❌ Error generating ideas: {e}")
        # Fallback to empty list
        state["initial_ideas"] = []
    
    return state

def criticize_video_ideas(state: ExtendedAgentState) -> ExtendedAgentState:
    """Generate AI criticism for each video idea to identify improvements."""
    print("🔍 Analyzing and criticizing generated ideas...")
    
    if not state["initial_ideas"]:
        print("⚠️ No ideas to criticize")
        state["idea_criticisms"] = []
        return state
    
    ideas = state["initial_ideas"]
    insights = state['content_insights']
    competition = state['competition_analysis']
    
    # Prepare context for criticism
    criticism_context = f"""
    ANALYSIS INSIGHTS FOR CRITICISM:
    
    Original Topic: {state['original_topic']}
    User Instructions: {state['idea_generation_instructions']}
    
    SUCCESSFUL PATTERNS (for comparison):
    - Optimal duration: {insights.optimal_duration_range}
    - Successful topics: {', '.join(insights.successful_topics)}
    - Top formats: {', '.join(insights.format_recommendations)}
    - Engagement patterns: {insights.audience_engagement_patterns}
    
    MARKET CONTEXT:
    - Market saturation: {competition.market_saturation}
    - Opportunity gaps: {', '.join(competition.opportunity_gaps)}
    - Viral indicators: {', '.join(competition.viral_potential_indicators)}
    """
    
    criticisms = []
    
    for i, idea in enumerate(ideas):
        idea_details = f"""
        IDEA {i+1} TO CRITIQUE:
        Title: {idea.title}
        Description: {idea.description}
        Recommended Length: {idea.recommended_length_minutes} minutes
        Target Audience: {idea.target_audience}
        Content Type: {idea.content_type}
        Key Topics: {', '.join(idea.key_topics)}
        """
        
        criticism_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a YouTube content strategy critic. Analyze the provided video idea and give constructive criticism to improve it.

            Evaluate the idea against:
            1. Title effectiveness (clickability, SEO, clarity)
            2. Description quality (completeness, value proposition, clarity)
            3. Length appropriateness (based on successful patterns)
            4. Market positioning (differentiation, opportunity alignment)
            5. Overall appeal and viability

            Provide:
            - Specific feedback for title, description, and length
            - Overall score from 1-10
            - Concrete improvement suggestions
            - Strengths to maintain

            Be constructive but honest about weaknesses."""),
            ("human", f"{criticism_context}\n\n{idea_details}")
        ])
        
        try:
            criticism_chain = criticism_prompt | llm.with_structured_output(IdeaCriticism)
            criticism = criticism_chain.invoke({})
            criticism.idea_index = i
            criticisms.append(criticism)
            
            print(f"  ✅ Idea {i+1} criticized (Score: {criticism.overall_score}/10)")
            
        except Exception as e:
            print(f"  ❌ Error criticizing idea {i+1}: {e}")
            # Create fallback criticism
            fallback_criticism = IdeaCriticism(
                idea_index=i,
                title_feedback="Unable to analyze due to technical error",
                description_feedback="Unable to analyze due to technical error", 
                length_feedback="Unable to analyze due to technical error",
                overall_score=5,
                improvement_suggestions=["Technical error occurred during analysis"],
                strengths=["Unable to determine due to technical error"]
            )
            criticisms.append(fallback_criticism)
    
    state["idea_criticisms"] = criticisms
    print(f"✅ Completed criticism of {len(criticisms)} ideas")
    
    return state

def refine_video_ideas(state: ExtendedAgentState) -> ExtendedAgentState:
    """Refine video ideas based on AI criticism."""
    print("✨ Refining ideas based on criticism...")
    
    if not state["initial_ideas"] or not state["idea_criticisms"]:
        print("⚠️ No ideas or criticisms to work with")
        state["refined_ideas"] = []
        return state
    
    refined_ideas = []
    
    for idea, criticism in zip(state["initial_ideas"], state["idea_criticisms"]):
        
        refinement_context = f"""
        ORIGINAL IDEA:
        Title: {idea.title}
        Description: {idea.description}
        Length: {idea.recommended_length_minutes} minutes
        Target Audience: {idea.target_audience}
        Content Type: {idea.content_type}
        Key Topics: {', '.join(idea.key_topics)}
        
        CRITICISM RECEIVED:
        Overall Score: {criticism.overall_score}/10
        Title Feedback: {criticism.title_feedback}
        Description Feedback: {criticism.description_feedback}
        Length Feedback: {criticism.length_feedback}
        
        IMPROVEMENT SUGGESTIONS:
        {chr(10).join(f"- {suggestion}" for suggestion in criticism.improvement_suggestions)}
        
        STRENGTHS TO MAINTAIN:
        {chr(10).join(f"- {strength}" for strength in criticism.strengths)}
        
        MARKET CONTEXT:
        - Optimal duration patterns: {state['content_insights'].optimal_duration_range}
        - User instructions: {state['idea_generation_instructions']}
        """
        
        refinement_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a YouTube content strategist tasked with refining video ideas based on criticism.

            Using the criticism provided, improve the video idea while maintaining its strengths. Focus on:
            1. Making the title more clickable and SEO-optimized
            2. Enhancing the description with better value proposition and clarity
            3. Adjusting the length to optimal ranges based on data
            4. Refining target audience and content type if needed
            5. Updating key topics for better discoverability

            Provide the refined idea along with clear notes explaining what was changed and why.
            Address the specific criticism points while preserving the idea's core strengths."""),
            ("human", "{refinement_context}")
        ])
        
        try:
            refinement_chain = refinement_prompt | llm.with_structured_output(RefinedVideoIdea)
            refined_idea = refinement_chain.invoke({"refinement_context": refinement_context})
            
            # Set the original title for comparison
            refined_idea.original_title = idea.title
            
            refined_ideas.append(refined_idea)
            print(f"  ✅ Refined idea {len(refined_ideas)}: {refined_idea.title}")
            
        except Exception as e:
            print(f"  ❌ Error refining idea: {e}")
            # Create a fallback refined idea
            fallback_refined = RefinedVideoIdea(
                title=idea.title,
                description=idea.description,
                recommended_length_minutes=idea.recommended_length_minutes,
                target_audience=idea.target_audience,
                content_type=idea.content_type,
                key_topics=idea.key_topics,
                original_title=idea.title,
                refinement_notes="Technical error prevented refinement",
                criticism_addressed=["Technical error occurred"]
            )
            refined_ideas.append(fallback_refined)
    
    state["refined_ideas"] = refined_ideas
    print(f"✅ Successfully refined {len(refined_ideas)} ideas")
    
    return state

def generate_idea_insights(state: ExtendedAgentState) -> ExtendedAgentState:
    """Generate insights about the idea generation process."""
    print("📊 Generating insights about the idea generation process...")
    
    if not state["refined_ideas"]:
        state["generation_insights"] = "No ideas were successfully generated to analyze."
        return state
    
    # Analyze the refinement process
    avg_score = sum(c.overall_score for c in state["idea_criticisms"]) / len(state["idea_criticisms"])
    
    refinement_summary = f"""
    IDEA GENERATION SUMMARY:
    
    Topic: {state['original_topic']}
    Instructions: {state['idea_generation_instructions']}
    Ideas Generated: {len(state['initial_ideas'])}
    Ideas Refined: {len(state['refined_ideas'])}
    
    CRITICISM ANALYSIS:
    - Average initial score: {avg_score:.1f}/10
    - Common improvements: {', '.join(set([sug for c in state['idea_criticisms'] for sug in c.improvement_suggestions[:2]]))}
    
    REFINED IDEAS OVERVIEW:
    {chr(10).join([f"- {idea.title} ({idea.recommended_length_minutes} min, {idea.content_type})" for idea in state['refined_ideas']])}
    
    REFINEMENT PATTERNS:
    {chr(10).join([f"- {idea.refinement_notes}" for idea in state['refined_ideas']])}
    """
    
    insights_prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a content strategy analyst. Based on the idea generation and refinement process, provide insights about:

        1. Overall quality of the generated ideas
        2. Common patterns in the refinements made
        3. How well the ideas align with market opportunities
        4. Effectiveness of the criticism and refinement process
        5. Recommendations for future idea generation

        Keep the insights concise but actionable."""),
        ("human", "{refinement_summary}")
    ])
    
    try:
        chain = insights_prompt | llm
        response = chain.invoke({"refinement_summary": refinement_summary})
        state["generation_insights"] = response.content
        
    except Exception as e:
        print(f"❌ Error generating insights: {e}")
        state["generation_insights"] = f"Insights generation failed: {e}"
    
    print("✅ Generation insights completed")
    return state

# Agent Creation Functions

def create_youtube_agent():
    """Create and configure the basic YouTube AI agent workflow."""
    
    # Create the state graph
    workflow = StateGraph(AgentState)
    
    # Add nodes for each step of the workflow
    workflow.add_node("generate_queries", generate_query_variations)
    workflow.add_node("analyze_data", analyze_youtube_data)
    workflow.add_node("generate_insights", generate_insights)
    workflow.add_node("analyze_competition", generate_competition_analysis)
    workflow.add_node("final_recommendations", generate_final_recommendations)
    
    # Define the workflow edges
    workflow.set_entry_point("generate_queries")
    workflow.add_edge("generate_queries", "analyze_data")
    workflow.add_edge("analyze_data", "generate_insights")
    workflow.add_edge("generate_insights", "analyze_competition")
    workflow.add_edge("analyze_competition", "final_recommendations")
    workflow.add_edge("final_recommendations", END)
    
    # Compile the workflow
    app = workflow.compile()
    return app

def create_extended_youtube_agent():
    """Create and configure the extended YouTube AI agent workflow with idea generation."""
    
    # Create the state graph with extended state
    workflow = StateGraph(ExtendedAgentState)
    
    # Add all original nodes
    workflow.add_node("generate_queries", generate_query_variations)
    workflow.add_node("analyze_data", analyze_youtube_data)
    workflow.add_node("generate_insights", generate_insights)
    workflow.add_node("analyze_competition", generate_competition_analysis)
    workflow.add_node("final_recommendations", generate_final_recommendations)
    
    # Add new video idea generation nodes
    workflow.add_node("generate_ideas", generate_video_ideas)
    workflow.add_node("criticize_ideas", criticize_video_ideas)
    workflow.add_node("refine_ideas", refine_video_ideas)
    workflow.add_node("idea_insights", generate_idea_insights)
    
    # Define the extended workflow edges
    workflow.set_entry_point("generate_queries")
    workflow.add_edge("generate_queries", "analyze_data")
    workflow.add_edge("analyze_data", "generate_insights")
    workflow.add_edge("generate_insights", "analyze_competition")
    workflow.add_edge("analyze_competition", "final_recommendations")
    
    # Add idea generation workflow after analysis is complete
    workflow.add_edge("final_recommendations", "generate_ideas")
    workflow.add_edge("generate_ideas", "criticize_ideas")
    workflow.add_edge("criticize_ideas", "refine_ideas")
    workflow.add_edge("refine_ideas", "idea_insights")
    workflow.add_edge("idea_insights", END)
    
    # Compile the workflow
    app = workflow.compile()
    return app

# Main Service Functions

def run_youtube_analysis(topic: str) -> YouTubeAgentResult:
    """Run basic YouTube analysis for a given topic."""
    print(f"🚀 Starting YouTube AI Agent analysis for: '{topic}'")
    
    # Create the agent
    agent = create_youtube_agent()
    
    # Initialize the state
    initial_state = AgentState(
        original_topic=topic,
        generated_queries=[],
        query_analyses=[],
        all_videos=[],
        content_insights=None,
        competition_analysis=None,
        summary_statistics={},
        recommendations=[],
        messages=[]
    )
    
    # Run the agent
    final_state = agent.invoke(initial_state)
    
    # Create the structured result
    result = YouTubeAgentResult(
        original_topic=final_state["original_topic"],
        generated_queries=final_state["generated_queries"],
        query_analyses=final_state["query_analyses"],
        content_insights=final_state["content_insights"],
        competition_analysis=final_state["competition_analysis"],
        summary_statistics=final_state["summary_statistics"],
        recommendations=final_state["recommendations"]
    )
    
    print(f"🎉 Analysis complete! Processed {result.summary_statistics.get('total_videos_analyzed', 0)} videos")
    return result

def run_video_idea_generation(
    topic: str, 
    number_of_ideas: int = 5, 
    instructions: str = "Generate diverse, engaging video ideas"
) -> VideoIdeaGenerationResult:
    """Run complete YouTube analysis with video idea generation."""
    print(f"🚀 Starting Extended YouTube AI Agent for: '{topic}'")
    print(f"💡 Generating {number_of_ideas} ideas with instructions: '{instructions}'")
    
    # Create the extended agent
    agent = create_extended_youtube_agent()
    
    # Initialize the extended state
    initial_state = ExtendedAgentState(
        # Original state fields
        original_topic=topic,
        generated_queries=[],
        query_analyses=[],
        all_videos=[],
        content_insights=None,
        competition_analysis=None,
        summary_statistics={},
        recommendations=[],
        messages=[],
        
        # Extended state fields for idea generation
        idea_generation_instructions=instructions,
        number_of_ideas_requested=number_of_ideas,
        initial_ideas=[],
        idea_criticisms=[],
        refined_ideas=[],
        generation_insights=""
    )
    
    # Run the extended agent
    final_state = agent.invoke(initial_state)
    
    # Create the structured result
    result = VideoIdeaGenerationResult(
        # Original analysis results
        original_topic=final_state["original_topic"],
        generated_queries=final_state["generated_queries"],
        query_analyses=final_state["query_analyses"],
        content_insights=final_state["content_insights"],
        competition_analysis=final_state["competition_analysis"],
        summary_statistics=final_state["summary_statistics"],
        recommendations=final_state["recommendations"],
        
        # Video idea generation results
        idea_generation_instructions=final_state["idea_generation_instructions"],
        number_of_ideas_requested=final_state["number_of_ideas_requested"],
        initial_ideas=final_state["initial_ideas"],
        idea_criticisms=final_state["idea_criticisms"],
        refined_ideas=final_state["refined_ideas"],
        generation_insights=final_state["generation_insights"]
    )
    
    print(f"🎉 Complete analysis and idea generation finished!")
    print(f"📊 Total videos analyzed: {result.summary_statistics.get('total_videos_analyzed', 0)}")
    print(f"🔍 Queries generated: {len(result.generated_queries)}")
    print(f"💡 Ideas generated: {len(result.initial_ideas)}")
    print(f"✨ Ideas refined: {len(result.refined_ideas)}")
    
    return result 