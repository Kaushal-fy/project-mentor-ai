"""Language/translation agent for Project Mentor AI.

Uses Google Translate via googletrans library if available; otherwise provides placeholder
translation logic.
"""
from utils.helpers import tool
import re
from typing import Dict

try:
    from googletrans import Translator
    translator = Translator()
    GOOGLETRANS_AVAILABLE = True
except ImportError:
    GOOGLETRANS_AVAILABLE = False


def parse_translation_query(query: str) -> tuple[str, str]:
    """Parse query like 'Translate to German "text"' into (text, target_lang)."""
    lowered = query.lower()
    # Find target language
    match = re.search(r'translate.*to\s+(\w+)', lowered)
    target = match.group(1).capitalize() if match else "English"
    # Map common names to codes
    lang_map = {"German": "de", "French": "fr", "Spanish": "es", "Hindi": "hi", "English": "en"}
    target_code = lang_map.get(target, "en")
    # Extract text in quotes or after
    text_match = re.search(r'["\']([^"\']+)["\']', query) or re.search(r'translate.*to.*["\']?(.+)', query)
    text = text_match.group(1).strip() if text_match else query.replace("translate", "").strip()
    return text, target_code


@tool
def language_agent(query: str) -> Dict[str, str]:
    """Translate based on query.

    Parses the query to extract text and target language, then translates using Google Translate.
    """
    text, target = parse_translation_query(query)
    if GOOGLETRANS_AVAILABLE:
        try:
            result = translator.translate(text, dest=target)
            return {"answer": result.text}
        except Exception as e:
            return {"answer": f"Translation error: {e}"}

    # Fallback: naive placeholder
    return {"answer": f"[translated to {target}] {text}"}

