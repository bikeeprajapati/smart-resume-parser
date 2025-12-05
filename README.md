# 🎯 SmartResume AI

> AI-powered resume analyzer that matches resumes to job descriptions using advanced NLP and semantic similarity

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-red.svg)](https://streamlit.io/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

## 📋 Table of Contents

- [Features](#features)
- [Demo](#demo)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Docker Deployment](#docker-deployment)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

## ✨ Features

- 📄 **PDF Resume Parsing** - Extracts text and metadata from PDF resumes
- 🔍 **Semantic Matching** - Uses sentence transformers for intelligent comparison
- 📊 **0-100 Scoring System** - Multi-factor scoring algorithm (keyword + semantic + coverage)
- 🎯 **Skill Detection** - Identifies 250+ technical skills automatically
- 💡 **Smart Recommendations** - Provides actionable feedback to improve match
- 🚀 **FastAPI Backend** - High-performance REST API
- 🎨 **Streamlit Frontend** - Beautiful, interactive web interface
- 🐳 **Docker Ready** - One-command deployment

## 🎥 Demo

### Main Interface
*Upload your resume and paste a job description to get instant analysis*

### Sample Output
```
Overall Score: 68.5/100
Status: Good Match - Qualified Candidate

Matching Skills (14):
✓ python  ✓ django  ✓ tensorflow  ✓ docker  ✓ fastapi
✓ git  ✓ mysql  ✓ pandas  ✓ numpy  ...

Missing Skills (8):
✗ aws  ✗ kubernetes  ✗ pytorch  ...

Top Recommendations:
1. AWS [High Priority]
   💡 Consider AWS Cloud Practitioner certification
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **spaCy** - Industrial-strength NLP
- **sentence-transformers** - Semantic text embeddings
- **pdfplumber** - PDF text extraction
- **scikit-learn** - Cosine similarity calculation

### Frontend
- **Streamlit** - Rapid web app development

### DevOps
- **Docker** - Containerization
- **Supervisor** - Process management
- **Uvicorn** - ASGI server

## 🏗️ Architecture

```
┌─────────────────┐
│   Streamlit UI  │ (Port 8501)
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│  FastAPI Server │ (Port 8000)
└────────┬────────┘
         │
    ┌────┴────┬─────────┬─────────┐
    ▼         ▼         ▼         ▼
┌────────┐ ┌─────┐ ┌────────┐ ┌─────────┐
│  PDF   │ │ NLP │ │Sentence│ │ Matcher │
│ Parser │ │ Pro-│ │Trans-  │ │ Engine  │
│        │ │cessor│ │formers │ │         │
└────────┘ └─────┘ └────────┘ └─────────┘
```

## 📦 Installation

### Prerequisites
- Python 3.11+
- pip
- Docker (optional, for containerized deployment)

### Option 1: Local Development

1. **Clone the repository**
```bash
git clone https://github.com/bikeeprajapati/smartresume-ai.git
cd smartresume-ai
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
pip install -r requirements-frontend.txt
python -m spacy download en_core_web_sm
```

4. **Run the application**

**Terminal 1 - Backend:**
```bash
cd backend/app
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
streamlit run app.py
```

5. **Access the application**
- Frontend: http://localhost:8501
- API Docs: http://localhost:8000/docs

### Option 2: Docker Deployment

1. **Build and run**
```bash
docker build -t smartresume-ai .
docker run -p 8000:8000 -p 8501:8501 smartresume-ai
```

2. **Access the application**
- Frontend: http://localhost:8501
- API: http://localhost:8000

## 🚀 Usage

### Web Interface (Streamlit)

1. Open http://localhost:8501
2. Upload your resume (PDF format)
3. Paste the job description
4. Click "Analyze Resume"
5. View your match score and recommendations

### API Usage (curl)

```bash
curl -X POST "http://localhost:8000/api/analyze" \
  -F "resume=@path/to/resume.pdf" \
  -F "job_description=We are hiring a Machine Learning Engineer..."
```

### Python Client

```python
import requests

with open('resume.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/analyze',
        files={'resume': f},
        data={'job_description': 'Job description text here...'}
    )

result = response.json()
print(f"Match Score: {result['overall_score']}/100")
```

## 📚 API Documentation

### Endpoints

#### `GET /health`
Health check endpoint
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

#### `POST /api/analyze`
Analyze resume against job description

**Request:**
- `resume` (file): PDF file
- `job_description` (string): Job posting text

**Response:**
```json
{
  "candidate_name": "John Doe",
  "email": "john@example.com",
  "overall_score": 68.5,
  "score_interpretation": "Good Match - Qualified Candidate",
  "breakdown": {
    "keyword_match": 65.0,
    "semantic_similarity": 72.3,
    "coverage_bonus": 65.0
  },
  "matching_skills": ["python", "django", "docker"],
  "missing_skills": ["aws", "kubernetes"],
  "recommendations": [...]
}
```

#### `POST /api/extract`
Extract data from resume without matching
```json
{
  "name": "John Doe",
  "skills_detected": ["python", "java"],
  "total_skills": 15
}
```

**Interactive API Docs:** http://localhost:8000/docs

## 🐳 Docker Deployment

### Single Container (Recommended)

```bash
# Build
docker build -t smartresume-ai .

# Run
docker run -d \
  --name smartresume \
  -p 8000:8000 \
  -p 8501:8501 \
  smartresume-ai

# Check logs
docker logs smartresume

# Stop
docker stop smartresume
```

### Production Deployment

```bash
# Build with tag
docker build -t smartresume-ai:v1.0 .

# Run with restart policy
docker run -d \
  --name smartresume-production \
  --restart unless-stopped \
  -p 8000:8000 \
  -p 8501:8501 \
  smartresume-ai:v1.0
```

## 📁 Project Structure

```
smartresume-ai/
├── backend/
│   └── app/
│       ├── main.py                 # FastAPI application
│       └── services/
│           ├── __init__.py
│           ├── pdf_parser.py       # PDF extraction
│           ├── nlp_processor.py    # NLP & skill extraction
│           └── matcher.py          # Semantic matching engine
├── app.py                          # Streamlit frontend
├── Dockerfile                      # Docker configuration
├── requirements.txt                # Backend dependencies
├── requirements-frontend.txt       # Frontend dependencies
├── .dockerignore                   # Docker ignore file
├── test_api.py                     # API test client
└── README.md                       # This file
```

## 🧠 How It Works

### 1. PDF Parsing
Uses `pdfplumber` to extract text from resume PDFs, identifying sections like Experience, Education, Skills, etc.

### 2. NLP Processing
- **spaCy** processes text to extract keywords and entities
- Identifies 250+ technical skills (programming languages, frameworks, tools)
- Normalizes text for better matching

### 3. Semantic Matching
- Uses **sentence-transformers** (`all-MiniLM-L6-v2`) to convert resume and JD into 384-dimensional embeddings
- Calculates cosine similarity for semantic understanding
- Goes beyond keyword matching to understand context

### 4. Scoring Algorithm
```
Final Score = (Keyword Match × 40%) + (Semantic Similarity × 50%) + (Coverage Bonus × 10%)
```

- **Keyword Match**: Percentage of required skills present
- **Semantic Similarity**: Context and experience relevance
- **Coverage Bonus**: Rewards having more relevant skills

### 5. Recommendations
- Ranks missing skills by frequency in job description
- Provides actionable suggestions for each gap
- Prioritizes high-impact improvements

## 🎯 Future Enhancements

- [ ] Multi-language support
- [ ] ATS (Applicant Tracking System) compatibility scoring
- [ ] Resume template suggestions
- [ ] Skill gap learning path recommendations
- [ ] Integration with LinkedIn API
- [ ] Batch processing for multiple resumes
- [ ] Advanced PDF parsing (OCR for scanned documents)
- [ ] Export results as PDF report
- [ ] Resume comparison tool
- [ ] Industry-specific skill databases

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Bikee Prajapati**
- GitHub: [@bikeeprajapati](https://github.com/bikeeprajapati)
- LinkedIn: [Bikee Prajapati](https://www.linkedin.com/in/bikee-prajapati9898/)
- Email: bikeeprajapati1@gmail.com
- Website: [bikeeprajapati.com.np](https://bikeeprajapati.com.np)

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [Streamlit](https://streamlit.io/) - Rapid UI development
- [spaCy](https://spacy.io/) - Industrial NLP
- [Sentence Transformers](https://www.sbert.net/) - Semantic embeddings
- Shanker Dev Campus - My educational institution

## 📊 Project Stats

- **Lines of Code**: ~2000+
- **Languages**: Python
- **Dependencies**: 15+
- **Docker Size**: ~1.5GB (with models)
- **Processing Time**: 5-15 seconds per resume

---

⭐ **Star this repository if you find it helpful!**

Made with ❤️ by Bikee Prajapati | Bachelor's in Information Management