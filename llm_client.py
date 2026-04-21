import json
import logging
from google import genai
from google.genai import errors
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from config import GEMINI_API_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the new Gemini Client
client = genai.Client(api_key=GEMINI_API_KEY)

# Define the expected JSON schema prompt
SYSTEM_PROMPT = """
You are an expert data extraction assistant. Analyze the following text and output ONLY valid JSON.
The JSON must perfectly match this structure:
{
    "summary": "A 2-3 sentence summary of the text",
    "key_entities": ["Entity1", "Entity2", "Entity3"],
    "sentiment": "Positive/Neutral/Negative",
    "sentiment_confidence": 0.95,
    "relevant_questions": ["Question 1?", "Question 2?", "Question 3?"]
}
Do not include markdown formatting (like ```json). Just the raw JSON.
"""

# Retry logic: Updated to catch the new SDK's APIError
@retry(
    wait=wait_exponential(multiplier=2, min=15, max=60),
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type(errors.APIError),
    reraise=True
)
def call_llm(text_chunk: str) -> dict:
    prompt = f"{SYSTEM_PROMPT}\n\nTEXT TO ANALYZE:\n{text_chunk}"
    
    # New SDK generation syntax using the upgraded 2.5 model
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
    )
    
    # Handle malformed JSON safely
    try:
        raw_text = response.text.strip()
        # Clean up in case the LLM adds markdown blocks
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:-3].strip()
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:-3].strip()
            
        parsed_json = json.loads(raw_text)
        return parsed_json
    except (json.JSONDecodeError, AttributeError) as e:
        logger.error(f"Failed to parse JSON from LLM output. Error: {str(e)}")
        # Return a safe fallback schema
        return {
            "summary": "Error: Unparseable response",
            "key_entities": [],
            "sentiment": "Unknown",
            "sentiment_confidence": 0.0,
            "relevant_questions": []
        }