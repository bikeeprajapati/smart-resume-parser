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
        
        # Comprehensive technical skills database
        self.TECH_SKILLS = {
            # Programming Languages
            'python', 'java', 'javascript', 'js', 'typescript', 'ts', 'c++', 'cpp',
            'c#', 'csharp', 'php', 'ruby', 'go', 'golang', 'rust', 'swift', 'kotlin',
            'scala', 'r', 'matlab', 'perl', 'shell', 'bash', 'powershell', 'c',
            
            # Web Development - Frontend
            'html', 'html5', 'css', 'css3', 'sass', 'scss', 'less',
            'react', 'reactjs', 'angular', 'angularjs', 'vue', 'vuejs', 'svelte',
            'jquery', 'bootstrap', 'tailwind', 'material-ui', 'mui',
            'webpack', 'vite', 'babel', 'redux', 'next.js', 'nextjs', 'gatsby',
            
            # Web Development - Backend
            'django', 'flask', 'fastapi', 'nodejs', 'node.js', 'express', 'expressjs',
            'spring', 'spring boot', 'laravel', 'symfony', 'asp.net', 'rails',
            'ruby on rails', 'nest.js', 'nestjs',
            
            # Mobile Development
            'react native', 'flutter', 'android', 'ios', 'swift', 'kotlin',
            'xamarin', 'ionic',
            
            # Machine Learning & AI
            'machine learning', 'ml', 'deep learning', 'dl', 'artificial intelligence', 'ai',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn',
            'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn', 'plotly',
            'opencv', 'computer vision', 'cv', 'nlp', 'natural language processing',
            'spacy', 'nltk', 'hugging face', 'transformers', 'bert', 'gpt',
            'xgboost', 'lightgbm', 'catboost', 'neural networks', 'cnn', 'rnn', 'lstm',
            
            # Databases
            'sql', 'mysql', 'postgresql', 'postgres', 'sqlite', 'oracle',
            'mongodb', 'mongo', 'redis', 'cassandra', 'dynamodb',
            'elasticsearch', 'neo4j', 'mariadb', 'mssql',
            
            # Cloud & DevOps
            'aws', 'amazon web services', 'azure', 'microsoft azure', 'gcp',
            'google cloud', 'docker', 'kubernetes', 'k8s', 'jenkins',
            'terraform', 'ansible', 'ci/cd', 'github actions', 'gitlab ci',
            'circleci', 'travis ci', 'nginx', 'apache',
            
            # Version Control & Collaboration
            'git', 'github', 'gitlab', 'bitbucket', 'svn', 'mercurial',
            
            # Data Science & Analytics
            'data analysis', 'data science', 'data visualization', 'tableau',
            'power bi', 'looker', 'jupyter', 'jupyter notebook', 'r studio',
            'statistical analysis', 'statistics', 'data mining',
            
            # CMS & E-commerce
            'wordpress', 'woocommerce', 'shopify', 'magento', 'drupal', 'joomla',
            
            # Testing
            'pytest', 'unittest', 'jest', 'mocha', 'selenium', 'cypress',
            'junit', 'testng', 'postman',
            
            # Other Tools & Technologies
            'rest api', 'restful', 'graphql', 'grpc', 'websocket',
            'microservices', 'serverless', 'lambda',
            'agile', 'scrum', 'kanban', 'jira', 'confluence',
            'linux', 'unix', 'windows', 'macos',
            'vim', 'vscode', 'visual studio', 'intellij', 'pycharm',
            'streamlit', 'gradio', 'apache spark', 'hadoop', 'kafka',
            'rabbitmq', 'celery', 'airflow',
            
            # Methodologies & Concepts
            'oop', 'object oriented programming', 'functional programming',
            'design patterns', 'mvc', 'mvvm', 'solid principles',
            'tdd', 'test driven development', 'bdd',
            'responsive design', 'mobile first', 'seo',
            'model deployment', 'mlops', 'data engineering', 'etl'
        }
        
        # Common stop words that aren't in spaCy's default
        self.custom_stopwords = {'using', 'used', 'including', 'etc', 'like', 'various'}
    
    def preprocess_text(self, text: str) -> str:
        """Clean and normalize text"""
        text = text.lower()
        text = re.sub(r'[^\w\s\-/\.]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]:
        """Extract important keywords using spaCy"""
        doc = self.nlp(text)
        
        keywords = []
        for token in doc:
            if (not token.is_stop and 
                not token.is_punct and 
                len(token.text) > 2 and
                token.text.lower() not in self.custom_stopwords):
                
                if token.pos_ in ['NOUN', 'PROPN', 'ADJ', 'VERB']:
                    keywords.append(token.lemma_.lower())
        
        keyword_freq = Counter(keywords)
        return [word for word, _ in keyword_freq.most_common(top_n)]
    
    def extract_skills(self, text: str) -> Set[str]:
        """Extract technical skills from text with better matching"""
        text_lower = self.preprocess_text(text)
        found_skills = set()
        
        # Sort skills by length (longest first) to match multi-word skills first
        sorted_skills = sorted(self.TECH_SKILLS, key=len, reverse=True)
        
        for skill in sorted_skills:
            # Create pattern that handles different variations
            skill_pattern = skill.replace('.', r'\.')
            pattern = r'\b' + re.escape(skill_pattern) + r'\b'
            
            if re.search(pattern, text_lower):
                found_skills.add(skill)
        
        return found_skills
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities with better filtering"""
        doc = self.nlp(text)
        
        entities = {
            'organizations': [],
            'dates': [],
            'locations': []
        }
        
        for ent in doc.ents:
            # Filter out false positive organizations
            if ent.label_ == 'ORG':
                # Skip if it's likely a skill or contains bullets/special chars
                if (len(ent.text.split()) > 1 and 
                    not any(char in ent.text for char in ['•', '(', ')', '/', '\\']) and
                    ent.text.lower() not in self.TECH_SKILLS):
                    entities['organizations'].append(ent.text)
            
            elif ent.label_ == 'DATE':
                entities['dates'].append(ent.text)
            
            elif ent.label_ in ['GPE', 'LOC']:
                entities['locations'].append(ent.text)
        
        # Deduplicate
        entities['organizations'] = list(set(entities['organizations']))
        entities['dates'] = list(set(entities['dates']))
        entities['locations'] = list(set(entities['locations']))
        
        return entities
    
    def get_ngrams(self, text: str, n: int = 2) -> List[str]:
        """Extract n-grams (multi-word phrases)"""
        doc = self.nlp(text)
        
        tokens = [token.text.lower() for token in doc 
                 if not token.is_stop and not token.is_punct and len(token.text) > 2]
        
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngram = ' '.join(tokens[i:i+n])
            ngrams.append(ngram)
        
        # Count and return most common
        ngram_freq = Counter(ngrams)
        return [ng for ng, _ in ngram_freq.most_common(20)]
    
    def calculate_experience_level(self, text: str) -> str:
        """Estimate experience level from text"""
        text_lower = text.lower()
        
        # Look for experience indicators
        senior_indicators = ['senior', 'lead', 'architect', 'principal', 'staff']
        mid_indicators = ['3+ years', '4+ years', '5+ years', 'mid-level']
        junior_indicators = ['junior', 'entry', 'graduate', 'intern']
        
        if any(indicator in text_lower for indicator in senior_indicators):
            return "Senior"
        elif any(indicator in text_lower for indicator in mid_indicators):
            return "Mid-Level"
        elif any(indicator in text_lower for indicator in junior_indicators):
            return "Junior"
        else:
            return "Not specified"
    
    def process_resume(self, resume_data: Dict) -> Dict:
        """Process entire resume and extract all features"""
        # Combine relevant sections
        text_to_analyze = " ".join([
            resume_data.get('sections', {}).get('skills', ''),
            resume_data.get('sections', {}).get('experience', ''),
            resume_data.get('sections', {}).get('projects', ''),
            resume_data.get('sections', {}).get('education', '')
        ])
        
        skills = list(self.extract_skills(text_to_analyze))
        keywords = self.extract_keywords(text_to_analyze, top_n=25)
        entities = self.extract_entities(text_to_analyze)
        
        return {
            'skills': sorted(skills),  # Sort for easier reading
            'skill_count': len(skills),
            'keywords': keywords,
            'entities': entities,
            'bigrams': self.get_ngrams(text_to_analyze, n=2)[:15],
            'trigrams': self.get_ngrams(text_to_analyze, n=3)[:10],
            'processed_text': self.preprocess_text(text_to_analyze),
            'experience_level': self.calculate_experience_level(text_to_analyze)
        }
    
    def process_job_description(self, jd_text: str) -> Dict:
        """Process job description similarly"""
        skills = list(self.extract_skills(jd_text))
        keywords = self.extract_keywords(jd_text, top_n=20)
        
        return {
            'required_skills': sorted(skills),
            'keywords': keywords,
            'processed_text': self.preprocess_text(jd_text),
            'experience_level': self.calculate_experience_level(jd_text)
        }


# Enhanced test script
if __name__ == "__main__":
    from pdf_parser import ResumeParser
    
    print("=" * 60)
    print("🤖 SMARTRESUME AI - NLP PROCESSOR TEST")
    print("=" * 60)
    
    # Parse resume
    parser = ResumeParser("Bikee Prajapati.pdf")
    resume_data = parser.parse()
    
    # Process with NLP
    nlp_processor = NLPProcessor()
    processed = nlp_processor.process_resume(resume_data)
    
    print(f"\n👤 Candidate: {resume_data.get('name', 'Unknown')}")
    print(f"📊 Experience Level: {processed['experience_level']}")
    
    print(f"\n🎯 Technical Skills Detected ({processed['skill_count']}):")
    # Group skills by category for better display
    for i, skill in enumerate(processed['skills'], 1):
        print(f"  {i}. {skill}")
    
    print(f"\n📈 Top Keywords:")
    for i, keyword in enumerate(processed['keywords'][:15], 1):
        print(f"  {i}. {keyword}")
    
    print(f"\n🏢 Organizations:")
    for org in processed['entities']['organizations']:
        print(f"  • {org}")
    
    print(f"\n📍 Locations:")
    for loc in processed['entities']['locations']:
        print(f"  • {loc}")
    
    print(f"\n💡 Key Phrases (2-word):")
    for phrase in processed['bigrams'][:10]:
        print(f"  • {phrase}")
    
    # Test with job description
    print("\n" + "=" * 60)
    print("📋 TESTING WITH JOB DESCRIPTION")
    print("=" * 60)
    
    sample_jd = """
    Machine Learning Engineer - Mid to Senior Level
    
    We're looking for an experienced ML engineer to join our team.
    
    Requirements:
    - 3+ years of experience with Python and Machine Learning
    - Strong knowledge of TensorFlow, PyTorch, or Keras
    - Experience with FastAPI or Flask for model deployment
    - Proficiency in Docker and CI/CD pipelines
    - Experience with NLP and transformers
    - Knowledge of Django for web development is a plus
    - Familiarity with Git, MySQL, and cloud platforms (AWS/GCP)
    - Strong understanding of data preprocessing with pandas and numpy
    
    Nice to have:
    - Experience with Streamlit or Gradio
    - Knowledge of scikit-learn and XGBoost
    - WordPress development experience
    """
    
    jd_processed = nlp_processor.process_job_description(sample_jd)
    
    print(f"\n🎯 Required Skills ({len(jd_processed['required_skills'])}):")
    for skill in jd_processed['required_skills']:
        print(f"  • {skill}")
    
    print(f"\n📊 Experience Level Required: {jd_processed['experience_level']}")
    
    # Calculate match
    resume_skills = set(processed['skills'])
    jd_skills = set(jd_processed['required_skills'])
    
    matching_skills = resume_skills & jd_skills
    missing_skills = jd_skills - resume_skills
    
    match_percentage = (len(matching_skills) / len(jd_skills) * 100) if jd_skills else 0
    
    print("\n" + "=" * 60)
    print("🎯 SKILLS MATCH ANALYSIS")
    print("=" * 60)
    print(f"\n✅ Matching Skills ({len(matching_skills)}):")
    for skill in sorted(matching_skills):
        print(f"  • {skill}")
    
    print(f"\n❌ Missing Skills ({len(missing_skills)}):")
    for skill in sorted(missing_skills):
        print(f"  • {skill}")
    
    print(f"\n📊 Basic Match Score: {match_percentage:.1f}%")
    print(f"💡 Skills Coverage: {len(matching_skills)}/{len(jd_skills)}")
    
    print("\n" + "=" * 60)
    print("✨ Next step: Semantic similarity with sentence transformers!")
    print("=" * 60)