"""
SmartResume AI - Streamlit Frontend
AI-powered resume analyzer with beautiful UI
"""

import streamlit as st
import requests
import json
from pathlib import Path

# Configure page
st.set_page_config(
    page_title="SmartResume AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #667eea;
        color: white;
        height: 3rem;
        border-radius: 10px;
        font-size: 1.1rem;
        font-weight: 600;
        border: none;
    }
    .stButton>button:hover {
        background-color: #5568d3;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .skill-badge {
        display: inline-block;
        background-color: #e8f5e9;
        color: #2e7d32;
        padding: 0.5rem 1rem;
        margin: 0.3rem;
        border-radius: 20px;
        font-size: 0.9rem;
    }
    .missing-badge {
        display: inline-block;
        background-color: #ffebee;
        color: #c62828;
        padding: 0.5rem 1rem;
        margin: 0.3rem;
        border-radius: 20px;
        font-size: 0.9rem;
    }
    </style>
""", unsafe_allow_html=True)

# API endpoint
API_URL = "http://localhost:8000"

# Header
st.title("🎯 SmartResume AI")
st.markdown("### AI-Powered Resume Analyzer with Semantic Matching")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("ℹ️ About")
    st.info("""
    **SmartResume AI** uses advanced NLP and machine learning to:
    
    - 📄 Extract information from resumes
    - 🔍 Match skills with job requirements
    - 📊 Provide 0-100 compatibility score
    - 💡 Suggest improvements
    
    **Powered by:**
    - FastAPI Backend
    - Sentence Transformers
    - spaCy NLP
    """)
    
    st.header("⚙️ Settings")
    show_detailed_analysis = st.checkbox("Show Detailed Analysis", value=True)
    
    st.markdown("---")
    st.markdown("**Created by:** Bikee Prajapati")
    st.markdown("**GitHub:** [bikeeprajapati](https://github.com/bikeeprajapati)")

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 Upload Resume")
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=['pdf'],
        help="Upload your resume in PDF format"
    )
    
    if uploaded_file:
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        st.info(f"📦 File size: {uploaded_file.size / 1024:.2f} KB")

with col2:
    st.subheader("📋 Job Description")
    job_description = st.text_area(
        "Paste the job description here",
        height=200,
        placeholder="""Example:
