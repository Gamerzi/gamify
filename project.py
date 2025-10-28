import streamlit as st
from groq import Groq
import json
import re
import datetime
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# CONFIGURATION
# =========================
API_KEY = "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"
client = Groq(api_key=API_KEY)

st.set_page_config(page_title="AI Learning Journal + Projects", layout="wide")
st.title("📘 AI Learning Journal + Project Recommender")
st.markdown("Your all-in-one AI-powered learning tracker, notes generator, and project mentor.")

# =========================
# UTILS
# =========================
def extract_json(text):
    """Extract and clean valid JSON from AI response."""
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        json_str = match.group(0)
        json_str = json_str.replace("“", '"').replace("”", '"').replace("’", "'")
        try:
            return json.loads(json_str)
        except Exception as e:
            print("JSON parsing error:", e)
            return None
    return None

# =========================
# TOPIC INPUT + NOTE UPLOAD
# =========================
st.divider()
st.header("🎯 Topic & Note Input")

topic = st.text_input("Enter the topic you are learning (e.g., Neural Networks, Web Security, etc.)")
uploaded_file = st.file_uploader("📄 Upload your notes (optional, text or pdf preferred)")

uploaded_notes = ""
if uploaded_file:
    uploaded_notes = uploaded_file.read().decode("utf-8", errors="ignore")
    st.success("Notes uploaded successfully!")

# =========================
# AI NOTE GENERATION
# =========================
if st.button("🧠 Generate Smart Notes from Web Research"):
    if not topic.strip():
        st.warning("Please enter a topic name first.")
    else:
        with st.spinner("AI is researching and creating notes..."):
            prompt = f"""
            You are an AI researcher creating detailed study notes for the topic: "{topic}".
            Use general web knowledge, concepts, and examples.
            If the user provides notes, merge and enhance them.

            Uploaded notes:
            {uploaded_notes}

            Structure your response in sections:
            1. Introduction
            2. Key Concepts
            3. Real-world Applications
            4. Summary
            """

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )

            st.session_state.generated_notes = response.choices[0].message.content.strip()
            st.success("✅ AI-generated notes created!")

if "generated_notes" in st.session_state:
    st.divider()
    st.header("📝 AI-Generated Notes")
    st.text_area("Notes:", st.session_state.generated_notes, height=400)

# =========================
# PROJECT RECOMMENDATIONS
# =========================
if st.button("🚀 Suggest Real-World Projects"):
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        with st.spinner("AI is finding real-world project ideas..."):
            context = st.session_state.get("generated_notes", uploaded_notes)
            prompt = f"""
            The user is learning about "{topic}".
            Based on the topic and notes below, suggest 3 real-world project ideas:
            {context}

            Respond in pure JSON format:
            {{
              "projects": [
                {{
                  "title": "string",
                  "description": "string",
                  "skills_used": ["skill1", "skill2", "skill3"]
                }}
              ]
            }}
            """

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8
            )

            result_text = response.choices[0].message.content.strip()
            data = extract_json(result_text)

        if data:
            st.session_state.projects = data.get("projects", [])
            st.success("✅ Project recommendations generated!")
        else:
            st.error("❌ Could not parse AI response. Try again.")
            st.text_area("Raw AI Output:", result_text)

if "projects" in st.session_state and st.session_state.projects:
    st.divider()
    st.header("💡 Real-World Project Ideas")
    for i, proj in enumerate(st.session_state.projects, 1):
        st.markdown(f"### {i}. {proj['title']}")
        st.markdown(f"**Description:** {proj['description']}")
        st.markdown(f"**🛠 Skills Used:** {', '.join(proj['skills_used'])}")
        st.markdown("---")

# =========================
# LEARNING JOURNAL
# =========================
st.divider()
st.header("📖 Daily Learning Journal")

journal_entry = st.text_area("Write what you learned today...", height=200)
if st.button("💾 Save Entry"):
    if "journal" not in st.session_state:
        st.session_state.journal = []

    today = datetime.date.today().strftime("%Y-%m-%d")
    st.session_state.journal.append({"date": today, "entry": journal_entry})
    st.success("✅ Journal entry saved!")

# =========================
# PROGRESS VISUALIZATION
# =========================
if "journal" in st.session_state and len(st.session_state.journal) > 0:
    st.divider()
    st.header("📊 Learning Progress Tracker")

    df = pd.DataFrame(st.session_state.journal)
    df["word_count"] = df["entry"].apply(lambda x: len(x.split()))

    st.dataframe(df[["date", "word_count"]])

    # Line chart
    st.line_chart(df.set_index("date")["word_count"], height=250, use_container_width=True)

    # Pie chart of activity
    fig, ax = plt.subplots()
    ax.pie(df["word_count"], labels=df["date"], autopct="%1.1f%%", startangle=90)
    ax.axis("equal")
    st.pyplot(fig)

# =========================
# FOOTER
# =========================
st.divider()
st.markdown(
    "<center>✨ Built with Streamlit + Groq | AI-powered learning companion ✨</center>",
    unsafe_allow_html=True
)
