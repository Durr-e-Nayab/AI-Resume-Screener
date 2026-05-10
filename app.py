import streamlit as st
from PyPDF2 import PdfReader
import spacy
import pandas as pd
import plotly.express as px

# Load AI Model for Natural Language Processing
try:
    nlp = spacy.load('en_core_web_sm')
except:
    # Fallback if model isn't loaded properly
    st.error("AI Model not found. Please run 'python -m spacy download en_core_web_sm' in terminal.")

# --- Professional Page Configuration ---
st.set_page_config(page_title="AI Resume Screening System", layout="wide")

# Custom CSS for a professional look
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { width: 100%; border-radius: 8px; height: 3em; background-color: #007bff; color: white; font-weight: bold; }
    .stHeader { color: #1e293b; }
    </style>
    """, unsafe_allow_html=True)

# --- Header Section ---
st.title("📄 AI-Powered Resume Screening & Analytics")
st.markdown("#### *Automated Candidate Evaluation and Ranking System*")
st.write("Developed for Final Internship Project Evaluation.")
st.divider()

# --- Sidebar Configuration ---
st.sidebar.header("Job Parameters")
job_description = st.sidebar.text_area(
    "Target Skills / Job Description:", 
    placeholder="e.g., Python, Machine Learning, Data Analysis, SQL",
    help="Enter the key skills required for the role, separated by commas."
)

# --- File Management ---
st.subheader("Candidate Data Input")
uploaded_files = st.file_uploader(
    "Upload Resumes (PDF Format)", 
    type=["pdf"], 
    accept_multiple_files=True
)

def get_pdf_text(pdf_file):
    """Extracts text from uploaded PDF files."""
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content
    return text

# --- Core Analysis Logic ---
if st.button("Execute Screening Analysis"):
    if uploaded_files and job_description:
        results = []
        # Pre-process job description using NLP
        target_skills = [s.strip().lower() for s in job_description.split(",") if s.strip()]

        for file in uploaded_files:
            with st.spinner(f"Analyzing {file.name}..."):
                text = get_pdf_text(file).lower()
                
                # Skill matching logic
                found_skills = [skill for skill in target_skills if skill in text]
                
                # Calculate Match Percentage
                if target_skills:
                    score = round((len(found_skills) / len(target_skills)) * 100, 2)
                else:
                    score = 0
                
                # Determine Selection Status based on logic
                if score >= 75:
                    status = "Highly Qualified"
                elif score >= 40:
                    status = "Potential Match"
                else:
                    status = "Not Recommended"
                
                results.append({
                    "Candidate Name": file.name,
                    "Match Score (%)": score,
                    "Identified Skills": ", ".join(found_skills) if found_skills else "None Identified",
                    "Evaluation Status": status
                })

        # Create DataFrame for results
        df = pd.DataFrame(results)

        # --- Visual Analytics Section ---
        st.divider()
        col1, col2 = st.columns([1, 1], gap="large")
        
        with col1:
            st.subheader("📊 Comparative Ranking")
            fig = px.bar(
                df, 
                x='Candidate Name', 
                y='Match Score (%)', 
                color='Match Score (%)',
                color_continuous_scale='Viridis',
                title="Skill Matching Score by Candidate"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("📋 Screening Summary")
            # Styling the table for better readability
            st.dataframe(df, use_container_width=True)

        # --- Final Actions ---
        st.success("✅ Analysis successfully completed. Evaluation metrics generated.")
        
        # Download Feature for HR/Recruiter
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Screening Report (CSV)",
            data=csv,
            file_name='resume_screening_report.csv',
            mime='text/csv',
        )
    else:
        st.error("Missing Information: Please ensure both Job Description and Resumes are provided.")

# Footer info
st.sidebar.markdown("---")
st.sidebar.info("SoftGrowTech Internship Final Project")