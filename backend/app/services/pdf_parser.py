import pdfplumber
import re
from typing import Dict, List, Optional

class ResumeParser:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.text = ""
        self.lines = []  # We'll use this for better section parsing
    
    def extract_text(self) -> str:
        """Extract all text from PDF with error handling"""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                text_parts = []
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                self.text = "\n".join(text_parts)
                self.lines = self.text.split("\n")
                return self.text
        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")
    
    def extract_name(self) -> Optional[str]:
        """Extract name - usually in first 3 lines"""
        # Simple heuristic: Name is typically the first non-empty line
        # that's not too long and contains only letters/spaces
        for line in self.lines[:5]:
            line = line.strip()
            # Skip empty lines and lines that look like contact info
            if (line and 
                len(line) < 50 and 
                not re.search(r'[@\d]', line) and
                len(line.split()) >= 2):  # At least first and last name
                return line
        return None
    
    def extract_contact_info(self) -> Dict[str, List[str]]:
        """Extract email and phone"""
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        phone_pattern = r"""
            (?:\+?\d{1,3}[\s\-\.]?)?
            (?:\(?\d{2,4}\)?[\s\-\.]?)?
            \d{3,4}[\s\-\.]?\d{3,4}
        """
        
        emails = re.findall(email_pattern, self.text)
        phones = re.findall(phone_pattern, self.text, re.VERBOSE)
        
        # Clean phone numbers
        phones = [p.strip() for p in phones if len(p.strip()) >= 8]
        
        return {
            "emails": list(set(emails)),
            "phones": list(set(phones))
        }
    
    def extract_section_content(self, section_name: str) -> str:
        """Extract content under a specific section header"""
        # Common section headers
        section_patterns = {
            "skills": r"(?i)\b(skills?|technical skills?|core competencies?)\b",
            "experience": r"(?i)\b(experience|work experience|employment|professional experience)\b",
            "education": r"(?i)\b(education|academic|qualification)\b",
            "projects": r"(?i)\b(projects?|academic projects?)\b",
            "certifications": r"(?i)\b(certification|certificate|training)\b"
        }
        
        if section_name.lower() not in section_patterns:
            return ""
        
        pattern = section_patterns[section_name.lower()]
        content_lines = []
        capturing = False
        
        for line in self.lines:
            # Check if we hit our target section
            if re.search(pattern, line):
                capturing = True
                continue
            
            # Stop if we hit another section header
            if capturing and re.search(r"(?i)^[A-Z\s]{3,}$|^[A-Z][a-z]+(\s+[A-Z][a-z]+)*$", line.strip()):
                # Check if this looks like another section header
                other_patterns = [p for k, p in section_patterns.items() if k != section_name.lower()]
                if any(re.search(p, line) for p in other_patterns):
                    break
            
            if capturing and line.strip():
                content_lines.append(line.strip())
        
        return " ".join(content_lines)
    
    def extract_sections(self) -> Dict[str, str]:
        """Identify and extract content from major sections"""
        sections = {}
        
        # Extract key sections
        for section in ["skills", "experience", "education", "projects", "certifications"]:
            content = self.extract_section_content(section)
            if content:
                sections[section] = content
        
        return sections
    
    def parse(self) -> Dict:
        """Main method that returns structured data"""
        if not self.text:
            self.extract_text()
        
        return {
            "name": self.extract_name(),
            "contact_info": self.extract_contact_info(),
            "sections": self.extract_sections(),
            "raw_text": self.text  # Keep this for NLP processing later
        }


# Test it
if __name__ == "__main__":
    parser = ResumeParser("Bikee Prajapati.pdf")
    result = parser.parse()
    
    print(f"Name: {result['name']}")
    print(f"Email: {result['contact_info']['emails']}")
    print(f"Phone: {result['contact_info']['phones']}")
    print(f"\nSections found: {list(result['sections'].keys())}")
    print(f"\nSkills preview: {result['sections'].get('skills', '')[:200]}...")