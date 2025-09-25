"""
Streamlit Frontend Interface

This module provides the main Streamlit interface for the AI Judge Code Reviewer,
including code submission, analysis display, and interactive feedback features.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import os
from typing import Dict, List, Any

# Import our modules
from app.config import config
from app.utils import (
    detect_language_from_code, format_code_for_analysis, validate_file_upload,
    format_confidence_display, create_analysis_summary, display_error_message,
    display_success_message, display_warning_message, display_info_message,
    categorize_feedback, save_analysis_result, load_analysis_result
)
from ai_module.analyzer import CodeAnalyzer
from groq_api.query import GroqAPI

# Page configuration
st.set_page_config(
    page_title="AI Judge Code Reviewer",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .analysis-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #1f77b4;
    }
    .issue-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #ff6b6b;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .suggestion-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #4ecdc4;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 0.5rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .confidence-high { color: #28a745; }
    .confidence-medium { color: #ffc107; }
    .confidence-low { color: #dc3545; }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    if 'current_analysis' not in st.session_state:
        st.session_state.current_analysis = None
    if 'groq_api' not in st.session_state:
        try:
            st.session_state.groq_api = GroqAPI()
        except ValueError as e:
            st.session_state.groq_api = None
            st.error(f"Groq API initialization failed: {e}")
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = CodeAnalyzer(st.session_state.groq_api)

def render_header():
    """Render the main header."""
    st.markdown('<h1 class="main-header">⚖️ AI Judge Code Reviewer</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            AI-powered code analysis for syntax, quality, performance, security, and testing
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render the sidebar with configuration options."""
    st.sidebar.title("🔧 Configuration")
    
    # Analysis options
    st.sidebar.subheader("Analysis Options")
    enable_syntax = st.sidebar.checkbox("Syntax Analysis", value=True, help="Check for syntax errors and style issues")
    enable_quality = st.sidebar.checkbox("Code Quality", value=True, help="Analyze code smells and refactoring opportunities")
    enable_performance = st.sidebar.checkbox("Performance", value=True, help="Evaluate performance and optimization opportunities")
    enable_security = st.sidebar.checkbox("Security", value=True, help="Scan for security vulnerabilities")
    enable_testing = st.sidebar.checkbox("Testing", value=True, help="Assess test coverage and quality")
    enable_formatting = st.sidebar.checkbox("Formatting", value=True, help="Check code formatting and style")
    
    # Confidence threshold
    st.sidebar.subheader("Confidence Settings")
    min_confidence = st.sidebar.slider(
        "Minimum Confidence Score",
        min_value=0.0,
        max_value=1.0,
        value=config.MIN_CONFIDENCE_SCORE,
        step=0.1,
        help="Only show suggestions above this confidence level"
    )
    
    # Language selection
    st.sidebar.subheader("Language Settings")
    language_hint = st.sidebar.selectbox(
        "Programming Language",
        ["Auto-detect"] + config.SUPPORTED_LANGUAGES,
        help="Select language or let the system auto-detect"
    )
    
    # Advanced options
    with st.sidebar.expander("Advanced Options"):
        show_raw_analysis = st.checkbox("Show Raw AI Analysis", value=False)
        enable_caching = st.checkbox("Enable Analysis Caching", value=True)
        max_analysis_time = st.number_input(
            "Max Analysis Time (seconds)",
            min_value=10,
            max_value=60,
            value=config.MAX_ANALYSIS_TIME,
            step=5
        )
    
    return {
        "analysis_options": {
            "syntax": enable_syntax,
            "quality": enable_quality,
            "performance": enable_performance,
            "security": enable_security,
            "testing": enable_testing,
            "formatting": enable_formatting
        },
        "min_confidence": min_confidence,
        "language_hint": language_hint,
        "show_raw_analysis": show_raw_analysis,
        "enable_caching": enable_caching,
        "max_analysis_time": max_analysis_time
    }

