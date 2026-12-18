import os
import logging
import requests
import json

# Configure logging for debugging API responses and errors
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("summarization_api.log"),
        logging.StreamHandler()
    ]
)

# Constants
MAX_WORDS = 200
GEMINI_MODEL = "gemini-3.5-flash-lite"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


def load_api_key() -> str:
    """Securely load the Gemini API key from environment variables."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logging.error("GEMINI_API_KEY environment variable is not set.")
        raise ValueError(
            "Missing API key. Please set the GEMINI_API_KEY environment variable."
        )
    return api_key


def truncate_text(text: str, max_words: int = MAX_WORDS) -> tuple[str, bool]:
    """
    Limit input text to a maximum number of words to optimize token usage.
    Returns the (possibly truncated) text and a boolean indicating if it was truncated.
    """
    words = text.split()
    if len(words) > max_words:
        logging.warning(
            f"Input text exceeds {max_words} words ({len(words)} words). Truncating."
        )
        return " ".join(words[:max_words]), True
    return text, False


def summarize_text(text: str, api_key: str) -> str:
    """Send a summarization request to the Google Gemini API."""
    prompt = f"Summarize the following text clearly and concisely:\n\n{text}"
    
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "maxOutputTokens": 150
        }
    }

    try:
        logging.info(f"Sending request to Gemini API ({GEMINI_MODEL})...")
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=15
        )

        # Log raw status code for debugging
        logging.info(f"API Response Status Code: {response.status_code}")

        # Handle specific HTTP error codes
        if response.status_code == 404:
            raise RuntimeError(
                f"Gemini could not find model '{GEMINI_MODEL}' or its endpoint "
                "(HTTP 404). Verify the model ID and that it is available to your API key."
            )

        if response.status_code == 400:
            error_msg = response.json().get("error", {}).get("message", "Bad Request")
            if "API_KEY_INVALID" in str(response.text):
                logging.error("Authentication failed: Invalid Gemini API key.")
                raise PermissionError("Invalid API key. Please check your GEMINI_API_KEY.")
            logging.error(f"Bad Request error: {error_msg}")
            raise RuntimeError(f"API Error (400): {error_msg}")

        elif response.status_code == 403:
            logging.error("Access denied: Invalid or unauthorized API key.")
            raise PermissionError("Invalid or unauthorized API key (403 Forbidden).")

        elif response.status_code == 401:
            logging.error("Authentication failed: Gemini rejected the API key.")
            raise PermissionError("Gemini rejected the API key (401 Unauthorized).")

        elif response.status_code == 429:
            logging.error("Rate limit exceeded (429 Too Many Requests).")
            raise RuntimeError("Rate limit exceeded. Please wait and try again later.")

        response.raise_for_status()

        data = response.json()
        logging.debug(f"Full API Response: {json.dumps(data, indent=2)}")

        # Extract the generated summary text
        summary = (
            data.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
            .strip()
        )

        if not summary:
            logging.warning("API returned an empty summary.")
            return "No summary could be generated from the response."

        return summary

    except requests.exceptions.Timeout:
        logging.error("The request to the Gemini API timed out.")
        raise TimeoutError("API request timed out. Please check your connection and try again.")
    except requests.exceptions.RequestException as err:
        logging.error("Network or request error occurred (%s).", type(err).__name__)
        raise RuntimeError(
            "Request failed while contacting Gemini. Check your network and API configuration."
        ) from err


def display_result(original_len: int, was_truncated: bool, summary: str) -> None:
    """Display the summarized output in a user-friendly format."""
    print("\n" + "=" * 60)
    print("                 GEMINI TEXT SUMMARIZATION                 ")
    print("=" * 60)
    print(f"Original word count : {original_len} words")
    if was_truncated:
        print(f"Note                : Input was truncated to {MAX_WORDS} words to save tokens.")
    print("-" * 60)
    print("SUMMARY:")
    print(summary)
    print("=" * 60 + "\n")


def main():
    sample_text = (
        "Artificial Intelligence and Large Language Models (LLMs) are transforming "
        "how software applications are built and operated. By leveraging LLM APIs "
        "such as Google Gemini, developers can integrate advanced natural language "
        "processing capabilities—including summarization, translation, and sentiment "
        "analysis—without the prohibitive costs and infrastructure required to train "
        "models from scratch. However, integrating these APIs into production systems "
        "requires careful attention to security, cost optimization, and reliability. "
        "Developers must store API keys securely using environment variables or secret "
        "managers rather than hardcoding them in source files. Additionally, enforcing "
        "input token limits helps control latency and billing, while robust error "
        "handling ensures applications gracefully manage rate limits and network timeouts."
    )

    try:
        api_key = load_api_key()
        original_word_count = len(sample_text.split())
        processed_text, was_truncated = truncate_text(sample_text, MAX_WORDS)

        summary = summarize_text(processed_text, api_key)
        display_result(original_word_count, was_truncated, summary)

    except (ValueError, PermissionError, TimeoutError, RuntimeError) as err:
        print(f"\n[ERROR] {err}\n")


if __name__ == "__main__":
    main()