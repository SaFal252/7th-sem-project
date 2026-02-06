"""
NLP Service for Resume Screening
"""
import re
import logging
from typing import Dict, List, Tuple
from collections import Counter

logger = logging.getLogger(__name__)


class ResumeAnalyzer:
    """NLP-based resume analyzer."""

    # Common skills database
    TECH_SKILLS = [
        # Programming Languages
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust',
        'php', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'shell',
        
        # Web Development
        'html', 'css', 'react', 'angular', 'vue', 'django', 'flask', 'spring',
        'node.js', 'nodejs', 'express', 'nextjs', 'nuxt', 'svelte',
        
        # Databases
        'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite',
        'elasticsearch', 'cassandra', 'dynamodb', 'firebase',
        
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'terraform',
        'ansible', 'circleci', 'github actions', 'gitlab ci', 'travis ci',
        
        # Data Science & ML
        'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'keras',
        'scikit-learn', 'pandas', 'numpy', 'matplotlib', 'spark', 'hadoop',
        'nlp', 'computer vision', 'neural networks',
        
        # Other Tools
        'git', 'jira', 'confluence', 'figma', 'sketch', 'adobe xd',
        'rest api', 'graphql', 'microservices', 'agile', 'scrum',
    ]

    # Education patterns
    DEGREE_PATTERNS = [
        r'\b(bachelor|bs|ba|b\.s\.|b\.a\.|b\.sc)\b',
        r'\b(master|ms|ma|m\.s\.|m\.a\.|m\.sc)\b',
        r'\b(phd|ph\.d|doctorate)\b',
        r'\b(associate|as|a\.s\.|a\.a)\b',
        r'\b(mba)\b',
    ]

    # Experience patterns
    EXP_PATTERNS = [
        r'(\d+)\+?\s*(years?|yrs?)',
        r'(\d+)\s*(years?|yrs?)\s*(of)?\s*(experience|exp)',
        r'(\d+)\s*-\s*\d+\s*years?',
    ]

    def __init__(self):
        self.tech_skills_lower = [s.lower() for s in self.TECH_SKILLS]

    def extract_email(self, text: str) -> str:
        """Extract email from text."""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(pattern, text)
        return match.group(0) if match else ''

    def extract_phone(self, text: str) -> str:
        """Extract phone number from text."""
        patterns = [
            r'\+?[\d\s\-\(\)]{10,}',
            r'\d{3}[-\.\s]??\d{3}[-\.\s]??\d{4}',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return ''

    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text."""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.tech_skills_lower:
            # Use word boundaries for better matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(self.TECH_SKILLS[self.tech_skills_lower.index(skill)])
        
        return list(set(found_skills))

    def extract_experience_years(self, text: str) -> float:
        """Extract total years of experience."""
        max_years = 0
        
        # Look for explicit experience statements
        for pattern in self.EXP_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    years = [int(x) for x in match if x.isdigit()]
                    if years:
                        max_years = max(max_years, max(years))
                else:
                    try:
                        max_years = max(max_years, int(match))
                    except ValueError:
                        pass
        
        return float(max_years)

    def extract_education(self, text: str) -> List[str]:
        """Extract education information."""
        education = []
        
        for pattern in self.DEGREE_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    education.extend([m for m in match if m])
                else:
                    education.append(match)
        
        # Add common universities (simplified)
        uni_pattern = r'(university|college|institute|school)\s+of\s+\w+'
        matches = re.findall(uni_pattern, text, re.IGNORECASE)
        education.extend(matches)
        
        return list(set([e.title() for e in education]))

    def calculate_skill_match(
        self, 
        resume_skills: List[str], 
        required_skills: List[str]
    ) -> Tuple[float, List[str], List[str]]:
        """Calculate skill match score."""
        if not required_skills:
            return 100.0, resume_skills, []
        
        resume_skills_lower = [s.lower() for s in resume_skills]
        required_skills_lower = [s.lower() for s in required_skills]
        
        matched = []
        missing = []
        
        for skill in required_skills_lower:
            if skill in resume_skills_lower:
                matched.append(skill.title())
            else:
                missing.append(skill.title())
        
        if not matched:
            return 0.0, [], missing
        
        score = (len(matched) / len(required_skills)) * 100
        return score, matched, missing

    def calculate_experience_match(
        self, 
        resume_experience: float, 
        min_required: float, 
        max_required: float = None
    ) -> float:
        """Calculate experience match score."""
        if min_required <= 0:
            return 100.0
        
        if resume_experience < min_required:
            # Partial credit for experience
            ratio = resume_experience / min_required
            return min(75.0, ratio * 100)
        
        if max_required and resume_experience > max_required:
            # Penalize for too much experience
            return 80.0
        
        return 100.0

    def analyze(
        self, 
        resume_text: str, 
        job_description: str
    ) -> Dict:
        """Complete resume analysis."""
        try:
            # Extract info from resume
            email = self.extract_email(resume_text)
            phone = self.extract_phone(resume_text)
            skills = self.extract_skills(resume_text)
            experience = self.extract_experience_years(resume_text)
            education = self.extract_education(resume_text)
            
            # Extract requirements from job description
            job_lower = job_description.lower()
            
            # Extract required skills from JD
            required_skills = []
            preferred_skills = []
            
            # Look for required/preferred keywords
            if 'required' in job_lower:
                # Try to extract skills mentioned with "required"
                for skill in self.tech_skills_lower:
                    if re.search(rf'\b{re.escape(skill)}\b.*?required', job_lower):
                        required_skills.append(skill.title())
                    elif re.search(rf'required.*?\b{re.escape(skill)}\b', job_lower):
                        required_skills.append(skill.title())
            
            # If no required skills found, use all mentioned skills
            if not required_skills:
                for skill in self.tech_skills_lower:
                    if re.search(rf'\b{re.escape(skill)}\b', job_lower):
                        required_skills.append(skill.title())
            
            # Look for experience requirement
            exp_pattern = r'(\d+)\+?\s*(years?|yrs?)'
            exp_match = re.search(exp_pattern, job_lower)
            min_exp = float(exp_match.group(1)) if exp_match else 0
            
            # Calculate match scores
            skill_score, matched_skills, missing_skills = self.calculate_skill_match(
                skills, required_skills
            )
            exp_score = self.calculate_experience_match(experience, min_exp)
            
            # Calculate overall score
            overall_score = (skill_score * 0.7) + (exp_score * 0.3)
            
            # Generate analysis notes
            analysis_notes = self.generate_analysis_notes(
                skill_score, exp_score, matched_skills, missing_skills, experience, min_exp
            )
            
            return {
                'success': True,
                'extracted_info': {
                    'email': email,
                    'phone': phone,
                    'skills': skills,
                    'experience_years': experience,
                    'education': education,
                },
                'match_score': round(overall_score, 2),
                'skills_match_score': round(skill_score, 2),
                'experience_match_score': round(exp_score, 2),
                'matched_skills': matched_skills,
                'missing_skills': missing_skills,
                'analysis_notes': analysis_notes,
            }
            
        except Exception as e:
            logger.error(f"Error analyzing resume: {e}")
            return {
                'success': False,
                'error': str(e),
            }

    def generate_analysis_notes(
        self, 
        skill_score: float, 
        exp_score: float, 
        matched_skills: List[str], 
        missing_skills: List[str], 
        resume_exp: float, 
        min_exp: float
    ) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        if skill_score >= 80:
            notes.append("Strong skill match with job requirements.")
        elif skill_score >= 50:
            notes.append("Moderate skill match. Some key skills may be missing.")
        else:
            notes.append("Limited skill match. Consider candidates with more relevant experience.")
        
        if exp_score >= 80:
            notes.append(f"Experience level ({resume_exp} years) meets requirements.")
        elif exp_score >= 50:
            notes.append(f"Experience ({resume_exp} years) is below the preferred {min_exp} years.")
        else:
            notes.append(f"Experience ({resume_exp} years) is significantly below the {min_exp} years requirement.")
        
        if missing_skills:
            notes.append(f"Missing key skills: {', '.join(missing_skills[:5])}")
            if len(missing_skills) > 5:
                notes.append(f"and {len(missing_skills) - 5} more...")
        
        return " ".join(notes)


def extract_text_from_file(file_obj) -> str:
    """Extract text from uploaded file."""
    import io
    from PyPDF2 import PdfReader
    from docx import Document
    
    try:
        # Get file name and extension
        file_name = getattr(file_obj, 'name', '').lower()
        file_ext = file_name.split('.')[-1] if '.' in file_name else ''
        
        # Read file content
        content = file_obj.read()
        
        # Handle PDF files
        if file_ext == 'pdf':
            try:
                pdf_file = io.BytesIO(content)
                reader = PdfReader(pdf_file)
                text = ''
                for page in reader.pages:
                    text += page.extract_text() + '\n'
                return text.strip() if text else ''
            except Exception as e:
                logger.error(f"Error extracting text from PDF: {e}")
                return ''
        
        # Handle DOCX files
        elif file_ext == 'docx':
            try:
                docx_file = io.BytesIO(content)
                doc = Document(docx_file)
                text = ''
                for paragraph in doc.paragraphs:
                    text += paragraph.text + '\n'
                return text.strip() if text else ''
            except Exception as e:
                logger.error(f"Error extracting text from DOCX: {e}")
                return ''
        
        # Handle plain text files
        elif file_ext in ['txt', 'text']:
            if isinstance(content, bytes):
                try:
                    return content.decode('utf-8')
                except UnicodeDecodeError:
                    return content.decode('latin-1')
            return str(content)
        
        # Fallback for other file types
        else:
            if isinstance(content, bytes):
                try:
                    return content.decode('utf-8')
                except UnicodeDecodeError:
                    return content.decode('latin-1')
            return str(content)
            
    except Exception as e:
        logger.error(f"Error extracting text from file: {e}")
        return ""