We're hiring a Machine Learning Engineer with:
- Python and TensorFlow experience
- FastAPI and Docker knowledge
- Strong understanding of NLP
...
        """,
        help="Paste the complete job posting"
    )

# Optional: Manual skills input
with st.expander("➕ Add Additional Skills (Optional)", expanded=False):
    st.info("💡 If PDF parsing misses some skills, you can manually add them here")
    additional_skills = st.text_input(
        "Comma-separated skills",
        placeholder="python, javascript, mysql, git, aws",
        help="Add skills that might be missed by PDF parsing"
    )

st.markdown("---")

# Analyze button
if st.button("🚀 Analyze Resume", type="primary"):
    if not uploaded_file:
        st.error("❌ Please upload a resume PDF")
    elif not job_description or len(job_description.strip()) < 50:
        st.error("❌ Please provide a job description (minimum 50 characters)")
    else:
        with st.spinner("🔍 Analyzing your resume... This may take 10-20 seconds on first run..."):
            try:
                # Prepare the request
                files = {'resume': (uploaded_file.name, uploaded_file.getvalue(), 'application/pdf')}
                
                # Choose endpoint based on whether additional skills are provided
                if additional_skills and additional_skills.strip():
                    endpoint = f"{API_URL}/api/analyze-with-skills"
                    data = {
                        'job_description': job_description,
                        'additional_skills': additional_skills
                    }
                else:
                    endpoint = f"{API_URL}/api/analyze"
                    data = {'job_description': job_description}
                
                # Make API request
                response = requests.post(
                    endpoint,
                    files=files,
                    data=data,
                    timeout=60
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Success message
                    st.success("✅ Analysis Complete!")
                    st.markdown("---")
                    
                    # Candidate Info
                    st.header("👤 Candidate Information")
                    info_col1, info_col2 = st.columns(2)
                    with info_col1:
                        st.metric("Name", result.get('candidate_name', 'N/A'))
                    with info_col2:
                        st.metric("Email", result.get('email', 'N/A'))
                    
                    st.markdown("---")
                    
                    # Overall Score - Big Display
                    st.header("📊 Overall Match Score")
                    
                    score = result['overall_score']
                    
                    # Score color coding
                    if score >= 75:
                        score_color = "#4caf50"
                        status_emoji = "🌟"
                    elif score >= 60:
                        score_color = "#2196f3"
                        status_emoji = "✅"
                    elif score >= 45:
                        score_color = "#ff9800"
                        status_emoji = "⚠️"
                    else:
                        score_color = "#f44336"
                        status_emoji = "❌"
                    
                    # Display score
                    st.markdown(f"""
                        <div style='text-align: center; padding: 2rem; background: linear-gradient(135deg, {score_color}22 0%, {score_color}44 100%); border-radius: 15px; margin: 1rem 0;'>
                            <h1 style='font-size: 4rem; color: {score_color}; margin: 0;'>{score:.1f}/100</h1>
                            <h3 style='color: #666; margin-top: 0.5rem;'>{status_emoji} {result['score_interpretation']}</h3>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Score Breakdown
                    st.subheader("📈 Score Breakdown")
                    breakdown_cols = st.columns(3)
                    
                    breakdown = result['breakdown']
                    with breakdown_cols[0]:
                        st.metric("Keyword Match", f"{breakdown['keyword_match']:.1f}%")
                    with breakdown_cols[1]:
                        st.metric("Semantic Similarity", f"{breakdown['semantic_similarity']:.1f}%")
                    with breakdown_cols[2]:
                        st.metric("Coverage Bonus", f"{breakdown['coverage_bonus']:.1f}%")
                    
                    st.markdown("---")
                    
                    # Skills Analysis
                    st.header("🎯 Skills Analysis")
                    
                    skill_col1, skill_col2 = st.columns(2)
                    
                    with skill_col1:
                        st.metric("Skills Coverage", result['skill_coverage'])
                    with skill_col2:
                        st.metric("Total Skills Detected", result['total_resume_skills'])
                    
                    # Matching Skills
                    st.subheader("✅ Matching Skills")
                    matching_skills = result['matching_skills']
                    
                    if matching_skills:
                        skills_html = "".join([
                            f'<span class="skill-badge">✓ {skill}</span>'
                            for skill in matching_skills
                        ])
                        st.markdown(f"<div>{skills_html}</div>", unsafe_allow_html=True)
                    else:
                        st.warning("No matching skills found")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    # Missing Skills
                    st.subheader("❌ Missing Skills")
                    missing_skills = result['missing_skills']
                    
                    if missing_skills:
                        missing_html = "".join([
                            f'<span class="missing-badge">✗ {skill}</span>'
                            for skill in missing_skills[:12]  # Show top 12
                        ])
                        st.markdown(f"<div>{missing_html}</div>", unsafe_allow_html=True)
                        
                        if len(missing_skills) > 12:
                            st.caption(f"... and {len(missing_skills) - 12} more")
                    else:
                        st.success("🎉 You have all required skills!")
                    
                    st.markdown("---")
                    
                    # Recommendations
                    st.header("💡 Recommendations")
                    
                    recommendations = result['recommendations']
                    
                    if recommendations:
                        for i, rec in enumerate(recommendations[:5], 1):
                            priority_colors = {
                                'High': '🔴',
                                'Medium': '🟡',
                                'Low': '🟢'
                            }
                            
                            priority_emoji = priority_colors.get(rec['importance'], '⚪')
                            
                            with st.expander(f"{priority_emoji} {i}. {rec['skill'].upper()} - {rec['importance']} Priority"):
                                st.write(f"**Mentioned in JD:** {rec['frequency_in_jd']} times")
                                st.info(f"💡 **Action:** {rec['action']}")
                    else:
                        st.success("🎉 No recommendations - Your profile is excellent!")
                    
                    # Detailed Analysis (Optional)
                    if show_detailed_analysis:
                        st.markdown("---")
                        st.header("🔬 Detailed Analysis")
                        
                        with st.expander("View Raw JSON Response"):
                            st.json(result)
                    
                else:
                    st.error(f"❌ Error: {response.status_code}")
                    st.error(response.text)
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to the API server")
                st.info("💡 Make sure the FastAPI backend is running on http://localhost:8000")
                st.code("cd backend/app\nuvicorn main:app --reload", language="bash")
                
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>🎓 Built with FastAPI, Streamlit, and Sentence Transformers</p>
        <p>💻 Project by <strong>Bikee Prajapati</strong> | Information Management Student</p>
    </div>
""", unsafe_allow_html=True)