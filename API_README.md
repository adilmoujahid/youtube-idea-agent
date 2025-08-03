# YouTube AI Agent API

A FastAPI-based REST API for YouTube content analysis and AI-powered video idea generation.

## 🚀 Features

- **YouTube Analysis**: Comprehensive analysis of YouTube topics with content insights
- **Video Idea Generation**: AI-powered video idea creation with criticism and refinement
- **Competition Analysis**: Market analysis and opportunity identification
- **Strategic Recommendations**: Data-driven content strategy advice
- **Structured JSON Output**: All responses use validated Pydantic models

## 🏗️ Architecture

- **FastAPI**: Modern Python web framework with automatic API documentation
- **Langgraph**: AI workflow orchestration for complex multi-step analysis
- **OpenAI**: GPT-4 powered insights and idea generation
- **YouTube Data API**: Real-time video and channel data
- **Pydantic**: Data validation and serialization

## 📦 Installation

1. **Install dependencies**:
   ```bash
   uv sync
   ```

2. **Set up environment variables** in `.env`:
   ```env
   YOUTUBE_API_KEY=your_youtube_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. **Start the server**:
   ```bash
   python start_api.py
   ```

   Or using uvicorn directly:
   ```bash
   uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## 📚 API Documentation

Once the server is running:

- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **API Health Check**: http://localhost:8000/health

## 🔧 API Endpoints

### 1. Basic YouTube Analysis

**POST** `/analyze`

Analyze a YouTube topic and get comprehensive insights.

```bash
curl -X POST "http://localhost:8000/analyze" \
     -H "Content-Type: application/json" \
     -d '{"topic": "machine learning"}'
```

**Response includes**:
- Generated search query variations
- Video analysis results
- Content insights (optimal duration, successful topics, formats)
- Competition analysis (market saturation, opportunities)
- Strategic recommendations

### 2. Video Idea Generation

**POST** `/generate-ideas`

Generate AI-powered video ideas with criticism and refinement.

```bash
curl -X POST "http://localhost:8000/generate-ideas" \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "AI Agents",
       "number_of_ideas": 5,
       "instructions": "hands-on tutorials for marketing professionals"
     }'
```

**Parameters**:
- `topic` (required): Topic to analyze
- `number_of_ideas` (optional): Number of ideas to generate (1-10, default: 5)
- `instructions` (optional): Specific instructions for idea generation

**Response includes**:
- Complete YouTube analysis
- Initial generated video ideas
- AI criticism scores and feedback
- Refined video ideas
- Generation process insights

### 3. Quick Analysis

**GET** `/topics/{topic}/quick-analysis`

Get simplified analysis results for faster responses.

```bash
curl "http://localhost:8000/topics/python%20programming/quick-analysis"
```

## 📊 Example Responses

### Basic Analysis Response

```json
{
  "original_topic": "machine learning",
  "generated_queries": [
    "machine learning",
    "machine learning tutorial",
    "ML for beginners",
    "advanced machine learning",
    "machine learning explained"
  ],
  "content_insights": {
    "optimal_duration_range": "10-20 minutes",
    "successful_topics": ["tutorials", "beginner guides", "practical applications"],
    "format_recommendations": ["step-by-step tutorials", "project walkthroughs"],
    "audience_engagement_patterns": "High engagement with hands-on content",
    "content_strategy_tips": ["Focus on practical examples", "Include code demonstrations"]
  },
  "competition_analysis": {
    "market_saturation": "Moderate - opportunities exist in specialized niches",
    "opportunity_gaps": ["Industry-specific applications", "Advanced topics"],
    "top_performing_channels": ["3Blue1Brown", "Two Minute Papers"],
    "viral_potential_indicators": ["Visual explanations", "Real-world examples"]
  },
  "summary_statistics": {
    "total_videos_analyzed": 25,
    "avg_views_per_video": 150000,
    "avg_duration_seconds": 900,
    "top_video_views": 2000000
  },
  "recommendations": [
    "Create 15-minute tutorial videos with practical examples",
    "Focus on beginner-friendly content with clear explanations"
  ]
}
```

### Video Ideas Response

```json
{
  "original_topic": "AI Agents",
  "refined_ideas": [
    {
      "title": "Build Your First AI Agent: Step-by-Step Guide for Beginners",
      "description": "Complete tutorial showing how to create a functional AI agent...",
      "recommended_length_minutes": 15,
      "target_audience": "Marketing professionals and tech beginners",
      "content_type": "tutorial",
      "key_topics": ["AI agents", "step-by-step guide", "beginner tutorial"],
      "original_title": "AI Agent Tutorial for Beginners",
      "refinement_notes": "Enhanced title for better SEO and clickability",
      "criticism_addressed": ["Improved title specificity", "Added target audience"]
    }
  ],
  "idea_criticisms": [
    {
      "idea_index": 0,
      "overall_score": 8,
      "title_feedback": "Good but could be more specific",
      "description_feedback": "Well-structured with clear value proposition",
      "improvement_suggestions": ["Add specific outcomes", "Include target audience"]
    }
  ],
  "generation_insights": "Generated ideas show strong alignment with market opportunities..."
}
```

## 🧪 Testing the API

### Using Python requests

```python
import requests

# Basic analysis
response = requests.post(
    "http://localhost:8000/analyze",
    json={"topic": "cryptocurrency"}
)
result = response.json()
print(f"Found {result['summary_statistics']['total_videos_analyzed']} videos")

# Video idea generation
response = requests.post(
    "http://localhost:8000/generate-ideas",
    json={
        "topic": "web development",
        "number_of_ideas": 3,
        "instructions": "beginner-friendly tutorials"
    }
)
ideas = response.json()
print(f"Generated {len(ideas['refined_ideas'])} video ideas")
```

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Basic analysis
curl -X POST http://localhost:8000/analyze \
     -H "Content-Type: application/json" \
     -d '{"topic": "data science"}'

# Generate ideas
curl -X POST http://localhost:8000/generate-ideas \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "python programming", 
       "number_of_ideas": 4,
       "instructions": "intermediate level tutorials"
     }'
```

## 🔒 Error Handling

The API includes comprehensive error handling:

```json
{
  "error": "Analysis failed",
  "message": "YouTube API quota exceeded",
  "topic": "machine learning"
}
```

Common error scenarios:
- Invalid API keys
- YouTube API quota limits
- OpenAI API failures
- Invalid request parameters

## 🚀 Deployment

### Development
```bash
python start_api.py
```

### Production
```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Docker (Optional)
Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install uv && uv sync
EXPOSE 8000
CMD ["python", "start_api.py"]
```

## 📈 Performance

- **Basic Analysis**: ~30-60 seconds (depends on YouTube API response times)
- **Video Idea Generation**: ~2-3 minutes (includes AI processing steps)
- **Quick Analysis**: ~15-30 seconds (simplified response)

## 🔧 Configuration

Environment variables in `.env`:

```env
# Required
YOUTUBE_API_KEY=your_youtube_api_key
OPENAI_API_KEY=your_openai_api_key

# Optional (with defaults)
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.7
DEFAULT_MAX_RESULTS=25
```

## 📝 Logging

The API includes comprehensive logging:
- Request/response logging
- Error tracking with stack traces
- Performance monitoring
- API usage metrics

Logs are output to console and can be redirected to files or external services.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test thoroughly
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review error messages and logs
3. Ensure API keys are properly configured
4. Check YouTube API quota limits 