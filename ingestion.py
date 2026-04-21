import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def read_txt(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def read_pdf(file_path: str) -> str:
    text = ""
    reader = PdfReader(file_path)
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

def read_url(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, 'html.parser')
    # Extract text from paragraphs to avoid boilerplate
    paragraphs = soup.find_all('p')
    return " ".join([p.get_text() for p in paragraphs])

def ingest_source(source: str) -> str:
    """Routes the source to the correct ingestion function."""
    try:
        if source.startswith("http://") or source.startswith("https://"):
            return read_url(source)
        elif source.endswith(".pdf"):
            return read_pdf(source)
        elif source.endswith(".txt"):
            return read_txt(source)
        else:
            raise ValueError(f"Unsupported source format: {source}")
    except Exception as e:
        logger.error(f"Failed to ingest {source}: {e}")
        raise