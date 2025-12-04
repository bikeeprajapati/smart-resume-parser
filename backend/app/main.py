"""
SmartResume AI - FastAPI Backend
AI-powered resume analyzer with semantic matching
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import shutil
import os
from pathlib import Path
import tempfile

# Import our services
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from services.pdf_parser import ResumeParser
    from services.nlp_processor import NLPProcessor
    from services.matcher import ResumeMatcher
except ImportError:
    # Fallback for different directory structures
    from backend.app.services.pdf_parser import ResumeParser
    from backend.app.services.nlp_processor import NLPProcessor
    from backend.app.services.matcher import ResumeMatcher

# Initialize FastAPI app
app = FastAPI(
    title="SmartResume AI",
    description="AI-powered resume analyzer with semantic matching and skill recommendations",
    version="1.0.0"
)

# CORS middleware (allows frontend to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services (lazy loading for faster startup)
nlp_processor = None
matcher = None

def get_nlp_processor():
    """Lazy load NLP processor"""
    global nlp_processor
    if nlp_processor is None:
        nlp_processor = NLPProcessor()
    return nlp_processor

def get_matcher():
    """Lazy load matcher (downloads model on first use)"""
    global matcher
    if matcher is None:
        matcher = ResumeMatcher()
    return matcher


# === Pydantic Models (Request/Response schemas) ===

class AnalysisResponse(BaseModel):
    """Response model for resume analysis"""
    candidate_name: Optional[str] = Field(description="Candidate name")
    email: Optional[str] = Field(description="Candidate email")
    overall_score: float = Field(description="Match score (0-100)")
    score_interpretation: str = Field(description="Score category")
    breakdown: Dict[str, float] = Field(description="Score components")
    matching_skills: List[str] = Field(description="Skills that match")
    missing_skills: List[str] = Field(description="Required skills missing")
    extra_skills: List[str] = Field(description="Bonus skills")
    skill_coverage: str = Field(description="X/Y skills matched")
    recommendations: List[Dict] = Field(description="Actionable suggestions")
    total_resume_skills: int = Field(description="Total skills detected")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    services: Dict[str, bool]


# === API Endpoints ===

@app.get("/", response_model=Dict)
async def root():
    """Root endpoint with API information"""
    return {
        "message": "SmartResume AI API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "analyze": "/api/analyze (POST)",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    Returns status of all services
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "pdf_parser": True,
            "nlp_processor": nlp_processor is not None,
            "matcher": matcher is not None
        }
    }


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    resume: UploadFile = File(..., description="PDF resume file"),
    job_description: str = Form(..., description="Job description text")
):
    """
    Analyze resume against job description
    
    **Parameters:**
    - resume: PDF file upload
    - job_description: Text of the job posting
    
    **Returns:**
    - Match score (0-100)
    - Matching and missing skills
    - Personalized recommendations
    """
    
    # Validate file type
    if not resume.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )
    
    # Validate job description
    if len(job_description.strip()) < 50:
        raise HTTPException(
            status_code=400,
            detail="Job description too short (minimum 50 characters)"
        )
    
    # Save uploaded file temporarily
    temp_dir = tempfile.mkdtemp()
    temp_file_path = os.path.join(temp_dir, resume.filename)
    
    try:
        # Save uploaded file
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(resume.file, buffer)
        
        # Parse resume
        parser = ResumeParser(temp_file_path)
        resume_data = parser.parse()
        
        # Process with NLP
        nlp = get_nlp_processor()
        
        # Extract skills from full resume text (more robust)
        resume_skills = list(nlp.extract_skills(resume_data['raw_text']))
        
        # Process job description
        jd_processed = nlp.process_job_description(job_description)
        
        # Perform matching
        match_engine = get_matcher()
        results = match_engine.calculate_comprehensive_score(
            resume_data={'raw_text': resume_data['raw_text']},
            jd_data={'raw_text': job_description},
            resume_processed={'skills': resume_skills},
            jd_processed=jd_processed
        )
        
        # Determine score interpretation
        score = results['overall_score']
        if score >= 75:
            interpretation = "Excellent Match - Strong Candidate"
        elif score >= 60:
            interpretation = "Good Match - Qualified Candidate"
        elif score >= 45:
            interpretation = "Fair Match - Some Skill Gaps"
        else:
            interpretation = "Poor Match - Significant Gaps"
        
        # Extract email (first one if multiple)
        email = resume_data['contact_info']['emails'][0] if resume_data['contact_info']['emails'] else None
        
        # Build response
        response = AnalysisResponse(
            candidate_name=resume_data['name'],
            email=email,
            overall_score=results['overall_score'],
            score_interpretation=interpretation,
            breakdown=results['breakdown'],
            matching_skills=results['matching_skills'],
            missing_skills=results['missing_skills'][:15],  # Top 15
            extra_skills=results.get('extra_skills', [])[:10],  # Top 10
            skill_coverage=results['skill_coverage'],
            recommendations=results['recommendations'][:10],  # Top 10
            total_resume_skills=results.get('total_resume_skills', len(resume_skills))
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )
    
    finally:
        # Cleanup temporary files
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


@app.post("/api/extract")
async def extract_resume_data(
    resume: UploadFile = File(..., description="PDF resume file")
):
    """
    Extract structured data from resume (without matching)
    Useful for testing PDF parsing
    """
    
    if not resume.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    temp_dir = tempfile.mkdtemp()
    temp_file_path = os.path.join(temp_dir, resume.filename)
    
    try:
        # Save file
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(resume.file, buffer)
        
        # Parse
        parser = ResumeParser(temp_file_path)
        resume_data = parser.parse()
        
        # Extract skills
        nlp = get_nlp_processor()
        skills = list(nlp.extract_skills(resume_data['raw_text']))
        
        return {
            "name": resume_data['name'],
            "contact_info": resume_data['contact_info'],
            "skills_detected": skills,
            "total_skills": len(skills),
            "text_length": len(resume_data['raw_text']),
            "sections_found": [k for k, v in resume_data['sections'].items() if v]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")
    
    finally:
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


# === Startup Event ===

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("=" * 70)
    print("🚀 SmartResume AI API Starting...")
    print("=" * 70)
    print("\n📦 Services will be initialized on first request")
    print("💡 This allows faster startup time")
    print("\n✅ API is ready!")
    print("📖 Documentation: http://localhost:8000/docs")
    print("=" * 70)


# === Run with: uvicorn main:app --reload ===
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )