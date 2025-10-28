import streamlit as st
from groq import Groq
import json
import re
import time
import datetime

# =========================
# CONFIG
# =========================
# NOTE: Using a placeholder key for a working example.
# Replace this with your actual key or use st.secrets.
API_KEY = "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"
MODEL_NAME = "openai/gpt-oss-120b"

client = Groq(api_key=API_KEY)

st.set_page_config(page_title="AI Learning Roadmap Generator (robust JSON)", layout="wide")
st.title("📘 AI Learning Roadmap Generator")
st.markdown("Enter a topic, choose duration, and get a week-by-week learning plan. The app retries and validates JSON output automatically.")

# =========================
# Robust JSON extractor
# =========================
def extract_json_from_text(text: str):
    """Extract JSON robustly from mixed text."""
    if not text:
        return None

    # 1) fenced json block first
    fence_match = re.search(r"```(?:json)?\s*(\{[\s\S]*?\}|\[[\s\S]*?\])\s*```", text, re.I)
    if fence_match:
        candidate = fence_match.group(1)
    else:
        # 2) find first balanced {...} block
        candidate = None
        start_idx = None
        stack = []
        for i, ch in enumerate(text):
            if ch == "{":
                if start_idx is None:
                    start_idx = i
                stack.append(ch)
            elif ch == "}":
                if stack:
                    stack.pop()
                    if not stack and start_idx is not None:
                        candidate = text[start_idx:i + 1]
                        break
        if not candidate:
            arr_match = re.search(r"(\[[\s\S]*\])", text)
            if arr_match:
                candidate = arr_match.group(1)

    if not candidate:
        return None

    # cleanup helper
    def clean(s: str) -> str:
        s = s.strip()
        s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
        s = re.sub(r",\s*([}\]])", r"\1", s)
        # FIX: Replace variable-width look-behind with a matching group.
        # This matches a delimiter (:, [, or ,) followed by optional whitespace,
        # then the single-quoted string, followed by optional whitespace and a delimiter (] or }).
        # It replaces it by wrapping the inner content in double quotes while preserving the delimiters and whitespace.
        s = re.sub(r"([:\[,]\s*)'([^']*)'(\s*[,}\]])", r'\1"\2"\3', s)
        return s

    candidate_clean = clean(candidate)

    try:
        return json.loads(candidate_clean)
    except Exception:
        # Final attempt: replace all single quotes with double quotes
        try:
            cand2 = candidate_clean.replace("'", '"')
            return json.loads(cand2)
        except Exception:
            return None


# =========================
# Generate with retries
# =========================
def generate_plan(topic: str, months: int, intensity: str, notes: str, max_retries: int = 2):
    weeks_total = months * 4
    base_prompt = f"""
You are an expert learning designer and mentor. The user is studying: "{topic}".
Produce a practical, project-driven learning plan for approximately {months} month(s) (~{weeks_total} weeks).
Consider intensity: {intensity}.
If user notes are provided, use them to tailor the plan:
{notes if notes.strip() else '[no user notes provided]'}

Return ONLY valid JSON inside a fenced code block with language json. Example format:

```json
{{
  "topic": "<topic string>",
  "duration": "{months} months",
  "intensity": "{intensity}",
  "overview": "<short overview>",
  "weeks": [
    {{
      "week": 1,
      "goal": "<short goal>",
      "hours": "<estimated hours>",
      "tasks": ["task1","task2"],
      "resources": ["resource1","resource2"]
    }}
  ],
  "milestones": ["milestone1","milestone2"],
  "final_project": {{
    "title": "<title>",
    "description": "<description>",
    "steps": ["step1","step2"]
  }}
}}
"""
    attempt = 0
    raw = None

    while attempt <= max_retries:
        attempt += 1
        try:
            resp = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": base_prompt}],
                temperature=0.2,
                max_tokens=2048 # Increased max_tokens for safety
            )
            raw = resp.choices[0].message.content.strip()
        except Exception as e:
            return None, f"API error: {e}"

        parsed = extract_json_from_text(raw)
        if parsed:
            return parsed, raw
        else:
            if attempt <= max_retries:
                # Append a stricter instruction for retry
                base_prompt = (
                    "IMPORTANT: Return ONLY a JSON object wrapped in ```json ... ``` with no additional text. Do not include a preamble or any explanation.\n\n"
                    + base_prompt
                )
                time.sleep(0.6)
            else:
                return None, raw


