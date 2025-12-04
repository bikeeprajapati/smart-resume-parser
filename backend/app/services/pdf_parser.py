"""
PDF Resume Parser - Production Version
Extracts text and basic information from PDF resumes
"""

import pdfplumber
import re
from typing import Dict, List, Optional


class ResumeParser:
    """
    Robust resume parser that extracts text and metadata from PDF files.
    Uses the entire document text for skill extraction to handle various formats.
    """
    
    def __init__(self, pdf_path: str):
        """
        Initialize parser with PDF file path
        
        Args:
            pdf_path: Path to the PDF resume file
        """
        self.pdf_path = pdf_path
        self.text = ""
        self.lines = []
    
    def extract_text(self) -> str:
        """
        Extract all text from PDF
        
        Returns:
            str: Complete text content of the PDF
            
        Raises:
            ValueError: If PDF cannot be read
        """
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
        """
        Extract candidate name (usually in first few lines)
        
        Returns:
            str: Candidate name or None if not found
        """
        for line in self.lines[:5]:
            line = line.strip()
            
            # Name heuristics: 
            # - Not too long (< 50 chars)
            # - No digits or @ symbols
            # - At least two words (first and last name)
            if (line and 
                len(line) < 50 and 
                not re.search(r'[@\d]', line) and
                len(line.split()) >= 2 and
                not line.isupper()):  # Avoid section headers
                return line
        
        return None
    
    def extract_contact_info(self) -> Dict[str, List[str]]:
        """
        Extract email addresses and phone numbers
        
        Returns:
            dict: Dictionary with 'emails' and 'phones' lists
        """
        # Email pattern
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        
        # Phone pattern (supports international formats)
        phone_pattern = r"""
            (?:\+?\d{1,3}[\s\-\.]?)?        # Optional country code
            (?:\(?\d{2,4}\)?[\s\-\.]?)?     # Optional area code
            \d{3,4}[\s\-\.]?\d{3,4}         # Main number
        """
        
        emails = re.findall(email_pattern, self.text)
        phones = re.findall(phone_pattern, self.text, re.VERBOSE)
        
        # Clean phone numbers (remove too short ones)
        phones = [p.strip() for p in phones if len(p.strip()) >= 8]
        
        return {
            "emails": list(set(emails)),
            "phones": list(set(phones))
        }
    
    def extract_section(self, section_keyword: str) -> str:
        """
        Extract content from a specific section
        
        Args:
            section_keyword: Section name to look for (e.g., 'experience', 'education')
            
        Returns:
            str: Section content
        """
        section_patterns = {
            "experience": r"(?i)^(experience|work experience|employment|professional experience)$",
            "education": r"(?i)^(education|academic|qualification)$",
            "projects": r"(?i)^(projects?|portfolio)$",
            "skills": r"(?i)^(skills?|technical skills?|competencies)$",
            "certifications": r"(?i)^(certifications?|certificates?)$"
        }
        
        if section_keyword.lower() not in section_patterns:
            return ""
        
        pattern = section_patterns[section_keyword.lower()]
        content_lines = []
        capturing = False
        
        for line in self.lines:
            line_stripped = line.strip()
            
            # Check if we hit the target section
            if re.match(pattern, line_stripped):
                capturing = True
                continue
            
            # Stop at next section header
            if capturing and line_stripped:
                # Check if this is another section header
                is_another_section = any(
                    re.match(p, line_stripped) 
                    for p in section_patterns.values()
                )
                if is_another_section:
                    break
            
            # Capture content
            if capturing and line_stripped:
                content_lines.append(line_stripped)
                
                # Safety limit
                if len(content_lines) > 150:
                    break
        
        return " ".join(content_lines)
    
    def parse(self) -> Dict:
        """
        Main parsing method - extracts all information from resume
        
        Returns:
            dict: Structured resume data containing:
                - name: Candidate name
                - contact_info: Email and phone
                - sections: Dict of section contents
                - raw_text: Complete resume text
        """
        # Extract text if not already done
        if not self.text:
            self.extract_text()
        
        # Extract structured data
        result = {
            "name": self.extract_name(),
            "contact_info": self.extract_contact_info(),
            "sections": {
                "experience": self.extract_section("experience"),
                "education": self.extract_section("education"),
                "projects": self.extract_section("projects"),
                "skills": self.extract_section("skills"),
                "certifications": self.extract_section("certifications")
            },
            "raw_text": self.text  # Keep full text for comprehensive skill extraction
        }
        
        return result
    
    def get_summary(self) -> str:
        """
        Get a brief summary of parsed resume
        
        Returns:
            str: Summary string
        """
        data = self.parse()
        
        summary = f"""
Resume Summary:
- Name: {data['name'] or 'Not found'}
- Email: {', '.join(data['contact_info']['emails']) or 'Not found'}
- Phone: {', '.join(data['contact_info']['phones']) or 'Not found'}
- Total Characters: {len(data['raw_text'])}
- Sections Found: {', '.join([k for k, v in data['sections'].items() if v])}
        """.strip()
        
        return summary


# Quick test function
def test_parser(pdf_path: str = "bikee_resume.pdf"):
    """Test the parser with a sample PDF"""
    print("=" * 70)
    print("📄 TESTING PDF PARSER")
    print("=" * 70)
    
    try:
        parser = ResumeParser(pdf_path)
        result = parser.parse()
        
        print(f"\n✅ Successfully parsed: {pdf_path}")
        print(f"\n{parser.get_summary()}")
        
        print(f"\n📊 Raw text preview (first 300 chars):")
        print("-" * 70)
        print(result['raw_text'][:300] + "...")
        print("-" * 70)
        
        return result
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return None


if __name__ == "__main__":
    # Test the parser
    result = test_parser()
    
    if result:
        print("\n✨ Parser is ready for production!")
        print("💡 Use result['raw_text'] for comprehensive skill extraction")