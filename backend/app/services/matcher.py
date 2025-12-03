from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import Dict, List, Tuple
from collections import Counter

class ResumeMatcher:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize matcher with sentence transformer model
        
        Models you can try:
        - 'all-MiniLM-L6-v2' (default) - Fast, 384 dimensions, good quality
        - 'all-mpnet-base-v2' - Slower, 768 dimensions, best quality
        - 'paraphrase-multilingual-MiniLM-L12-v2' - Multilingual support
        """
        print(f"Loading sentence transformer model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print("✅ Model loaded successfully!")
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts
        Returns: float between 0 and 1
        """
        # Generate embeddings
        embedding1 = self.model.encode([text1])[0]
        embedding2 = self.model.encode([text2])[0]
        
        # Calculate cosine similarity
        similarity = cosine_similarity(
            embedding1.reshape(1, -1),
            embedding2.reshape(1, -1)
        )[0][0]
        
        return float(similarity)
    
    def calculate_keyword_match_score(self, 
                                     resume_skills: List[str], 
                                     jd_skills: List[str]) -> Dict:
        """
        Calculate keyword-based matching score
        """
        resume_skills_set = set(resume_skills)
        jd_skills_set = set(jd_skills)
        
        matching = resume_skills_set & jd_skills_set
        missing = jd_skills_set - resume_skills_set
        extra = resume_skills_set - jd_skills_set
        
        # Calculate score (0-100)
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
        """
        Rank missing keywords by frequency in job description
        More frequent = more important
        """
        jd_lower = jd_text.lower()
        
        skill_frequencies = []
        for skill in missing_skills:
            # Count occurrences (whole word)
            import re
            pattern = r'\b' + re.escape(skill) + r'\b'
            count = len(re.findall(pattern, jd_lower))
            skill_frequencies.append((skill, count))
        
        # Sort by frequency (descending)
        skill_frequencies.sort(key=lambda x: x[1], reverse=True)
        
        return skill_frequencies
    
    def calculate_section_similarity(self,
                                     resume_sections: Dict[str, str],
                                     jd_text: str) -> Dict[str, float]:
        """
        Calculate similarity between each resume section and JD
        """
        section_scores = {}
        
        for section_name, section_text in resume_sections.items():
            if section_text and len(section_text.strip()) > 20:
                similarity = self.calculate_semantic_similarity(
                    section_text, 
                    jd_text
                )
                section_scores[section_name] = round(similarity * 100, 2)
        
        return section_scores
    
    def generate_recommendations(self, 
                                missing_skills: List[str],
                                skill_importance: List[Tuple[str, int]],
                                top_n: int = 10) -> List[Dict]:
        """
        Generate actionable recommendations for candidates
        """
        recommendations = []
        
        # Prioritize most important missing skills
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
        """
        Provide learning resources or actions for specific skills
        """
        # You can expand this with actual resource links
        skill_lower = skill.lower()
        
        suggestions = {
            'python': 'Add Python projects to showcase your coding skills',
            'machine learning': 'Highlight ML projects with model metrics',
            'docker': 'Mention containerization experience in projects',
            'aws': 'Consider getting AWS Cloud Practitioner certification',
            'git': 'Ensure GitHub profile is linked and active',
            'tensorflow': 'Showcase deep learning projects',
            'nlp': 'Add NLP projects or Kaggle competitions',
            'ci/cd': 'Mention deployment pipelines in project descriptions',
        }
        
        return suggestions.get(skill_lower, 
                             f'Add {skill} to your skills section or project descriptions')
    
    def calculate_comprehensive_score(self,
                                     resume_data: Dict,
                                     jd_data: Dict,
                                     resume_processed: Dict,
                                     jd_processed: Dict) -> Dict:
        """
        Calculate final comprehensive matching score (0-100)
        
        Scoring weights:
        - Keyword matching: 40%
        - Semantic similarity: 40%
        - Section-specific matches: 20%
        """
        
        # 1. Keyword matching score (40%)
        keyword_match = self.calculate_keyword_match_score(
            resume_processed['skills'],
            jd_processed['required_skills']
        )
        keyword_score = keyword_match['score'] * 0.4
        
        # 2. Overall semantic similarity (40%)
        resume_text = resume_processed['processed_text']
        jd_text = jd_processed['processed_text']
        
        semantic_sim = self.calculate_semantic_similarity(resume_text, jd_text)
        semantic_score = semantic_sim * 100 * 0.4
        
        # 3. Section-specific similarity (20%)
        section_scores = self.calculate_section_similarity(
            resume_data.get('sections', {}),
            jd_text
        )
        avg_section_score = np.mean(list(section_scores.values())) if section_scores else 0
        section_score = avg_section_score * 0.2
        
        # Calculate final score
        final_score = keyword_score + semantic_score + section_score
        
        # Rank missing skills by importance
        skill_importance = self.calculate_keyword_importance(
            keyword_match['missing_skills'],
            jd_data.get('raw_text', jd_text)
        )
        
        # Generate recommendations
        recommendations = self.generate_recommendations(
            keyword_match['missing_skills'],
            skill_importance
        )
        
        return {
            'overall_score': round(final_score, 2),
            'breakdown': {
                'keyword_match': round(keyword_score / 0.4, 2),  # Normalize back to 0-100
                'semantic_similarity': round(semantic_score / 0.4, 2),
                'section_match': round(section_score / 0.2, 2)
            },
            'matching_skills': keyword_match['matching_skills'],
            'missing_skills': keyword_match['missing_skills'],
            'skill_coverage': f"{keyword_match['match_count']}/{keyword_match['required_count']}",
            'section_scores': section_scores,
            'recommendations': recommendations,
            'semantic_similarity_raw': round(semantic_sim, 4)
        }


