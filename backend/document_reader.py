import os
import logging
from pathlib import Path
from typing import Optional, List

try:
    from docx import Document
    try:
        import pypdf as PyPDF2
    except ImportError:
        import PyPDF2
except ImportError:
    logging.warning("Document parsing libraries not installed")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentReader:
    """
    Read and extract text from various document formats
    Supports: PDF, DOCX, TXT, and other text-based files
    """
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt', '.md', '.doc', '.rtf']
    
    def read_pdf(self, file_path: str) -> Optional[str]:
        """Extract text from PDF"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
            
            logger.info(f"PDF read successfully: {file_path}")
            return text
        except Exception as e:
            logger.error(f"Error reading PDF: {e}")
            return None
    
    def read_docx(self, file_path: str) -> Optional[str]:
        """Extract text from DOCX"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            logger.info(f"DOCX read successfully: {file_path}")
            return text
        except Exception as e:
            logger.error(f"Error reading DOCX: {e}")
            return None
    
    def read_text_file(self, file_path: str, encoding: str = 'utf-8') -> Optional[str]:
        """Read plain text file"""
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                text = file.read()
            
            logger.info(f"Text file read successfully: {file_path}")
            return text
        except Exception as e:
            logger.error(f"Error reading text file: {e}")
            return None
    
    def read_document(self, file_path: str) -> Optional[str]:
        """
        Read any supported document format
        Auto-detects file type and extracts text
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return None
            
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.pdf':
                return self.read_pdf(file_path)
            elif file_ext in ['.docx', '.doc']:
                return self.read_docx(file_path)
            elif file_ext in ['.txt', '.md', '.rtf']:
                return self.read_text_file(file_path)
            else:
                logger.warning(f"Unsupported file format: {file_ext}")
                return None
        except Exception as e:
            logger.error(f"Error reading document: {e}")
            return None
    
    def extract_summary(self, text: str, lines: int = 5) -> str:
        """Extract summary from text (first N lines)"""
        try:
            sentences = text.split('.')
            summary = '. '.join(sentences[:lines]) + '.'
            return summary
        except Exception as e:
            logger.error(f"Error extracting summary: {e}")
            return text[:200]
    
    def search_in_document(self, text: str, query: str) -> List[str]:
        """Search for text in document"""
        try:
            results = []
            for line in text.split('\n'):
                if query.lower() in line.lower():
                    results.append(line)
            
            logger.info(f"Found {len(results)} matches for '{query}'")
            return results
        except Exception as e:
            logger.error(f"Error searching document: {e}")
            return []

# Global document reader instance
document_reader = DocumentReader()
