import streamlit as st
import gemini_backend as demo  # your backend module with generate_response(prompt)
from datetime import datetime

# ----------------------------
# Page config & styles
# ----------------------------
st.set_page_config(
    page_title="Job Learning Path Recommendation",
    page_icon="🎯",
    layout="wide",
)

DARK_CSS = """
<style>
    /* Tweak markdown readability */
    .markdown-text-container p {line-height: 1.6}
    /* Buttons */
    .stButton>button {border-radius: 12px; padding: 0.6rem 1rem; font-weight: 600}
    /* Tags */
    .tag {display:inline-block; padding:4px 8px; margin:2px; border-radius:999px; background:#1f2937; color:#e5e7eb; font-size:12px}
</style>
"""
st.markdown(DARK_CSS, unsafe_allow_html=True)

# ----------------------------
# Helpers
# ----------------------------
def build_prompt(role: str,
                 experience: str,
                 industry: str,
                 hours_per_week: int,
                 learning_style: str,
                 skills_gap: str,
                 location: str) -> str:
    """Create a structured, high-signal prompt for Gemini."""
    template = f"""
You are an expert career and learning-path coach. Create a deeply practical, step-by-step plan for someone aiming for the role: **{role}**.

USER CONTEXT
- Current experience: {experience}
- Target industry/domain: {industry}
- Time available per week: {hours_per_week} hours
- Preferred learning style: {learning_style}
- Known skill gaps: {skills_gap if skills_gap else "Not specified"}
- Location: {location}

OUTPUT REQUIREMENTS (Markdown):
1) **Role Snapshot (5 bullets max)** — responsibilities, impact, typical stack/tools.
2) **Skills Matrix** — core technical skills, supporting skills, soft skills; tag each as Beginner/Intermediate/Advanced.
3) **Learning Roadmap**
   - Foundations (2–4 weeks): topics, micro-goals, suggested resources.
   - Intermediate (4–8 weeks): topics, hands-on labs, checkpoints.
   - Advanced (4–8+ weeks): specialization paths; include system design / MLOps / data pipelines as relevant.
   - For each stage include: outcomes, practice tasks, and assessment ideas.
4) **Projects (3–5)** — real portfolio projects with brief specs, acceptance criteria, stretch goals, and how to showcase.
5) **Certifications & Signals** — relevant certs (vendor-neutral + platform), when to take them, alternatives.
6) **Interview Prep Plan (2–4 weeks)** — study areas, question themes, mock interview drills, take-home strategies.
7) **Resource Pack** — 6–10 curated links (free-first), reputable courses, docs, communities (consider India-friendly options where helpful).
8) **30/60/90 Day On-Job Plan** — quick wins, integration, impact metrics.
9) **Career Ladder** — next roles and salary/impact levers.

Tone: clear, concise, actionable. Use headings, lists, and short paragraphs. Avoid fluff.
Provide all section titles and make it scannable.
    """
    return template.strip()

# ----------------------------
# Session state
# ----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []  # [{"role": "user"|"assistant", "content": str, "ts": datetime}]

# ----------------------------
# Sidebar controls
# ----------------------------
with st.sidebar:
    st.header("⚙️ Preferences")
    experience = st.selectbox(
        "Current experience",
        ["Student/Entry-level", "Junior (1–2 yrs)", "Mid (3–5 yrs)", "Senior (6+ yrs)"],
        index=0,
    )
    industry = st.text_input("Target industry/domain", placeholder="e.g., FinTech, HealthTech, E-commerce")
    hours = st.slider("Hours per week available", min_value=3, max_value=40, value=8, step=1)
    learning_style = st.selectbox("Learning style", ["Hands-on projects", "Reading + notes", "Videos + guided", "Mixed"])
    skills_gap = st.text_area("Known skill gaps", placeholder="e.g., SQL joins, system design, statistics basics")
    location = st.text_input("Location", value="India")

    st.divider()
    st.caption("Tip: keep your API key in env vars; avoid hardcoding it in code.")

# ----------------------------
# Main layout
# ----------------------------
left, right = st.columns([0.55, 0.45])

with left:
    st.title("🎯 Job Learning Path Recommendation")
    st.subheader("Get a tailored learning roadmap & career guidance")

    role = st.text_input("Target job role", placeholder="e.g., Data Analyst, MLOps Engineer, Frontend Developer")
    generate_clicked = st.button("Generate Learning Path", type="primary")

    if generate_clicked:
        if not role.strip():
            st.warning("Please enter a job role.")
        else:
            user_msg = f"Create a learning path for: {role}"
            st.session_state.messages.append({
                "role": "user", "content": user_msg, "ts": datetime.utcnow().isoformat()
            })

            with st.spinner("Thinking…"):
                try:
                    prompt = build_prompt(role, experience, industry, hours, learning_style, skills_gap, location)
                    ai_text = demo.generate_response(prompt)
                except Exception as e:
                    ai_text = f"There was an error generating the plan: {e}"

            st.session_state.messages.append({
                "role": "assistant", "content": ai_text, "ts": datetime.utcnow().isoformat()
            })

with right:
    st.subheader("Conversation")
    if not st.session_state.messages:
        st.info("Your conversation will appear here. Generate a plan to get started.")
    for m in st.session_state.messages:
        if m["role"] == "user":
            st.markdown(f"**🧑‍💼 You:** {m['content']}")
        else:
            st.markdown(m["content"], help=m.get("ts"))

# ----------------------------
# Optional: download the latest plan
# ----------------------------
if st.session_state.messages:
    # find last assistant message
    last_assistant = next((msg for msg in reversed(st.session_state.messages) if msg["role"] == "assistant"), None)
    if last_assistant:
        st.download_button(
            label="⬇️ Download Plan (Markdown)",
            data=last_assistant["content"],
            file_name=f"{(role or 'learning-path').replace(' ', '-').lower()}-plan.md",
            mime="text/markdown",
        )
