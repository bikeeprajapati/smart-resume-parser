import pdfplumber
import re

class ResumeParser:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.text = ""
    
    def extract_text(self):
        """Extract all text from PDF"""
        with pdfplumber.open(self.pdf_path) as pdf:
            self.text = ""
            for page in pdf.pages:
                self.text += page.extract_text()
        return self.text
    
    def extract_contact_info(self,text):
        """Extract email and phone"""
        # Email regex
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
       # Phone regex (supports: +977-98…, 98..., (98)…, 9841..., +1 202…, etc.)
        phone_pattern = r"""
        (?:
            \+?\d{1,3}[\s\-\.]?
        )?
        (?:\(?\d{2,4}\)?[\s\-\.]?)?
        \d{3,4}[\s\-\.]?\d{3,4}
        """
        emails = re.findall(email_pattern,text)
        phones = re.findall(phone_pattern,text,re.VERBOSE)
        
        phones =[p.strip() for p in phones if len(p.strip())>=8]
        
        return{
            "emails":list(set(emails)),
            "phones":list(set(phones))
        }
    
    def extract_sections(self,text):
        """Identify Experience, Skills, Education sections"""
        COMMON_HEADERS = [
        "contact", "personal information", "profile", "about me", "summary",
        "professional summary", "career summary", "objective", "career objective",
        
        "experience", "work experience", "professional experience", "employment history",
        "work history", "relevant experience",
        
        "education", "academic background", "qualifications", "educational background",
        "academic history",
        
        "skills", "technical skills", "soft skills", "core skills", "key skills",
        "competencies",
        
        "projects", "academic projects", "personal projects",
        
        "certifications", "courses", "training", "licenses",
        
        "achievements", "awards", "honors",
        
        "languages", "language proficiency",
        
        "publications", "volunteering", "volunteer experience",
        "interests", "hobbies", "extracurricular activities",
        
        "references", "personal details"
        ]
        found_headers=[]
        text_lower = text.lower()
        
        for header in COMMON_HEADERS:
            pattern=r"\b"+re.escape(header)+r"\b"
            if re.search(pattern,text_lower):
                found_headers.append(header)
        return found_headers
        
        
        
            
    def parse(self):
        """Main method that returns structured data"""
        self.extract_text()
        
        sections = self.extract_sections(self.text)
        contact_info = self.extract_contact_info(self.text)
        
        resume_data = {
            "sections": sections,
            "contact_info": contact_info
        }
        
        return resume_data