def render_code_input():
    """Render code input section."""
    st.subheader("📝 Code Input")
    
    input_method = st.radio(
        "Choose input method:",
        ["Paste Code", "Upload File"],
        horizontal=True
    )
    
    code = ""
    language = ""
    filename = ""
    
    if input_method == "Paste Code":
        code = st.text_area(
            "Enter your code:",
            height=300,
            placeholder="Paste your code here...",
            help="Enter the code you want to analyze"
        )
        
    else:  # Upload File
        uploaded_file = st.file_uploader(
            "Upload a code file:",
            type=['py', 'js', 'jsx', 'java', 'cpp', 'c', 'go', 'rb', 'php'],
            help="Upload a code file for analysis"
        )
        
        if uploaded_file:
            is_valid, error_msg = validate_file_upload(uploaded_file)
            if is_valid:
                code = uploaded_file.read().decode('utf-8')
                filename = uploaded_file.name
                language = config.get_language_from_extension(os.path.splitext(filename)[1])
            else:
                display_error_message("File validation failed", error_msg)
    
    return code, language, filename

def render_analysis_results(analysis_result: Dict[str, Any], settings: Dict[str, Any]):
    """Render analysis results with interactive visualizations."""
    if not analysis_result:
        return
    
    # Overall score and summary
    st.subheader("📊 Analysis Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        overall_score = analysis_result.get("overall_score", 0)
        st.metric(
            label="Overall Score",
            value=f"{overall_score:.1f}/100",
            delta=f"{overall_score - 70:.1f}" if overall_score != 70 else None
        )
    
    with col2:
        total_issues = len(analysis_result.get("issues", []))
        st.metric(
            label="Total Issues",
            value=total_issues,
            delta=f"-{total_issues}" if total_issues > 0 else None
        )
    
    with col3:
        confidence_scores = analysis_result.get("confidence_scores", {})
        overall_confidence = confidence_scores.get("overall", 0.5)
        confidence_text, confidence_color = format_confidence_display(overall_confidence)
        st.metric(
            label="Confidence",
            value=f"{overall_confidence:.1%}",
            help=confidence_text
        )
    
    with col4:
        code_metrics = analysis_result.get("code_metrics", {})
        lines_of_code = code_metrics.get("code_lines", 0)
        st.metric(
            label="Lines of Code",
            value=lines_of_code
        )
    
    # Summary text
    summary = analysis_result.get("summary", "No summary available")
    st.markdown(f"**Summary:** {summary}")
    
    # Confidence visualization
    if confidence_scores:
        render_confidence_chart(confidence_scores)
    
    # Issues by category
    issues = analysis_result.get("issues", [])
    if issues:
        render_issues_analysis(issues, settings)
    
    # Recommendations
    recommendations = analysis_result.get("recommendations", [])
    if recommendations:
        render_recommendations(recommendations)
    
    # Code metrics
    render_code_metrics(code_metrics)
    
    # Raw analysis (if enabled)
    if settings.get("show_raw_analysis"):
        render_raw_analysis(analysis_result)

def render_confidence_chart(confidence_scores: Dict[str, float]):
    """Render confidence scores as a radar chart."""
    st.subheader("🎯 Confidence Scores by Category")
    
    categories = list(confidence_scores.keys())
    values = list(confidence_scores.values())
    
    if len(categories) > 1:
        # Create radar chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],  # Close the radar chart
            theta=categories + [categories[0]],
            fill='toself',
            name='Confidence',
            line_color='rgb(31, 119, 180)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )),
            showlegend=False,
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        # Simple bar chart for single category
        df = pd.DataFrame({
            'Category': categories,
            'Confidence': values
        })
        
        fig = px.bar(df, x='Category', y='Confidence', 
                    title='Confidence Scores',
                    color='Confidence',
                    color_continuous_scale='RdYlGn')
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)

def render_issues_analysis(issues: List[Dict[str, Any]], settings: Dict[str, Any]):
    """Render issues analysis with filtering and categorization."""
    st.subheader("🔍 Issues Analysis")
    
    # Filter issues by confidence
    min_confidence = settings.get("min_confidence", 0.7)
    filtered_issues = [issue for issue in issues if issue.get("confidence", 0) >= min_confidence]
    
    if not filtered_issues:
        st.info(f"No issues found above confidence threshold of {min_confidence:.1%}")
        return
    
    # Categorize issues
    categorized_issues = categorize_feedback({"issues": filtered_issues})
    
    # Create tabs for each category
    category_tabs = []
    for category, category_issues in categorized_issues.items():
        if category_issues:
            category_name = config.ANALYSIS_CATEGORIES.get(category, category.title())
            category_tabs.append((category_name, category, category_issues))
    
    if category_tabs:
        tab_names = [tab[0] for tab in category_tabs]
        tabs = st.tabs(tab_names)
        
        for i, (tab_name, category, category_issues) in enumerate(category_tabs):
            with tabs[i]:
                st.write(f"Found {len(category_issues)} issues in {tab_name.lower()}")
                
                for issue in category_issues:
                    render_issue_card(issue)

