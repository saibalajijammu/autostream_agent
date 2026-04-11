import google.generativeai as genai
import os
from dotenv import load_dotenv

#  Load .env file
load_dotenv(override=True)

#  Get API key
api_key = os.getenv("GOOGLE_API_KEY")

genai.configure(api_key=api_key)

model = genai.GenerativeModel("models/gemini-flash-latest")

def ask_gemini(prompt):
    try:
        response = model.generate_content(prompt)

        if response.candidates:
            parts = response.candidates[0].content.parts
            if parts:
                return parts[0].text

        return "Sorry, I couldn't generate a response."

    except Exception as e:
        return f"Error: {str(e)}"