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

st.set_page_config(page_title="AI Learning Journal", layout="wide")
st.title("📘 AI Learning Journal")
st.markdown("Reflect daily, get AI feedback, and track your growth with data visualization.")

# =========================
# JSON CLEANER FUNCTION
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
# 📔 DAILY LEARNING JOURNAL
# =========================
st.divider()
st.header("📓 Daily Learning Journal")

reflection = st.text_area("✍️ Write what you learned today:", height=200)

if st.button("🧠 Analyze My Reflection"):
    if not reflection.strip():
        st.warning("Please write something first.")
    else:
        with st.spinner("AI is analyzing your reflection..."):
            journal_prompt = f"""
            You are an educational mentor AI.
            The user wrote this as their daily reflection:

            \"\"\"{reflection}\"\"\"

            1. Summarize what they learned in 3-4 bullet points.
            2. Identify their strengths and areas to improve.
            3. Give a motivational feedback in one line.
            4. Rate today's learning quality from 1 to 10.

            Respond strictly in JSON format:
            {{
              "summary": ["point1", "point2", "point3"],
              "strengths": "string",
              "improvements": "string",
              "motivation": "string",
              "rating": 8.5
            }}
            """
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": journal_prompt}],
                temperature=0.7
            )
            result_text = response.choices[0].message.content.strip()
            data = extract_json(result_text)

        if data:
            st.session_state.journal = data
            st.success("✅ Reflection analyzed successfully!")
        else:
            st.error("❌ Could not parse AI response. Try again.")
            st.text_area("Raw output:", result_text)

# =========================
# DISPLAY AI JOURNAL FEEDBACK
# =========================
if "journal" in st.session_state and st.session_state.journal:
    j = st.session_state.journal
    st.subheader("🧾 AI Summary of Your Learning")
    st.markdown("**Summary:**")
    for p in j["summary"]:
        st.markdown(f"- {p}")
    st.markdown(f"**💪 Strengths:** {j['strengths']}")
    st.markdown(f"**⚡ Improvements:** {j['improvements']}")
    st.markdown(f"**🌟 Motivation:** {j['motivation']}")
    st.markdown(f"**🏅 Rating:** {j['rating']}/10")

    today = datetime.date.today().strftime("%Y-%m-%d")
    entry = {
        "date": today,
        "topic": "General",
        "reflection": reflection,
        "ai_feedback": j,
        "rating": j["rating"]
    }
    if "progress" not in st.session_state:
        st.session_state.progress = []
    st.session_state.progress.append(entry)

# =========================
# 📊 PROGRESS DASHBOARD
# =========================
if "progress" in st.session_state and len(st.session_state.progress) > 0:
    st.divider()
    st.header("📈 Your Learning Progress")

    df = pd.DataFrame(st.session_state.progress)
    st.dataframe(df)

    # Learning Quality Trend
    if "rating" in df.columns and df["rating"].notnull().any():
        st.subheader("⭐ Learning Quality Over Time")
        fig2, ax2 = plt.subplots()
        df.groupby("date")["rating"].mean().plot(ax=ax2, color='green', marker="o")
        ax2.set_xlabel("Date")
        ax2.set_ylabel("Rating (1–10)")
        ax2.set_title("Daily Reflection Quality")
        st.pyplot(fig2)

        # Pie chart of ratings
        st.subheader("📊 Rating Distribution")
        fig3, ax3 = plt.subplots()
        df["rating"].value_counts().sort_index().plot.pie(
            autopct="%1.1f%%", ax=ax3, cmap="coolwarm", startangle=90
        )
        ax3.set_ylabel("")
        st.pyplot(fig3)
