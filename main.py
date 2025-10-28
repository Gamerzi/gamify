import streamlit as st
from groq import Groq

# Initialize Groq Client
API_KEY = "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"
client = Groq(api_key=API_KEY)

# --- Streamlit Page Config ---
st.set_page_config(page_title="AI Learning Plan Generator", layout="centered")
st.title("🧠 Personalized Learning Plan Generator")
st.write("Answer a few quick questions and get your AI-powered learning roadmap with reasoning!")

# --- Questionnaire ---
questions = {
    "How do you prefer learning new concepts?": [
        "Watching videos",
        "Reading articles",
        "Doing hands-on projects",
        "Discussing with peers",
    ],
    "What motivates you the most while learning?": [
        "Curiosity to explore",
        "Career growth",
        "Solving real-world problems",
        "Recognition or competition",
    ],
    "Which skill area interests you most?": [
        "Programming",
        "AI / Machine Learning",
        "Business & Marketing",
        "Design & Creativity",
    ],
    "How do you handle complex problems?": [
        "Break them into smaller parts",
        "Try and fail until success",
        "Ask for help",
        "Avoid and move on",
    ],
}

# --- Collect user responses ---
user_answers = {}
for q, opts in questions.items():
    user_answers[q] = st.radio(q, opts, index=None)

# --- Buttons Section ---
col1, col2 = st.columns(2)
build_clicked = col1.button("🚀 Build Profile")
visualize_clicked = col2.button("📊 Visualize It")

# --- Generate Plan using Groq ---
def generate_learning_plan(answers):
    prompt = f"""
    You are an educational psychologist and mentor AI.
    The user answered the following psychometric questions:
    {answers}

    Analyze their behavior, learning style, and motivation.
    Create a detailed personalized learning plan that includes:
    1. Personality summary
    2. Learning style
    3. Motivation type
    4. 7-day structured plan
    5. Recommended resources
    6. Reasoning behind the plan
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert AI learning coach."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=1200,
    )
    return response.choices[0].message.content

# --- When Build Profile is clicked ---
if build_clicked:
    if None in user_answers.values():
        st.warning("Please answer all questions before building your profile.")
    else:
        st.info("🔍 Analyzing your responses using Groq LLaMA 3.3...")
        plan_text = generate_learning_plan(user_answers)
        st.session_state["plan"] = plan_text
        st.success("✅ Profile built successfully! Click '📊 Visualize It' to view your personalized plan.")

# --- When Visualize is clicked ---
if visualize_clicked:
    if "plan" in st.session_state:
        st.markdown("## 📘 Personalized Learning Plan")
        st.markdown(st.session_state["plan"])
    else:
        st.warning("Please build your profile first using the 'Build Profile' button.")