def render_issue_card(issue: Dict[str, Any]):
    """Render individual issue card."""
    severity = issue.get("severity", "medium")
    confidence = issue.get("confidence", 0.5)
    
    # Color coding based on severity
    severity_colors = {
        "error": "#dc3545",
        "high": "#fd7e14",
        "medium": "#ffc107",
        "warning": "#20c997",
        "low": "#6c757d",
        "info": "#17a2b8"
    }
    
    color = severity_colors.get(severity, "#6c757d")
    confidence_text, confidence_color = format_confidence_display(confidence)
    
    with st.container():
        st.markdown(f"""
        <div class="issue-card" style="border-left-color: {color};">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h4 style="margin: 0; color: {color};">{severity.title()}</h4>
                <span style="color: {confidence_color};">{confidence_text}</span>
            </div>
            <p style="margin: 0.5rem 0;"><strong>Line {issue.get('line', 'N/A')}:</strong> {issue.get('message', 'No message')}</p>
            {f'<p style="margin: 0.5rem 0; color: #666;"><strong>Suggestion:</strong> {issue.get("suggestion", "No suggestion available")}</p>' if issue.get('suggestion') else ''}
        </div>
        """, unsafe_allow_html=True)

def render_recommendations(recommendations: List[str]):
    """Render recommendations section."""
    st.subheader("💡 Recommendations")
    
    for i, recommendation in enumerate(recommendations, 1):
        st.markdown(f"""
        <div class="suggestion-card">
            <h4 style="margin: 0 0 0.5rem 0;">{i}. {recommendation}</h4>
        </div>
        """, unsafe_allow_html=True)

