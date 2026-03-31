"""Image generation (mock) and analysis (Gemini) service."""

import httpx
import google.generativeai as genai
from app.config import GEMINI_API_KEY
from app import database as db

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def generate_image(project_id: str, prompt: str) -> dict:
    """Generate an image from a prompt using a free placeholder service.

    Uses pollinations.ai — a free, no-auth image generation API.
    Falls back to a placeholder if the service is unavailable.
    """
    encoded_prompt = prompt.replace(" ", "%20")
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&nologo=true"

    # Verify the URL works (pollinations generates on-the-fly)
    try:
        resp = httpx.head(image_url, timeout=10, follow_redirects=True)
        if resp.status_code != 200:
            image_url = f"https://placehold.co/768x768/333/fff?text=Generated+Image"
    except Exception:
        image_url = f"https://placehold.co/768x768/333/fff?text=Generated+Image"

    return db.create_image(project_id, prompt, image_url)


def analyze_image(image_id: str, question: str = "Describe this image in detail.") -> str:
    """Analyze an image using Gemini's vision capabilities."""
    image = db.get_image(image_id)
    image_url = image["image_url"]

    if not GEMINI_API_KEY:
        analysis = f"[Gemini API key not configured] Mock analysis of image: The image was generated from the prompt '{image['prompt']}'. It likely depicts the described scene."
        db.update_image_analysis(image_id, analysis)
        return analysis

    try:
        # Download the image for Gemini
        resp = httpx.get(image_url, timeout=30, follow_redirects=True)
        resp.raise_for_status()
        image_bytes = resp.content

        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content([
            question,
            {"mime_type": "image/png", "data": image_bytes}
        ])
        analysis = response.text
        db.update_image_analysis(image_id, analysis)
        return analysis
    except Exception as e:
        fallback = f"Image analysis failed: {e}. The image was generated from prompt: '{image['prompt']}'"
        db.update_image_analysis(image_id, fallback)
        return fallback