# =========================
# UI Inputs
# =========================

st.divider()
st.header("🎯 Topic & Duration")

topic = st.text_input("Topic (e.g., 'Data Structures and Algorithms', 'React.js', 'Deep Learning')")

col1, col2, col3 = st.columns([1, 1, 1])
with col1:
    months_choice = st.selectbox("Choose months", options=["2 months", "3 months", "Custom"], index=1)
with col2:
    intensity = st.selectbox(
        "Intensity",
        options=["Light (5-7 hrs/week)", "Moderate (8-12 hrs/week)", "Intensive (15+ hrs/week)"],
        index=1,
    )
with col3:
    custom_months = st.number_input("If Custom, enter months (1-6):", min_value=1, max_value=6, value=2)

months = int(custom_months) if months_choice == "Custom" else (2 if months_choice == "2 months" else 3)
notes = st.text_area("Optional: paste your own notes or context to tailor the plan (optional)", height=120)

generate_button = st.button("🧭 Generate Learning Plan")
regenerate_button = st.button("🔁 Regenerate (strict JSON)")

# =========================
# Generation trigger
# =========================

if generate_button or regenerate_button:
    if not topic.strip():
        st.warning("Please enter a topic.")
    else:
        with st.spinner("Generating plan — validating JSON..."):
            retries = 0 if regenerate_button else 2
            parsed_plan, raw_output = generate_plan(topic, months, intensity, notes, max_retries=retries)
            if parsed_plan:
                st.success("✅ Plan generated and parsed successfully.")
                st.session_state["learning_plan"] = parsed_plan
                st.session_state["raw_output"] = raw_output
                st.session_state["last_generated_at"] = datetime.datetime.now().isoformat()
            else:
                st.error("❌ Could not parse AI response as JSON after attempts. See raw output below.")
                st.session_state["raw_output"] = raw_output
                st.code(raw_output or "No output", language="json")

# =========================
# Display plan
# =========================

if "learning_plan" in st.session_state:
    plan = st.session_state["learning_plan"]
    st.divider()
    st.header(f"📅 Learning Plan: {plan.get('topic', topic)} — {plan.get('duration', f'{months} months')}")
    st.markdown(f"**Intensity:** {plan.get('intensity', intensity)}")

    if plan.get("overview"):
        st.markdown("### Overview")
        st.write(plan.get("overview"))

    st.markdown("### Weekly Breakdown")
    weeks = plan.get("weeks", [])
    if isinstance(weeks, list) and weeks:
        for w in weeks:
            week_label = w.get("week", f"Week {weeks.index(w) + 1}")
            with st.expander(f"**Week {week_label}:** {w.get('goal', 'No Goal Specified')}"):
                st.write(f"**Estimated hours:** {w.get('hours', 'N/A')}")
                if w.get("tasks"):
                    st.markdown("**Tasks:**")
                    for t in w["tasks"]:
                        st.write(f"- {t}")
                if w.get("resources"):
                    st.markdown("**Resources:**")
                    for r in w["resources"]:
                        st.write(f"- {r}")
    else:
        st.info("No weekly breakdown found in the plan JSON.")

    if plan.get("milestones"):
        st.markdown("### Milestones")
        for m in plan["milestones"]:
            st.write(f"- {m}")

    if plan.get("final_project"):
        st.markdown("### Final Project")
        fp = plan["final_project"]
        st.markdown(f"**{fp.get('title','')}**")
        st.write(fp.get("description", ""))
        if fp.get("steps"):
            st.markdown("**Steps:**")
            for s in fp["steps"]:
                st.write(f"- {s}")

    st.caption(f"Generated at: {st.session_state.get('last_generated_at', '-')}")
    if st.checkbox("Show raw AI output"):
        st.code(st.session_state.get("raw_output", ""), language="json")


# =========================
# Help section
# =========================

st.divider()
st.header("Why parsing sometimes fails")
st.write(
"""
* The model may include extra commentary outside the JSON block.
* Smart quotes or trailing commas can break `json.loads`.
* Token limits can truncate JSON.

This app tries to fix those automatically — if it still fails, click **Regenerate (strict JSON)** for a cleaner output.
"""
)

st.markdown("---")
st.caption("Built with Streamlit + Groq. Future update: editable and savable learning plans.")