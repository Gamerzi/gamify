import streamlit as st
from PyPDF2 import PdfReader
from groq import Groq
import json
import io
import os

# =========================
# CONFIGURATION
# =========================
st.set_page_config(page_title="AI DSA Quiz Generator", page_icon="🧠", layout="centered")
st.title("🧠 AI DSA Quiz Generator")
st.caption("Upload your DSA notes (PDF or TXT) and test yourself with an AI-generated quiz!")

# Initialize Groq client
API_KEY = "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"
client = Groq(api_key=API_KEY)

# =========================
# 🎥 YOUTUBE VIDEO SECTION
# =========================
st.subheader("🎥 Watch YouTube Video")
yt_url = st.text_input("Paste a YouTube video link here:")

if yt_url:
    # Automatically embed the video if a valid YouTube link is provided
    if "youtube.com/watch?v=" in yt_url or "youtu.be/" in yt_url:
        st.video(yt_url)
    else:
        st.warning("⚠️ Please enter a valid YouTube link (e.g. https://www.youtube.com/watch?v=...)")

st.divider()

# =========================
# 📚 FILE UPLOAD SECTION
# =========================
uploaded_file = st.file_uploader("📤 Upload your DSA notes", type=["pdf", "txt"])

text = ""

if uploaded_file is not None:
    # Extract text based on file type
    if uploaded_file.type == "application/pdf":
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    elif uploaded_file.type == "text/plain":
        text = uploaded_file.read().decode("utf-8")

    st.success("✅ Notes uploaded successfully!")
    st.write("Preview:")
    st.text_area("📄 Extracted Notes (Preview)", text[:1000] + "..." if len(text) > 1000 else text, height=200)

    # =========================
    # 🧩 GENERATE QUIZ SECTION
    # =========================
    if st.button("🧩 Generate Quiz"):
        with st.spinner("Generating AI-based quiz from your notes..."):
            prompt = f"""
You are an expert DSA teacher. Based on the following study notes, create 5 multiple-choice questions.

Each question should have this JSON format:
[
  {{
    "question": "...",
    "options": ["A", "B", "C", "D"],
    "correct": "A"
  }}
]

Notes:
{text[:5000]}  # Limit input to avoid context overflow
"""

            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7
                )

                quiz_json = response.choices[0].message.content.strip()
                questions = json.loads(quiz_json)

                st.success("✅ Quiz generated successfully!")

                # Store in session for later validation
                st.session_state.questions = questions

            except Exception as e:
                st.error(f"Error generating quiz: {str(e)}")

# =========================
# 🧠 QUIZ SECTION
# =========================
if "questions" in st.session_state:
    st.divider()
    st.header("🧠 Take the Quiz")

    questions = st.session_state.questions
    responses = {}

    for i, q in enumerate(questions):
        st.markdown(f"### Q{i+1}. {q['question']}")
        responses[i] = st.radio(
            "Choose your answer:",
            q["options"],
            key=f"q{i}",
            index=None  # 👈 ensures no option is preselected
        )

    if st.button("✅ Submit Answers"):
        score = 0
        for i, q in enumerate(questions):
            correct_option = q["options"][ord(q["correct"].upper()) - ord('A')]
            if responses[i] == correct_option:
                score += 1

        st.success(f"🎯 Your Score: {score}/{len(questions)}")

        st.subheader("📊 Feedback")
        for i, q in enumerate(questions):
            correct_option = q["options"][ord(q["correct"].upper()) - ord('A')]
            if responses[i] == correct_option:
                st.markdown(f"✅ **Q{i+1}: Correct!** ({correct_option})")
            else:
                st.markdown(f"❌ **Q{i+1}: Wrong.** Correct answer: **{correct_option}**")
