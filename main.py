from rag import create_vector_db, retrieve_context
from intent import detect_intent
from memory import Memory
from tools import mock_lead_capture
from llm import ask_gemini

db = create_vector_db()
memory = Memory()

collecting = False
step = 0

print("🤖 AutoStream Agent Ready!\n")

while True:
    user = input("User: ")

    intent = detect_intent(user)
    print(f"(Intent: {intent})")

    # 🔹 NORMAL FLOW
    if not collecting:

        # ONLY trigger lead flow on HIGH INTENT
        if intent == "high_intent":
            print("Bot: Great! Let's get you started. What's your name?")
            collecting = True
            step = 1
            continue

        # RAG
        context = retrieve_context(db, user)

        prompt = f"""
        You are AutoStream assistant.

        Answer ONLY using this:
        {context}

        User: {user}
        """

        response = ask_gemini(prompt)
        print("Bot:", response)

    # 🔹 LEAD COLLECTION FLOW
    else:
        if step == 1:
            memory.name = user
            print("Bot: Please enter your email:")
            step = 2

        elif step == 2:
            memory.email = user
            print("Bot: Which platform do you use? (YouTube/Instagram)")
            step = 3

        elif step == 3:
            memory.platform = user

            # ✅ STRICT RULE: ONLY AFTER ALL 3 VALUES
            if memory.is_complete():
                mock_lead_capture(
                    memory.name,
                    memory.email,
                    memory.platform
                )

                print("Bot: 🎉 Done! Our team will contact you soon.")

                # Reset
                collecting = False
                step = 0
                memory = Memory()
import pandas as pd
import sqlite3

if st.sidebar.checkbox("Show Captured Leads"):
    conn = sqlite3.connect('autostream_leads.db')
    # Use Pandas to read the SQL table into a dataframe
    df = pd.read_sql_query("SELECT * FROM leads", conn)
    st.dataframe(df)
    conn.close()