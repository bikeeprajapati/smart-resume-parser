from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import Dict, List, Tuple
from collections import Counter

class ResumeMatcher:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        print(f"Loading sentence transformer model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print("✅ Model loaded successfully!")
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts"""
        embedding1 = self.model.encode([text1])[0]
        embedding2 = self.model.encode([text2])[0]
        
        similarity = cosine_similarity(
            embedding1.reshape(1, -1),
            embedding2.reshape(1, -1)
        )[0][0]
        
        return float(similarity)
    
    def calculate_keyword_match_score(self, 
                                     resume_skills: List[str], 
                                     jd_skills: List[str]) -> Dict:
        """Calculate keyword-based matching score"""
        resume_skills_set = set(resume_skills)
        jd_skills_set = set(jd_skills)
        
        matching = resume_skills_set & jd_skills_set
        missing = jd_skills_set - resume_skills_set
        extra = resume_skills_set - jd_skills_set
        
        if len(jd_skills_set) == 0:
            score = 0
        else:
            score = (len(matching) / len(jd_skills_set)) * 100
        
        return {
            'score': round(score, 2),
            'matching_skills': sorted(list(matching)),
            'missing_skills': sorted(list(missing)),
            'extra_skills': sorted(list(extra)),
            'match_count': len(matching),
            'required_count': len(jd_skills_set),
            'resume_count': len(resume_skills_set)
        }
    
    def calculate_keyword_importance(self, 
                                    missing_skills: List[str],
                                    jd_text: str) -> List[Tuple[str, int]]:
        """Rank missing keywords by frequency in job description"""
        jd_lower = jd_text.lower()
        
        skill_frequencies = []
        for skill in missing_skills:
            import re
            pattern = r'\b' + re.escape(skill) + r'\b'
            count = len(re.findall(pattern, jd_lower))
            skill_frequencies.append((skill, count))
        
        skill_frequencies.sort(key=lambda x: x[1], reverse=True)
        return skill_frequencies
    
    def generate_recommendations(self, 
                                missing_skills: List[str],
                                skill_importance: List[Tuple[str, int]],
                                top_n: int = 10) -> List[Dict]:
        """Generate actionable recommendations"""
        recommendations = []
        priority_skills = skill_importance[:top_n]
        
        for skill, frequency in priority_skills:
            recommendation = {
                'skill': skill,
                'importance': 'High' if frequency >= 3 else 'Medium' if frequency >= 2 else 'Low',
                'frequency_in_jd': frequency,
                'action': self._get_learning_suggestion(skill)
            }
            recommendations.append(recommendation)
        
        return recommendations
    
    def _get_learning_suggestion(self, skill: str) -> str:
        """Provide learning resources or actions for specific skills"""
        skill_lower = skill.lower()
        
        suggestions = {
            'python': 'Add Python projects to showcase your coding skills',
            'javascript': 'Include JS-based web projects in your portfolio',
            'machine learning': 'Highlight ML projects with model metrics',
            'docker': 'Mention containerization experience in projects',
            'aws': 'Consider getting AWS Cloud Practitioner certification',
            'git': 'Ensure GitHub profile is linked and active',
            'tensorflow': 'Showcase deep learning projects',
            'nlp': 'Add NLP projects or Kaggle competitions',
            'ci/cd': 'Mention deployment pipelines in project descriptions',
            'mysql': 'Highlight database design or query optimization experience',
            'pandas': 'Show data analysis projects using pandas',
            'numpy': 'Mention numerical computing or data processing work',
        }
        
        return suggestions.get(skill_lower, 
                             f'Add {skill} to your skills section or project descriptions')
    
    def calculate_comprehensive_score(self,
                                     resume_data: Dict,
                                     jd_data: Dict,
                                     resume_processed: Dict,
                                     jd_processed: Dict,
                                     use_full_text: bool = True) -> Dict:
        """
        Calculate final comprehensive matching score (0-100)
        
        Args:
            use_full_text: If True, uses entire resume text for skill extraction
                          (more robust for various resume formats)
        
        Scoring weights:
        - Keyword matching: 40%
        - Semantic similarity: 50%
        - Keyword coverage bonus: 10%
        """
        
        # Extract skills from full text if specified
        if use_full_text:
            from nlp_processor import NLPProcessor
            nlp = NLPProcessor()
            
            # Use raw text for more comprehensive skill detection
            full_resume_text = resume_data.get('raw_text', '')
            resume_skills = list(nlp.extract_skills(full_resume_text))
        else:
            resume_skills = resume_processed['skills']
        
        # 1. Keyword matching score (40%)
        keyword_match = self.calculate_keyword_match_score(
            resume_skills,
            jd_processed['required_skills']
        )
        keyword_score = keyword_match['score'] * 0.4
        
        # 2. Overall semantic similarity (50%)
        resume_text = resume_data.get('raw_text', resume_processed['processed_text'])
        jd_text = jd_data.get('raw_text', jd_processed['processed_text'])
        
        semantic_sim = self.calculate_semantic_similarity(resume_text, jd_text)
        semantic_score = semantic_sim * 100 * 0.5
        
        # 3. Keyword coverage bonus (10%)
        # Rewards having more relevant skills
        coverage_ratio = keyword_match['match_count'] / max(keyword_match['required_count'], 1)
        coverage_score = coverage_ratio * 100 * 0.1
        
        # Calculate final score
        final_score = keyword_score + semantic_score + coverage_score
        
        # Cap at 100
        final_score = min(final_score, 100)
        
        # Rank missing skills by importance
        skill_importance = self.calculate_keyword_importance(
            keyword_match['missing_skills'],
            jd_text
        )
        
        # Generate recommendations
        recommendations = self.generate_recommendations(
            keyword_match['missing_skills'],
            skill_importance
        )
        
        return {
            'overall_score': round(final_score, 2),
            'breakdown': {
                'keyword_match': round(keyword_match['score'], 2),
                'semantic_similarity': round(semantic_sim * 100, 2),
                'coverage_bonus': round(coverage_ratio * 100, 2)
            },
            'matching_skills': keyword_match['matching_skills'],
            'missing_skills': keyword_match['missing_skills'],
            'extra_skills': keyword_match['extra_skills'][:10],  # Top 10 bonus skills
            'skill_coverage': f"{keyword_match['match_count']}/{keyword_match['required_count']}",
            'total_resume_skills': len(resume_skills),
            'recommendations': recommendations,
            'semantic_similarity_raw': round(semantic_sim, 4)
        }


# Production test
if __name__ == "__main__":
    from pdf_parser import ResumeMatcher
    from nlp_processor import NLPProcessor
    
    print("=" * 70)
    print("🚀 SMARTRESUME AI - PRODUCTION TEST (Full Text Mode)")
    print("=" * 70)
    
    # Initialize
    print("\n📦 Initializing...")
    parser = ResumeParser("Bikee Prajapati.pdf")
    nlp_processor = NLPProcessor()
    matcher = ResumeMatcher()
    
    # Parse resume
    print("\n📄 Processing resume...")
    resume_data = parser.parse()
    resume_processed = nlp_processor.process_resume(resume_data)
    
    # Job description
    job_description = """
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
    """
    
    print("\n📋 Processing job description...")
    jd_processed = nlp_processor.process_job_description(job_description)
    
    # Match with FULL TEXT mode (more robust)
    print("\n🔍 Calculating match score (using full resume text)...")
    results = matcher.calculate_comprehensive_score(
        resume_data=resume_data,
        jd_data={'raw_text': job_description},
        resume_processed=resume_processed,
        jd_processed=jd_processed,
        use_full_text=True  # KEY CHANGE: Use entire resume
    )
    
    # Display results
    print("\n" + "=" * 70)
    print("📊 MATCHING RESULTS")
    print("=" * 70)
    
    score = results['overall_score']
    print(f"\n🎯 OVERALL MATCH SCORE: {score}/100")
    
    if score >= 75:
        interpretation = "🌟 Excellent Match - Strong candidate"
    elif score >= 60:
        interpretation = "✅ Good Match - Qualified candidate"
    elif score >= 45:
        interpretation = "⚠️  Fair Match - Some gaps to address"
    else:
        interpretation = "❌ Poor Match - Significant skill gaps"
    
    print(f"Interpretation: {interpretation}")
    
    print(f"\n📈 Score Breakdown:")
    print(f"  • Keyword Match:       {results['breakdown']['keyword_match']:.1f}%")
    print(f"  • Semantic Similarity: {results['breakdown']['semantic_similarity']:.1f}%")
    print(f"  • Coverage Bonus:      {results['breakdown']['coverage_bonus']:.1f}%")
    
    print(f"\n💰 Skills Analysis:")
    print(f"  • Total Resume Skills:  {results['total_resume_skills']}")
    print(f"  • Skills Match:         {results['skill_coverage']}")
    print(f"  • Match Rate:           {results['breakdown']['keyword_match']:.1f}%")
    
    print(f"\n✅ Matching Skills ({len(results['matching_skills'])}):")
    for skill in results['matching_skills']:
        print(f"  • {skill}")
    
    print(f"\n❌ Missing Skills ({len(results['missing_skills'])}):")
    for skill in results['missing_skills'][:12]:
        print(f"  • {skill}")
    
    print(f"\n➕ Bonus Skills You Have ({len(results['extra_skills'])}):")
    for skill in results['extra_skills'][:8]:
        print(f"  • {skill}")
    
    print(f"\n🎓 TOP RECOMMENDATIONS:")
    for i, rec in enumerate(results['recommendations'][:5], 1):
        print(f"\n  {i}. {rec['skill'].upper()} [{rec['importance']} Priority]")
        print(f"     Mentioned {rec['frequency_in_jd']} times in JD")
        print(f"     💡 {rec['action']}")
    
    print("\n" + "=" * 70)
    print(f"✨ Overall Match: {score:.1f}/100")
    print("=" * 70)