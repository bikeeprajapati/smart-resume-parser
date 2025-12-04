"""
Test client for SmartResume AI API
Tests the /api/analyze endpoint
"""

import requests
import json

# API endpoint
API_URL = "http://localhost:8000"

# Sample job description
JOB_DESCRIPTION = """
Machine Learning Engineer - AI Team

We're seeking a talented ML Engineer to build and deploy production ML systems.

Required Skills:
- 3+ years of experience with Python and Machine Learning
- Strong knowledge of TensorFlow or PyTorch
- Experience with FastAPI for model deployment
- Proficiency in Docker and containerization
- Experience with NLP and text processing
- Knowledge of Django or Flask
- Git version control
- SQL databases (MySQL/PostgreSQL)
- Experience with pandas, numpy, scikit-learn

Preferred:
- Cloud platforms (AWS/GCP)
- Streamlit or Gradio for ML demos
- CI/CD pipeline experience
- Experience with transformers and Hugging Face

Responsibilities:
- Design and implement ML models for text analysis
- Build REST APIs for model serving
- Deploy models to production using Docker
- Collaborate with data scientists and engineers
"""


def test_health():
    """Test health endpoint"""
    print("\n" + "=" * 70)
    print("🔍 Testing Health Endpoint")
    print("=" * 70)
    
    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print("✅ API is healthy")
            print(f"Version: {data.get('version')}")
            print(f"Services: {data.get('services')}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def test_analyze(resume_path: str = "Bikee Prajapati.pdf"):
    """Test analyze endpoint"""
    print("\n" + "=" * 70)
    print("🎯 Testing Resume Analysis")
    print("=" * 70)
    
    try:
        # Prepare files and data
        with open(resume_path, 'rb') as f:
            files = {'resume': (resume_path, f, 'application/pdf')}
            data = {'job_description': JOB_DESCRIPTION}
            
            print(f"\n📤 Uploading: {resume_path}")
            print(f"📄 JD Length: {len(JOB_DESCRIPTION)} characters")
            print("\n⏳ Analyzing... (this may take 10-20 seconds on first run)")
            
            # Make request
            response = requests.post(
                f"{API_URL}/api/analyze",
                files=files,
                data=data,
                timeout=60
            )
        
        if response.status_code == 200:
            result = response.json()
            
            print("\n" + "=" * 70)
            print("📊 ANALYSIS RESULTS")
            print("=" * 70)
            
            print(f"\n👤 Candidate: {result.get('candidate_name')}")
            print(f"📧 Email: {result.get('email')}")
            
            score = result.get('overall_score', 0)
            print(f"\n🎯 OVERALL SCORE: {score}/100")
            print(f"📈 Status: {result.get('score_interpretation')}")
            
            breakdown = result.get('breakdown', {})
            print(f"\n📊 Score Breakdown:")
            print(f"  • Keyword Match:       {breakdown.get('keyword_match', 0):.1f}%")
            print(f"  • Semantic Similarity: {breakdown.get('semantic_similarity', 0):.1f}%")
            print(f"  • Coverage Bonus:      {breakdown.get('coverage_bonus', 0):.1f}%")
            
            print(f"\n💰 Skills: {result.get('skill_coverage')}")
            print(f"📦 Total Resume Skills: {result.get('total_resume_skills')}")
            
            matching = result.get('matching_skills', [])
            print(f"\n✅ Matching Skills ({len(matching)}):")
            for skill in matching[:10]:
                print(f"  • {skill}")
            
            missing = result.get('missing_skills', [])
            print(f"\n❌ Missing Skills ({len(missing)}):")
            for skill in missing[:8]:
                print(f"  • {skill}")
            
            recommendations = result.get('recommendations', [])
            print(f"\n🎓 Top Recommendations:")
            for i, rec in enumerate(recommendations[:5], 1):
                print(f"\n  {i}. {rec['skill'].upper()} [{rec['importance']} Priority]")
                print(f"     💡 {rec['action']}")
            
            print("\n" + "=" * 70)
            print("✅ Analysis Complete!")
            print("=" * 70)
            
            return result
            
        else:
            print(f"\n❌ Analysis failed: {response.status_code}")
            print(f"Error: {response.text}")
            
    except FileNotFoundError:
        print(f"\n❌ Resume file not found: {resume_path}")
        print("💡 Make sure the PDF is in the current directory")
    except requests.exceptions.ConnectionError:
        print("\n❌ Could not connect to API")
        print("💡 Make sure the server is running: uvicorn main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


def test_extract(resume_path: str = "Bikee Prajapati.pdf"):
    """Test extract endpoint"""
    print("\n" + "=" * 70)
    print("📄 Testing Resume Extraction")
    print("=" * 70)
    
    try:
        with open(resume_path, 'rb') as f:
            files = {'resume': (resume_path, f, 'application/pdf')}
            
            response = requests.post(
                f"{API_URL}/api/extract",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ Extraction successful!")
            print(f"\n📊 Results:")
            print(f"  • Name: {result.get('name')}")
            print(f"  • Email: {result.get('contact_info', {}).get('emails')}")
            print(f"  • Skills Detected: {result.get('total_skills')}")
            print(f"  • Text Length: {result.get('text_length')} chars")
            print(f"\n🎯 Skills Found:")
            for skill in result.get('skills_detected', [])[:15]:
                print(f"  • {skill}")
        else:
            print(f"❌ Extraction failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("🚀 SMARTRESUME AI - API TEST SUITE")
    print("=" * 70)
    
    # Run tests
    test_health()
    test_extract()
    test_analyze()
    
    print("\n" + "=" * 70)
    print("✨ Testing Complete!")
    print("=" * 70)
    print("\n💡 Next steps:")
    print("  1. Check the results above")
    print("  2. Try with different resumes and job descriptions")
    print("  3. Build a frontend to make it user-friendly!")
    print("=" * 70)