def render_code_metrics(metrics: Dict[str, Any]):
    """Render code metrics visualization."""
    st.subheader("📈 Code Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Lines of code breakdown
        labels = ['Code Lines', 'Comment Lines', 'Blank Lines']
        values = [
            metrics.get('code_lines', 0),
            metrics.get('comment_lines', 0),
            metrics.get('blank_lines', 0)
        ]
        
        if sum(values) > 0:
            fig = px.pie(values=values, names=labels, title='Code Composition')
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Complexity metrics
        complexity_data = {
            'Metric': ['Cyclomatic Complexity', 'Maintainability Index', 'Avg Line Length'],
            'Value': [
                metrics.get('cyclomatic_complexity', 0),
                metrics.get('maintainability_index', 0),
                metrics.get('average_line_length', 0)
            ]
        }
        
        df = pd.DataFrame(complexity_data)
        fig = px.bar(df, x='Metric', y='Value', title='Complexity Metrics')
        st.plotly_chart(fig, use_container_width=True)

def render_raw_analysis(analysis_result: Dict[str, Any]):
    """Render raw AI analysis data."""
    st.subheader("🔬 Raw Analysis Data")
    
    with st.expander("View Raw Analysis", expanded=False):
        st.json(analysis_result)

def render_analysis_history():
    """Render analysis history."""
    st.subheader("📚 Analysis History")
    
    if not st.session_state.analysis_history:
        st.info("No analysis history available. Submit some code for analysis!")
        return
    
    # Create a dataframe for the history
    history_data = []
    for i, analysis in enumerate(st.session_state.analysis_history):
        history_data.append({
            'Index': i + 1,
            'Timestamp': analysis.get('timestamp', 'Unknown'),
            'Language': analysis.get('language', 'Unknown'),
            'Score': analysis.get('overall_score', 0),
            'Issues': len(analysis.get('issues', [])),
            'Confidence': analysis.get('confidence_scores', {}).get('overall', 0)
        })
    
    df = pd.DataFrame(history_data)
    
    # Display history table
    st.dataframe(df, use_container_width=True)
    
    # Allow selection of historical analysis
    if len(history_data) > 0:
        selected_index = st.selectbox(
            "Select analysis to view:",
            range(len(history_data)),
            format_func=lambda x: f"Analysis {x + 1} - {history_data[x]['Language']} - Score: {history_data[x]['Score']:.1f}"
        )
        
        if st.button("View Selected Analysis"):
            st.session_state.current_analysis = st.session_state.analysis_history[selected_index]
            st.experimental_rerun()

def main():
    """Main application function."""
    initialize_session_state()
    render_header()
    
    # Sidebar configuration
    settings = render_sidebar()
    
    # Main content tabs
    tab1, tab2, tab3 = st.tabs(["🔍 Code Analysis", "📊 Analysis History", "ℹ️ About"])
    
    with tab1:
        # Code input
        code, detected_language, filename = render_code_input()
        
        # Language selection
        if detected_language:
            st.info(f"Detected language: **{detected_language}**")
            language = detected_language
        else:
            language = settings["language_hint"] if settings["language_hint"] != "Auto-detect" else None
        
        # Analysis button
        analyze_button = st.button(
            "🚀 Analyze Code",
            type="primary",
            disabled=not code.strip() or st.session_state.groq_api is None
        )
        
        if analyze_button and code.strip():
            with st.spinner("Analyzing code... This may take a few moments."):
                try:
                    # Perform analysis
                    analysis_result = st.session_state.analyzer.analyze_code(
                        code=code,
                        language=language,
                        analysis_options=settings["analysis_options"]
                    )
                    
                    # Store in session state
                    st.session_state.current_analysis = analysis_result
                    st.session_state.analysis_history.insert(0, analysis_result)
                    
                    # Limit history size
                    if len(st.session_state.analysis_history) > 10:
                        st.session_state.analysis_history = st.session_state.analysis_history[:10]
                    
                    display_success_message("Analysis completed successfully!")
                    
                except Exception as e:
                    display_error_message("Analysis failed", str(e))
        
        # Display results
        if st.session_state.current_analysis:
            render_analysis_results(st.session_state.current_analysis, settings)
            
            # Download results
            st.subheader("💾 Download Results")
            analysis_json = json.dumps(st.session_state.current_analysis, indent=2)
            st.download_button(
                label="Download Analysis Results (JSON)",
                data=analysis_json,
                file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with tab2:
        render_analysis_history()
    
    with tab3:
        render_about_page()

def render_about_page():
    """Render the about page."""
    st.subheader("About AI Judge Code Reviewer")
    
    st.markdown("""
    ### 🎯 Purpose
    The AI Judge Code Reviewer is an intelligent code analysis tool that leverages AI to provide 
    comprehensive feedback on code quality, performance, security, and best practices.
    
    ### ✨ Features
    - **Syntax Analysis**: Detect syntax errors and style issues
    - **Code Quality**: Identify code smells and refactoring opportunities  
    - **Performance Analysis**: Evaluate time complexity and optimization opportunities
    - **Security Scanning**: Detect potential security vulnerabilities
    - **Testing Assessment**: Analyze test coverage and quality
    - **Code Formatting**: Check adherence to coding standards
    
    ### 🔧 Technology Stack
    - **Frontend**: Streamlit
    - **AI Engine**: Groq API with LangChain
    - **Analysis**: Custom pattern matching and AST parsing
    - **Visualization**: Plotly for interactive charts
    
    ### 📊 Supported Languages
    - Python
    - JavaScript/TypeScript
    - Java
    - C/C++
    - Go
    - Ruby
    - PHP
    
    ### 🚀 Getting Started
    1. Paste your code or upload a file
    2. Configure analysis options in the sidebar
    3. Click "Analyze Code" to start the analysis
    4. Review the results and implement suggestions
    
    ### ⚠️ Important Notes
    - This tool is for educational and development assistance purposes
    - Always review AI suggestions before implementing changes
    - Low confidence scores indicate manual review is recommended
    - Keep your Groq API key secure and don't share it
    
    ### 📞 Support
    For issues or suggestions, please refer to the project documentation or contact the development team.
    """)
    
    # System information
    st.subheader("System Information")
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Supported Languages", len(config.SUPPORTED_LANGUAGES))
        st.metric("Analysis Categories", len(config.ANALYSIS_CATEGORIES))
    
    with col2:
        st.metric("Max Code Length", f"{config.MAX_CODE_LENGTH:,} characters")
        st.metric("Analysis History", len(st.session_state.analysis_history))

if __name__ == "__main__":
    main()
