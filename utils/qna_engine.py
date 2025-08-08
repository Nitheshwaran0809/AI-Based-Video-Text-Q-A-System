import os
import google.generativeai as genai
from dotenv import load_dotenv
import re

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-1.5-flash")

def ask_question(content, question, is_video=False):
    if is_video:
        transcript = "\n".join([
            f"[{seg['start']:.2f} - {seg['end']:.2f}]: {seg['text']}" for seg in content
        ])
        prompt = f"""Below is a video transcript with timestamps. 
Answer the question using the most relevant parts and return the answer with timestamp references.

Transcript:
{transcript}

Question: {question}

Respond with a summary and any useful timestamps.
"""
    else:
        prompt = f"""Here is a document:

{content}

Answer the question below by quoting the most relevant sentence or passage.
Use triple quotes around the quoted text like this: \"\"\"quoted passage\"\"\".

Question: {question}
"""

    response = model.generate_content(prompt)
    response_text = response.text.strip()

    # Remove any triple-quoted blocks and keep the quoted text only
    response_text = re.sub(r'"""(.*?)"""', r'\1', response_text, flags=re.DOTALL)

    return response_text