# Comprehensive test
if __name__ == "__main__":
    from pdf_parser import ResumeParser
    from nlp_processor import NLPProcessor
    
    print("=" * 70)
    print("🎯 SMARTRESUME AI - COMPREHENSIVE MATCHING TEST")
    print("=" * 70)
    
    # Initialize components
    print("\n📦 Initializing NLP components...")
    parser = ResumeParser("Bikee Prajapati.pdf")
    nlp_processor = NLPProcessor()
    matcher = ResumeMatcher()  # This will download the model first time
    
    # Parse and process resume
    print("\n📄 Processing resume...")
    resume_data = parser.parse()
    resume_processed = nlp_processor.process_resume(resume_data)
    
    # Sample job description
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
    
    You will:
    - Design and implement ML models for text analysis
    - Build REST APIs for model serving
    - Deploy models to production using Docker
    - Collaborate with data scientists and engineers
    - Optimize model performance and latency
    """
    
    print("\n📋 Processing job description...")
    jd_processed = nlp_processor.process_job_description(job_description)
    
    # Perform comprehensive matching
    print("\n🔍 Calculating match score...")
    results = matcher.calculate_comprehensive_score(
        resume_data={'sections': resume_data.get('sections', {}), 'raw_text': ''},
        jd_data={'raw_text': job_description},
        resume_processed=resume_processed,
        jd_processed=jd_processed
    )
    
    # Display results
    print("\n" + "=" * 70)
    print("📊 MATCHING RESULTS")
    print("=" * 70)
    
    print(f"\n🎯 OVERALL MATCH SCORE: {results['overall_score']}/100")
    
    # Score interpretation
    score = results['overall_score']
    if score >= 80:
        interpretation = "🌟 Excellent Match - Strong candidate"
    elif score >= 60:
        interpretation = "✅ Good Match - Qualified candidate"
    elif score >= 40:
        interpretation = "⚠️  Fair Match - Some gaps to address"
    else:
        interpretation = "❌ Poor Match - Significant skill gaps"
    
    print(f"Interpretation: {interpretation}")
    
    print(f"\n📈 Score Breakdown:")
    print(f"  • Keyword Match:       {results['breakdown']['keyword_match']:.1f}/100")
    print(f"  • Semantic Similarity: {results['breakdown']['semantic_similarity']:.1f}/100")
    print(f"  • Section Relevance:   {results['breakdown']['section_match']:.1f}/100")
    
    print(f"\n✅ Matching Skills ({len(results['matching_skills'])}):")
    for skill in results['matching_skills']:
        print(f"  • {skill}")
    
    print(f"\n❌ Missing Skills ({len(results['missing_skills'])}):")
    for skill in results['missing_skills'][:15]:  # Show top 15
        print(f"  • {skill}")
    
    print(f"\n🎓 TOP RECOMMENDATIONS:")
    for i, rec in enumerate(results['recommendations'][:5], 1):
        print(f"\n  {i}. {rec['skill'].upper()} [{rec['importance']} Priority]")
        print(f"     Mentioned {rec['frequency_in_jd']} times in JD")
        print(f"     💡 {rec['action']}")
    
    print(f"\n📑 Section-wise Relevance:")
    for section, score in results['section_scores'].items():
        bars = "█" * int(score / 5)
        print(f"  {section:15s} [{score:5.1f}%] {bars}")
    
    print(f"\n💰 Skills Coverage: {results['skill_coverage']}")
    print(f"🔬 Raw Semantic Similarity: {results['semantic_similarity_raw']}")
    
    print("\n" + "=" * 70)
    print("✨ Analysis complete! Ready to build the API!")
    print("=" * 70)