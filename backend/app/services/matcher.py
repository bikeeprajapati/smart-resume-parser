"""
Resume Matcher - Semantic similarity and skill matching engine
"""

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import Dict, List, Tuple
import re


class ResumeMatcher:
    """
    Semantic matching engine for resume-to-job-description comparison
    Uses sentence transformers for semantic similarity
    """
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize matcher with sentence transformer model
        
        Args:
            model_name: HuggingFace model name. Options:
                - 'all-MiniLM-L6-v2' (default): Fast, good quality
                - 'all-mpnet-base-v2': Best quality, slower
        """
        print(f"Loading sentence transformer model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print("✅ Model loaded successfully!")
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts
        
        Args:
            text1: First text (e.g., resume)
            text2: Second text (e.g., job description)
            
        Returns:
            float: Similarity score between 0 and 1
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
        Calculate keyword-based skill matching
        
        Args:
            resume_skills: List of skills from resume
            jd_skills: List of required skills from job description
            
        Returns:
            dict: Matching statistics and scores
        """
        resume_skills_set = set(s.lower() for s in resume_skills)
        jd_skills_set = set(s.lower() for s in jd_skills)
        
        matching = resume_skills_set & jd_skills_set
        missing = jd_skills_set - resume_skills_set
        extra = resume_skills_set - jd_skills_set
        
        # Calculate percentage score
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
        Rank missing skills by importance (frequency in JD)
        
        Args:
            missing_skills: Skills missing from resume
            jd_text: Full job description text
            
        Returns:
            list: List of (skill, frequency) tuples, sorted by frequency
        """
        jd_lower = jd_text.lower()
        skill_frequencies = []
        
        for skill in missing_skills:
            # Count occurrences (whole word matches only)
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            count = len(re.findall(pattern, jd_lower))
            skill_frequencies.append((skill, count))
        
        # Sort by frequency (descending)
        skill_frequencies.sort(key=lambda x: x[1], reverse=True)
        
        return skill_frequencies
    
    def generate_recommendations(self, 
                                missing_skills: List[str],
                                skill_importance: List[Tuple[str, int]],
                                top_n: int = 10) -> List[Dict]:
        """
        Generate actionable recommendations for missing skills
        
        Args:
            missing_skills: Skills to provide recommendations for
            skill_importance: Ranked list of (skill, frequency) tuples
            top_n: Number of recommendations to generate
            
        Returns:
            list: List of recommendation dictionaries
        """
        recommendations = []
        priority_skills = skill_importance[:top_n]
        
        for skill, frequency in priority_skills:
            # Determine priority level
            if frequency >= 3:
                importance = 'High'
            elif frequency >= 2:
                importance = 'Medium'
            else:
                importance = 'Low'
            
            recommendation = {
                'skill': skill,
                'importance': importance,
                'frequency_in_jd': frequency,
                'action': self._get_learning_suggestion(skill)
            }
            recommendations.append(recommendation)
        
        return recommendations
    
    def _get_learning_suggestion(self, skill: str) -> str:
        """
        Provide learning suggestions for specific skills
        
        Args:
            skill: Skill name
            
        Returns:
            str: Actionable suggestion
        """
        skill_lower = skill.lower()
        
        # Curated suggestions for common skills
        suggestions = {
            'python': 'Add Python projects to showcase your coding skills',
            'javascript': 'Include JavaScript-based web projects in your portfolio',
            'machine learning': 'Highlight ML projects with model performance metrics',
            'docker': 'Mention containerization and deployment experience',
            'kubernetes': 'Add experience with orchestration or cloud deployments',
            'aws': 'Consider AWS Cloud Practitioner certification',
            'azure': 'Consider Azure Fundamentals certification',
            'gcp': 'Add Google Cloud projects or certifications',
            'git': 'Ensure GitHub profile is linked and shows active projects',
            'tensorflow': 'Showcase deep learning projects with TensorFlow',
            'pytorch': 'Add PyTorch-based ML projects',
            'nlp': 'Highlight text processing or NLP projects',
            'ci/cd': 'Mention deployment pipelines in project descriptions',
            'mysql': 'Highlight database design or query optimization work',
            'postgresql': 'Add PostgreSQL projects or migrations',
            'react': 'Build and showcase React-based web applications',
            'django': 'Highlight Django REST API or full-stack projects',
            'fastapi': 'Showcase FastAPI microservices or ML model APIs',
            'pandas': 'Emphasize data analysis and preprocessing projects',
            'numpy': 'Mention numerical computing in ML projects',
            'scikit-learn': 'Highlight classical ML algorithms and implementations'
        }
        
        return suggestions.get(
            skill_lower, 
            f'Add {skill} to your skills section or showcase it in projects'
        )
    
    def calculate_comprehensive_score(self,
                                     resume_data: Dict,
                                     jd_data: Dict,
                                     resume_processed: Dict,
                                     jd_processed: Dict) -> Dict:
        """
        Calculate comprehensive matching score with multiple factors
        
        Scoring Formula:
        - Keyword matching: 40%
        - Semantic similarity: 50%
        - Coverage bonus: 10%
        
        Args:
            resume_data: Parsed resume data with 'raw_text'
            jd_data: Job description data with 'raw_text'
            resume_processed: Processed resume with 'skills' list
            jd_processed: Processed JD with 'required_skills' list
            
        Returns:
            dict: Comprehensive analysis results
        """
        
        # 1. Keyword matching score (40%)
        keyword_match = self.calculate_keyword_match_score(
            resume_processed['skills'],
            jd_processed['required_skills']
        )
        keyword_score = keyword_match['score'] * 0.4
        
        # 2. Overall semantic similarity (50%)
        resume_text = resume_data.get('raw_text', '')
        jd_text = jd_data.get('raw_text', '')
        
        semantic_sim = self.calculate_semantic_similarity(resume_text, jd_text)
        semantic_score = semantic_sim * 100 * 0.5
        
        # 3. Keyword coverage bonus (10%)
        coverage_ratio = keyword_match['match_count'] / max(keyword_match['required_count'], 1)
        coverage_score = coverage_ratio * 100 * 0.1
        
        # Calculate final score
        final_score = keyword_score + semantic_score + coverage_score
        final_score = min(final_score, 100)  # Cap at 100
        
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
            'extra_skills': keyword_match['extra_skills'][:10],
            'skill_coverage': f"{keyword_match['match_count']}/{keyword_match['required_count']}",
            'total_resume_skills': keyword_match['resume_count'],
            'recommendations': recommendations,
            'semantic_similarity_raw': round(semantic_sim, 4)
        }