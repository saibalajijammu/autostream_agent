import streamlit as st
from rag import create_vector_db, retrieve_context
from intent import detect_intent
from memory import Memory
from tools import mock_lead_capture
from llm import ask_gemini

# ---------------- INIT STATE ----------------
if "db" not in st.session_state:
    st.session_state.db = create_vector_db()

if "memory" not in st.session_state:
    st.session_state.memory = Memory()

if "collecting" not in st.session_state:
    st.session_state.collecting = False

if "step" not in st.session_state:
    st.session_state.step = 0

if "messages" not in st.session_state:
    st.session_state.messages = []

if "processing" not in st.session_state:
    st.session_state.processing = False

# ---------------- UI ----------------
st.title("🤖 AutoStream AI Assistant")
st.markdown("A SaaS product that provides automated video editing tools for content creators")



# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------- INPUT ----------------
user = st.chat_input("Type your message...")

if user:
    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": user
    })

    # Trigger processing
    st.session_state.processing = True
    st.session_state.current_user = user

# ---------------- PROCESS LOGIC ----------------
if st.session_state.processing:

    user = st.session_state.current_user
    memory = st.session_state.memory

    # 🔹 NORMAL FLOW
    if not st.session_state.collecting:

        intent = detect_intent(user)

        if intent == "high_intent":
            bot_reply = "Great! Let's get you started. What's your name?"
            st.session_state.collecting = True
            st.session_state.step = 1

        elif intent == "greeting":
            bot_reply = "Hello! How can I help you today?"

        else:
            context = retrieve_context(st.session_state.db, user)

            prompt = f"""
You are AutoStream assistant.

Answer clearly and properly formatted.

Context:
{context}

User question: {user}
"""

            bot_reply = ask_gemini(prompt)

    # 🔹 LEAD COLLECTION FLOW
    else:
        if st.session_state.step == 1:
            memory.name = user.strip()
            bot_reply = "Please enter your email:"
            st.session_state.step = 2

        elif st.session_state.step == 2:
            if "@" not in user:
                bot_reply = "Please enter a valid email."
            else:
                memory.email = user.strip()
                bot_reply = "Which platform do you use? (YouTube/Instagram)"
                st.session_state.step = 3

        elif st.session_state.step == 3:
            memory.platform = user.strip()

            # ✅ MOCK API CALL (FINAL REQUIREMENT)
            mock_lead_capture(
                memory.name,
                memory.email,
                memory.platform
            )

            bot_reply = "🎉 Lead captured successfully! Our team will contact you."

            # Reset state
            st.session_state.collecting = False
            st.session_state.step = 0
            st.session_state.memory = Memory()

    # Save bot reply
    st.session_state.messages.append({
        "role": "assistant",
        "content": bot_reply
    })

    # Stop duplicate execution
    st.session_state.processing = False

    # Rerun to refresh UI cleanly
    st.rerun()
