from llm import ask_gemini

def detect_intent(user):
    prompt = f"""
Classify the intent of this message into ONE word only:

Options:
greeting
inquiry
high_intent

Message: "{user}"

Answer:
"""

    response = ask_gemini(prompt)

    # ✅ CLEAN OUTPUT
    response = response.lower().strip()

    if "greeting" in response:
        return "greeting"
    elif "high" in response:
        return "high_intent"
    elif "inquiry" in response:
        return "inquiry"
    else:
        return "inquiry"  # fallback