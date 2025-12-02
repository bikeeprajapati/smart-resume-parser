import spacy
from typing import List, Set, Dict
import re
from collections import Counter

class NLPProcessor:
    def __init__(self):
        # Load spaCy's English model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Downloading spaCy model...")
            import os
            os.system("python -m spacy download en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
        
        # Common technical skills (we'll expand this)
        self.TECH_SKILLS = {
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby',
            'go', 'rust', 'swift', 'kotlin', 'scala', 'r',
            
            # Frameworks & Libraries
            'django', 'flask', 'fastapi', 'react', 'angular', 'vue', 'nodejs', 'express',
            'spring', 'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'sqlite',
            
            # Tools & Platforms
            'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'jenkins', 'ci/cd',
            'linux', 'bash', 'streamlit',
            
            # Concepts
            'machine learning', 'deep learning', 'nlp', 'computer vision', 'data analysis',
            'api', 'rest api', 'microservices', 'agile', 'scrum'
        }
    
    def preprocess_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces and hyphens (for multi-word skills)
        text = re.sub(r'[^\w\s\-/]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]:
        """Extract important keywords using spaCy"""
        doc = self.nlp(text)
        
        # Extract nouns, proper nouns, and adjectives (these are usually important)
        keywords = []
        for token in doc:
            # Skip stop words and punctuation
            if not token.is_stop and not token.is_punct and len(token.text) > 2:
                # Include nouns and proper nouns
                if token.pos_ in ['NOUN', 'PROPN', 'ADJ']:
                    keywords.append(token.lemma_.lower())
        
        # Count frequency and return top N
        keyword_freq = Counter(keywords)
        return [word for word, _ in keyword_freq.most_common(top_n)]
    
    def extract_skills(self, text: str) -> Set[str]:
        """Extract technical skills from text"""
        text_lower = self.preprocess_text(text)
        found_skills = set()
        
        # Look for exact matches of known skills
        for skill in self.TECH_SKILLS:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)
        
        return found_skills
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities (organizations, dates, etc.)"""
        doc = self.nlp(text)
        
        entities = {
            'organizations': [],
            'dates': [],
            'persons': [],
            'locations': []
        }
        
        for ent in doc.ents:
            if ent.label_ == 'ORG':
                entities['organizations'].append(ent.text)
            elif ent.label_ == 'DATE':
                entities['dates'].append(ent.text)
            elif ent.label_ == 'PERSON':
                entities['persons'].append(ent.text)
            elif ent.label_ in ['GPE', 'LOC']:
                entities['locations'].append(ent.text)
        
        return entities
    
    def get_ngrams(self, text: str, n: int = 2) -> List[str]:
        """Extract n-grams (multi-word phrases)"""
        doc = self.nlp(text)
        
        ngrams = []
        tokens = [token.text.lower() for token in doc 
                 if not token.is_stop and not token.is_punct]
        
        for i in range(len(tokens) - n + 1):
            ngram = ' '.join(tokens[i:i+n])
            ngrams.append(ngram)
        
        return ngrams
    
    def process_resume(self, resume_data: Dict) -> Dict:
        """Process entire resume and extract all features"""
        # Combine relevant sections
        text_to_analyze = " ".join([
            resume_data.get('sections', {}).get('skills', ''),
            resume_data.get('sections', {}).get('experience', ''),
            resume_data.get('sections', {}).get('projects', '')
        ])
        
        return {
            'skills': list(self.extract_skills(text_to_analyze)),
            'keywords': self.extract_keywords(text_to_analyze),
            'entities': self.extract_entities(text_to_analyze),
            'bigrams': self.get_ngrams(text_to_analyze, n=2)[:15],  # Top 15 2-word phrases
            'processed_text': self.preprocess_text(text_to_analyze)
        }
    
    def process_job_description(self, jd_text: str) -> Dict:
        """Process job description similarly"""
        return {
            'required_skills': list(self.extract_skills(jd_text)),
            'keywords': self.extract_keywords(jd_text),
            'processed_text': self.preprocess_text(jd_text)
        }


# Test it with your resume
if __name__ == "__main__":
    from pdf_parser import ResumeParser
    
    # Parse your resume
    parser = ResumeParser("/Bikee Prajapati.pdf")
    resume_data = parser.parse()
    
    # Process with NLP
    nlp_processor = NLPProcessor()
    processed = nlp_processor.process_resume(resume_data)
    
    print("Extracted Skills:")
    print(processed['skills'])
    
    print("\n Top Keywords:")
    print(processed['keywords'])
    
    print("\n Organizations found:")
    print(processed['entities']['organizations'])
    
    print("\n Key Phrases (bigrams):")
    print(processed['bigrams'][:10])