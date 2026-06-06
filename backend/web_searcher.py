import requests
import logging
from typing import List, Dict
from bs4 import BeautifulSoup
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSearcher:
    """
    Web search and information retrieval
    Uses trusted sources like Google, Wikipedia, and official websites
    """
    
    def __init__(self):
        self.trusted_domains = [
            'google.com',
            'wikipedia.org',
            'gov.uk',
            '.edu',
            'bbc.com',
            'reuters.com',
            'apnews.com',
            'nytimes.com',
            'official websites'
        ]
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'VoiceAI Assistant/1.0'
        })
    
    def search_google(self, query: str) -> List[Dict]:
        """
        Search Google for information
        Returns results from trusted sources
        """
        try:
            logger.info(f"Searching Google for: {query}")
            
            # Note: This would require Google Custom Search API in production
            # For now, we'll return a structured response format
            
            results = []
            # This would be replaced with actual Google API call
            # For demonstration purposes:
            
            return results
        except Exception as e:
            logger.error(f"Error searching Google: {e}")
            return []
    
    def search_wikipedia(self, query: str) -> Dict:
        """Search Wikipedia for information"""
        try:
            logger.info(f"Searching Wikipedia for: {query}")
            
            # Wikipedia API endpoint
            url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'format': 'json',
                'titles': query,
                'prop': 'extracts',
                'explaintext': True,
                'exintro': True
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            pages = data.get('query', {}).get('pages', {})
            
            for page_id, page_data in pages.items():
                if 'extract' in page_data:
                    return {
                        'title': page_data.get('title', 'Unknown'),
                        'content': page_data.get('extract', ''),
                        'url': f"https://en.wikipedia.org/?curid={page_id}",
                        'source': 'Wikipedia'
                    }
            
            return None
        except Exception as e:
            logger.error(f"Error searching Wikipedia: {e}")
            return None
    
    def get_news(self, query: str, limit: int = 5) -> List[Dict]:
        """Get news about a topic"""
        try:
            logger.info(f"Fetching news about: {query}")
            
            # This would integrate with a news API in production
            # For demonstration, return empty list
            
            return []
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []
    
    def fetch_website_content(self, url: str) -> str:
        """Fetch and parse website content"""
        try:
            if not self._is_trusted_domain(url):
                logger.warning(f"Untrusted domain: {url}")
                return None
            
            logger.info(f"Fetching content from: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text[:1000]  # Return first 1000 chars
        except Exception as e:
            logger.error(f"Error fetching website: {e}")
            return None
    
    def _is_trusted_domain(self, url: str) -> bool:
        """Check if domain is trusted"""
        for trusted in self.trusted_domains:
            if trusted in url.lower():
                return True
        return False
    
    def answer_question(self, question: str) -> str:
        """
        Try to answer a question using trusted sources
        """
        try:
            logger.info(f"Answering question: {question}")
            
            # Try Wikipedia first for general knowledge
            wiki_result = self.search_wikipedia(question)
            if wiki_result:
                return f"According to Wikipedia: {wiki_result['content'][:500]}..."
            
            # Could add more sources here
            return "I couldn't find reliable information about that. Could you rephrase your question?"
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return "I'm having trouble searching for information right now."

# Global web searcher instance
web_searcher = WebSearcher()
