import streamlit as st
from rag import create_vector_db, retrieve_context
from intent import detect_intent
from memory import Memory
from tools import mock_lead_capture
from llm import ask_gemini
import time

# Custom CSS for WhatsApp-style chat
st.set_page_config(
    page_title="AutoStream Agent", 
    page_icon="🤖", 
    layout="centered"  # This creates the narrow, phone-like column
)
st.markdown("""
<style>
.user-message {
    display: flex;
    justify-content: flex-end;
    margin: 10px 0;
}
.user-bubble {
    background-color: #007bf1;
    color: white;
    padding: 10px 15px;
    border-radius: 18px;
    max-width: 60%;
    word-wrap: break-word;
    font-size: 14px;
}
.bot-message {
    display: flex;
    justify-content: flex-start;
    margin: 10px 0;
}
.bot-bubble {
    background-color: #e5e5ea;
    color: black;
    padding: 10px 15px;
    border-radius: 18px;
    max-width: 60%;
    word-wrap: break-word;
    font-size: 14px;
}
.chat-container {
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
    height: 500px;
    overflow-y: auto;
    border: 1px solid #ddd;
    border-radius: 8px;
    background-color: #f9f9f9;
}
.loading-dots {
    display: flex;
    gap: 5px;
    align-items: center;
    height: 20px;
}
.dot {
    width: 8px;
    height: 8px;
    background-color: #999;
    border-radius: 50%;
    animation: bounce 1.4s infinite;
}
.dot:nth-child(2) {
    animation-delay: 0.2s;
}
.dot:nth-child(3) {
    animation-delay: 0.4s;
}
@keyframes bounce {
    0%, 80%, 100% { opacity: 0.5; }
    40% { opacity: 1; }
}
.input-container {
    max-width: 800px;
    margin: 20px auto;
}
/* Container for icon and bubble */
.message-row {
    display: flex;
    align-items: flex-end; /* Aligns icon with the bottom of the bubble */
    margin: 10px 0;
}

.user-row {
    flex-direction: row-reverse; /* Puts user icon on the right */
}

.bot-row {
    flex-direction: row; /* Puts bot icon on the left */
}

.icon {
    font-size: 24px;
    margin: 0 10px;
}
</style>
""", unsafe_allow_html=True)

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
# Show chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'''
            <div class="message-row user-row">
                <div class="icon">👤</div>
                <div class="user-bubble">{msg["content"]}</div>
            </div>
        ''', unsafe_allow_html=True)
    else:
        st.markdown(f'''
            <div class="message-row bot-row">
                <div class="icon">🤖</div>
                <div class="bot-bubble">{msg["content"]}</div>
            </div>
        ''', unsafe_allow_html=True)

# Show loading animation if processing
# Show loading animation if processing
if st.session_state.processing:
    st.markdown('''
        <div class="message-row bot-row">
            <div class="icon">🤖</div>
            <div class="bot-bubble">
                <div class="loading-dots">
                    <div class="dot"></div>
                    <div class="dot"></div>
                    <div class="dot"></div>
                </div>
            </div>
        </div>
    ''', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ---------------- INPUT ----------------
st.markdown('<div class="input-container">', unsafe_allow_html=True)
user = st.chat_input("Type your message...")
st.markdown('</div>', unsafe_allow_html=True)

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
