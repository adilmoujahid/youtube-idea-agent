# 🎥 YouTube AI Agent - Streamlit Frontend

A beautiful, interactive web interface for the YouTube AI Agent API built with Streamlit.

## 🌟 Features

### **📝 Interactive Configuration**
- **Topic Input**: Text field for YouTube topic analysis
- **Custom Instructions**: Detailed instructions for video idea generation
- **Flexible Settings**: Dropdown for number of ideas (1-10)
- **Real-time Validation**: Live connection status with FastAPI backend

### **🎯 Two Analysis Modes**
1. **📊 Analyze Only**: Quick YouTube content analysis without idea generation
2. **🧠 Generate Ideas**: Full analysis with AI-powered video idea generation

### **📋 Comprehensive Results Display**
Organized in intuitive tabs for easy navigation:

1. **📊 YouTube Results**
   - Summary metrics (videos analyzed, avg views, duration)
   - Generated search query variations
   - Analysis breakdown by query
   - Top performing videos with direct YouTube links

2. **💡 Insights**
   - Content strategy recommendations
   - Optimal video duration insights
   - Competition analysis
   - Market opportunity gaps
   - Strategic recommendations

3. **🎬 Initial Ideas** *(Idea Generation Mode)*
   - AI-generated video concepts
   - Detailed descriptions and target audiences
   - Recommended video lengths

4. **🔍 Criticism** *(Idea Generation Mode)*
   - AI criticism scores (1-10 scale)
   - Detailed feedback on titles and descriptions
   - Strengths and improvement suggestions

5. **✨ Final Ideas** *(Idea Generation Mode)*
   - Refined video ideas after AI criticism
   - Comparison with original ideas
   - Refinement notes and addressed issues

## 🚀 Quick Start

### **Option 1: Start Everything Together**
```bash
python start_both.py
```
This starts both the FastAPI backend and Streamlit frontend automatically.

### **Option 2: Start Separately**

**Step 1**: Start the FastAPI backend
```bash
python start_api.py
```

**Step 2**: Start the Streamlit frontend
```bash
python start_streamlit.py
```

**Step 3**: Open your browser
- **Streamlit App**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

## 🎨 User Interface Guide

### **Sidebar Configuration**
- **Topic**: Enter any YouTube topic (e.g., "Machine Learning", "Web Development")
- **Instructions**: Specify the type of content you want ideas for
- **Number of Ideas**: Choose how many video ideas to generate (1-10)
- **Action Buttons**: 
  - 📊 **Analyze Only**: Fast analysis without idea generation
  - 🧠 **Generate Ideas**: Full analysis with AI idea generation

### **Main Display Area**
- **Connection Status**: Shows if the FastAPI backend is running
- **Example Topics**: Quick-start buttons for popular topics
- **Tabbed Results**: Organized display of all analysis results
- **Interactive Elements**: Expandable sections, metrics, and direct YouTube links

## 📊 Understanding the Results

### **YouTube Analysis Results**
- **Metrics**: Key performance indicators for the analyzed videos
- **Query Variations**: AI-generated search terms for comprehensive coverage
- **Top Videos**: Best performing content with direct links to YouTube
- **Performance Data**: Views, duration, subscriber counts, and ratios

### **Content Insights**
- **Duration Recommendations**: Optimal video lengths based on data
- **Successful Topics**: Themes that perform well in your niche
- **Format Suggestions**: Types of content that engage audiences
- **Strategy Tips**: Actionable advice for content creation

### **Competition Analysis**
- **Market Saturation**: How crowded the niche is
- **Top Channels**: Leading creators in your space
- **Opportunity Gaps**: Underserved content areas
- **Viral Indicators**: What makes content go viral

### **Video Ideas (Generation Mode)**
- **Initial Ideas**: Raw AI-generated concepts
- **Criticism Scores**: AI evaluation of idea quality (1-10)
- **Refined Ideas**: Improved versions after AI feedback
- **Refinement Notes**: Explanation of what was changed and why

## 🎯 Use Cases

### **Content Creators**
- Analyze competitor performance
- Generate fresh video ideas
- Optimize video lengths
- Identify trending topics

### **Marketing Teams**
- Research YouTube landscape for clients
- Generate content strategies
- Identify influencer opportunities
- Analyze market gaps

### **Educational Channels**
- Find popular learning topics
- Optimize tutorial lengths
- Identify knowledge gaps
- Improve content strategy

### **Business Analysis**
- Market research for video content
- Competitor analysis
- Content gap identification
- Strategic planning

## 🔧 Technical Features

### **Real-time API Integration**
- Seamless connection to FastAPI backend
- Automatic error handling and retry logic
- Loading indicators for long-running operations
- Connection status monitoring

### **Responsive Design**
- Wide layout for optimal data display
- Collapsible sidebar for more screen space
- Mobile-friendly responsive design
- Professional styling with emojis and icons

### **Data Visualization**
- Interactive tables with sorting
- Metric cards with key statistics
- Progress bars and status indicators
- Expandable content sections

### **User Experience**
- Intuitive navigation with tabs
- Clear loading states and progress indicators
- Helpful tooltips and descriptions
- Error messages with actionable advice

## 🚨 Troubleshooting

### **Connection Issues**
- **Error**: "Cannot connect to FastAPI backend"
- **Solution**: Ensure `python start_api.py` is running first

### **API Key Errors**
- **Error**: API calls failing
- **Solution**: Check your `.env` file has valid `YOUTUBE_API_KEY` and `OPENAI_API_KEY`

### **Timeout Errors**
- **Error**: Request timed out
- **Solution**: YouTube analysis can take 1-3 minutes; wait or try a different topic

### **Empty Results**
- **Error**: No videos found
- **Solution**: Try broader topics or check YouTube API quotas

## 🎛️ Configuration

### **Environment Variables**
The app automatically reads from your `.env` file:
```env
YOUTUBE_API_KEY=your_youtube_api_key
OPENAI_API_KEY=your_openai_api_key
```

### **Streamlit Configuration**
Default settings:
- **Port**: 8501
- **Host**: 0.0.0.0 (accessible from any device on network)
- **Auto-reload**: Enabled for development

### **API Timeouts**
- **Basic Analysis**: 3 minutes
- **Idea Generation**: 5 minutes
- **Health Check**: 5 seconds

## 📈 Performance Tips

### **For Faster Results**
1. Use **Analyze Only** mode for quick insights
2. Start with popular, broad topics
3. Ensure stable internet connection
4. Keep API quotas in mind

### **For Better Ideas**
1. Provide specific, detailed instructions
2. Use the full **Generate Ideas** mode
3. Try different instruction styles
4. Analyze the criticism feedback

## 🔄 Development

### **Local Development**
```bash
# Install dependencies
uv sync

# Start backend (Terminal 1)
python start_api.py

# Start frontend (Terminal 2)
streamlit run streamlit_app.py

# Or start both together
python start_both.py
```

### **Customization**
- **Styling**: Modify the Streamlit configuration in `streamlit_app.py`
- **Layout**: Adjust column ratios and tab arrangements
- **Features**: Add new display functions or API endpoints
- **Branding**: Update page title, icon, and colors

## 📱 Browser Compatibility

**Tested and optimized for**:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 🆘 Support

- **Frontend Issues**: Check browser console and Streamlit logs
- **API Issues**: Check FastAPI logs at http://localhost:8000/docs
- **Connection Issues**: Verify both services are running
- **Performance Issues**: Check API quotas and internet connection

---

**Built with ❤️ using Streamlit, FastAPI, and modern web technologies** 