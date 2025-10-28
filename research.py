import streamlit as st
from groq import Groq
import requests
import json
import re

# =========================
# CONFIGURATION
# =========================
API_KEY = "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"
YT_API_KEY = "AIzaSyAn8V45CeSiIQTx9bIiptXszhQKB7yaD0Y"

client = Groq(api_key=API_KEY)

st.set_page_config(page_title="AI Note Researcher", layout="wide")
st.title("📚 AI Note Researcher – Auto Notes + YouTube + Quiz")

# =========================
# USER INPUT
# =========================
topic = st.text_input("🔍 Enter the topic or subject you want notes for:")

# =========================
# YOUTUBE SEARCH FUNCTION
# =========================
def get_best_youtube_video(query):
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": query + " tutorial educational",
        "type": "video",
        "maxResults": 5,
        "order": "relevance",
        "key": YT_API_KEY
    }
    r = requests.get(url, params=params)
    data = r.json()
    if "items" in data and len(data["items"]) > 0:
        v = data["items"][0]
        video_id = v["id"]["videoId"]
        title = v["snippet"]["title"]
        channel = v["snippet"]["channelTitle"]
        thumbnail = v["snippet"]["thumbnails"]["high"]["url"]
        return {
            "id": video_id,
            "title": title,
            "channel": channel,
            "thumbnail": thumbnail
        }
    return None

# =========================
# CLEAN JSON HELPER
# =========================
def extract_json(text):
    """Extract the first valid JSON block from AI output."""
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        json_str = match.group(0)
        json_str = json_str.replace("“", '"').replace("”", '"').replace("’", "'")
        try:
            return json.loads(json_str)
        except:
            return None
    return None

# =========================
# MAIN ACTION
# =========================
if st.button("🚀 Generate AI Notes, YouTube & Quiz"):
    if not topic:
        st.warning("Please enter a topic first.")
    else:
        with st.spinner(f"Researching '{topic}' and generating results..."):
            # Step 1: YouTube video
            yt_data = get_best_youtube_video(topic)
            st.session_state.video = yt_data

            # Step 2: AI note and quiz generation
            prompt = f"""
            You are an expert educator and web researcher.
            Research the topic: "{topic}" using your general knowledge.
            Summarize it into clear, structured study notes (with headings, examples, and bullet points).
            Then, create 5 multiple-choice questions (A–D) based on those notes.
            Respond strictly in **valid JSON** format:
            {{
              "notes": "string",
              "quiz": [
                {{
                  "question": "string",
                  "options": ["A","B","C","D"],
                  "correct": "A"
                }}
              ]
            }}
            """

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )

            result_text = response.choices[0].message.content.strip()
            data = extract_json(result_text)

        if data:
            st.session_state.notes = data.get("notes", "")
            st.session_state.quiz = data.get("quiz", [])
            st.success("✅ Notes and quiz generated successfully!")
        else:
            st.error("❌ Could not parse AI response. Try again.")
            st.text_area("Raw output:", result_text)

# =========================
# DISPLAY YOUTUBE VIDEO
# =========================
if "video" in st.session_state and st.session_state.video:
    st.divider()
    st.header("🎥 Recommended YouTube Video")
    vid = st.session_state.video
    st.markdown(f"**{vid['title']}**  \n📺 *{vid['channel']}*")
    st.video(f"https://www.youtube.com/watch?v={vid['id']}")

# =========================
# DISPLAY NOTES
# =========================
if "notes" in st.session_state and st.session_state.notes:
    st.divider()
    st.header("📝 Generated Notes")
    st.markdown(st.session_state.notes)

# =========================
# QUIZ SECTION
# =========================
if "quiz" in st.session_state and st.session_state.quiz:
    st.divider()
    st.header("🧠 Take the Quiz")

    questions = st.session_state.quiz
    responses = {}

    for i, q in enumerate(questions):
        st.markdown(f"### Q{i+1}. {q['question']}")
        responses[i] = st.radio(
            "Choose your answer:",
            q["options"],
            key=f"q{i}",
            index=None  # ensures no preselected option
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
