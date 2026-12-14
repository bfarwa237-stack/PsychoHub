import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import date, datetime

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

def load_csv(filename, columns):
    path = DATA_DIR / filename
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            return pd.DataFrame(columns=columns)
    return pd.DataFrame(columns=columns)

def save_row(filename, row, columns):
    df = load_csv(filename, columns)
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(DATA_DIR / filename, index=False)
    return df

st.set_page_config(page_title="PsychoHub", page_icon="🧠", layout="wide")
st.title("🧠 PsychoHub")
st.caption("A Psychology Student Assistant | Learning, reflection and student wellbeing")

st.sidebar.title("PsychoHub Menu")
page = st.sidebar.radio("Choose a module", [
    "Home", "Mental Wellness Tracker", "Psychology Learning Centre",
    "Clinical Psychology Assistant", "Student Productivity Tracker",
    "Cyberpsychology & Digital Behaviour"
])

if page == "Home":
    st.subheader("Welcome to PsychoHub!")
    st.write("A beginner-friendly psychology application made with Python and Streamlit.")
    cols = st.columns(2)
    modules = [
        ("🌱 Mental Wellness Tracker", "Record mood, stress, sleep and personal reflections."),
        ("📚 Psychology Learning Centre", "Revise psychology concepts and test your knowledge."),
        ("🗂️ Clinical Psychology Assistant", "Practise organising fictional case information."),
        ("⏱️ Student Productivity Tracker", "Track study hours, focus and procrastination."),
        ("🔐 Cyberpsychology", "Explore digital habits and phishing awareness.")
    ]
    for i, (heading, desc) in enumerate(modules):
        with cols[i % 2]:
            st.info(f"**{heading}**\n\n{desc}")
    st.warning("Educational project only. It does not diagnose, assess, or treat mental health conditions.")

elif page == "Mental Wellness Tracker":
    st.subheader("🌱 Mental Wellness Tracker")
    st.write("Use this page for personal reflection. Your entries are saved locally in the project's data folder.")
    with st.form("wellness_form"):
        entry_date = st.date_input("Date", value=date.today())
        mood = st.select_slider("How is your mood today?", options=["Very low", "Low", "Okay", "Good", "Very good"])
        stress = st.slider("Stress level (0 = none, 10 = very high)", 0, 10, 5)
        sleep = st.number_input("Hours of sleep", min_value=0.0, max_value=24.0, value=7.0, step=0.5)
        reflection = st.text_area("Short reflection (optional)")
        submitted = st.form_submit_button("Save my entry")
    if submitted:
        row = {"date": str(entry_date), "mood": mood, "stress": stress, "sleep_hours": sleep, "reflection": reflection}
        df = save_row("wellness.csv", row, list(row.keys()))
        st.success("Your entry has been saved on this computer.")
    history = load_csv("wellness.csv", ["date", "mood", "stress", "sleep_hours", "reflection"])
    if not history.empty:
        st.markdown("#### Your saved history")
        st.dataframe(history.tail(20), use_container_width=True)
        chart_df = history.copy()
        chart_df["stress"] = pd.to_numeric(chart_df["stress"], errors="coerce")
        chart_df["sleep_hours"] = pd.to_numeric(chart_df["sleep_hours"], errors="coerce")
        chart_df["date"] = pd.to_datetime(chart_df["date"], errors="coerce")
        chart_df = chart_df.dropna(subset=["date"])
        if not chart_df.empty:
            st.markdown("#### Stress and sleep trends")
            fig, ax = plt.subplots()
            ax.plot(chart_df["date"], chart_df["stress"], marker="o", label="Stress")
            ax.plot(chart_df["date"], chart_df["sleep_hours"], marker="o", label="Sleep hours")
            ax.set_ylabel("Value")
            ax.legend()
            ax.tick_params(axis="x", rotation=30)
            st.pyplot(fig)

elif page == "Psychology Learning Centre":
    st.subheader("📚 Psychology Learning Centre")
    topic = st.selectbox("Choose a topic", [
        "Classical Conditioning", "Operant Conditioning", "Social Learning Theory",
        "Cognitive Psychology", "Humanistic Psychology", "Self-Determination Theory",
        "Cyberpsychology"
    ])
    explanations = {
        "Classical Conditioning": "Learning through association between two stimuli. Pavlov's experiment with dogs is a common example.",
        "Operant Conditioning": "Learning through consequences. Reinforcement increases behaviour, while punishment aims to reduce behaviour.",
        "Social Learning Theory": "Albert Bandura explained that people can learn by observing and modelling others.",
        "Cognitive Psychology": "Studies mental processes such as attention, memory, perception, language and decision-making.",
        "Humanistic Psychology": "Emphasises personal growth, free will, meaning and human potential.",
        "Self-Determination Theory": "Highlights three psychological needs: autonomy, competence and relatedness.",
        "Cyberpsychology": "Studies how people think, feel and behave in digital environments and how technology affects them."
    }
    st.info(explanations[topic])
    st.markdown("#### Quick knowledge quiz")
    questions = [
        ("Who is strongly associated with observational learning?", ["Ivan Pavlov", "Albert Bandura", "B. F. Skinner"], "Albert Bandura"),
        ("Which process increases the likelihood of a behaviour?", ["Reinforcement", "Extinction", "Forgetting"], "Reinforcement"),
        ("Which are the three needs in Self-Determination Theory?", ["Sleep, food, safety", "Autonomy, competence, relatedness", "Memory, attention, perception"], "Autonomy, competence, relatedness")
    ]
    score = 0
    answers = []
    for i, (q, opts, correct) in enumerate(questions):
        ans = st.radio(q, opts, key=f"quiz_{i}")
        answers.append(ans)
    if st.button("Check my answers"):
        score = sum(a == q[2] for a, q in zip(answers, questions))
        st.success(f"You scored {score} out of {len(questions)}.")
        st.write("Review the explanations above and try again.")

elif page == "Clinical Psychology Assistant":
    st.subheader("🗂️ Clinical Psychology Assistant")
    st.warning("For learning and practice only. Use fictional or fully de-identified cases. Do not enter names, phone numbers, addresses, or confidential client records.")
    st.write("This template helps psychology students organise information. It does not provide a diagnosis.")
    with st.form("case_form"):
        case_code = st.text_input("Fictional case code (e.g., Case A)")
        age = st.number_input("Age", min_value=0, max_value=100, value=18)
        presenting = st.text_area("Presenting concerns (in your own words)")
        history = st.text_area("Relevant history")
        observations = st.text_area("Behavioural observations")
        strengths = st.text_area("Strengths and protective factors")
        submitted = st.form_submit_button("Generate educational case summary")
    if submitted:
        st.markdown("#### Case summary")
        st.write(f"**Case code:** {case_code or 'Not provided'}")
        st.write(f"**Age:** {age}")
        st.write("**Presenting concerns:**", presenting or "Not provided")
        st.write("**Relevant history:**", history or "Not provided")
        st.write("**Behavioural observations:**", observations or "Not provided")
        st.write("**Strengths/protective factors:**", strengths or "Not provided")
        st.info("A qualified supervisor should review clinical interpretations. No diagnosis has been generated.")

elif page == "Student Productivity Tracker":
    st.subheader("⏱️ Student Productivity Tracker")
    with st.form("productivity_form"):
        study_date = st.date_input("Study date", value=date.today())
        subject = st.text_input("Subject or course")
        hours = st.number_input("Study hours", min_value=0.0, max_value=24.0, value=1.0, step=0.5)
        focus = st.slider("Concentration (1 = very low, 10 = very high)", 1, 10, 5)
        procrastination = st.selectbox("How much did you procrastinate?", ["Not at all", "A little", "Moderately", "A lot"])
        sleep = st.number_input("Sleep last night (hours)", min_value=0.0, max_value=24.0, value=7.0, step=0.5)
        submitted = st.form_submit_button("Save study record")
    if submitted:
        row = {"date": str(study_date), "subject": subject, "study_hours": hours, "focus": focus,
               "procrastination": procrastination, "sleep_hours": sleep}
        save_row("productivity.csv", row, list(row.keys()))
        st.success("Study record saved.")
    df = load_csv("productivity.csv", ["date", "subject", "study_hours", "focus", "procrastination", "sleep_hours"])
    if not df.empty:
        st.dataframe(df.tail(20), use_container_width=True)
        df["study_hours"] = pd.to_numeric(df["study_hours"], errors="coerce")
        st.metric("Total recorded study hours", f"{df['study_hours'].sum():.1f}")
        by_subject = df.groupby("subject", dropna=False)["study_hours"].sum()
        if not by_subject.empty:
            st.bar_chart(by_subject)

elif page == "Cyberpsychology & Digital Behaviour":
    st.subheader("🔐 Cyberpsychology & Digital Behaviour")
    st.write("Reflect on your digital habits and learn about common online risks.")
    with st.form("digital_form"):
        record_date = st.date_input("Date", value=date.today())
        screen_time = st.number_input("Daily screen time (hours)", min_value=0.0, max_value=24.0, value=4.0, step=0.5)
        social_media = st.number_input("Social media time (hours)", min_value=0.0, max_value=24.0, value=2.0, step=0.5)
        online_mood = st.selectbox("How does social media usually affect your mood?", ["Mostly positively", "No major effect", "Mixed", "Mostly negatively"])
        submitted = st.form_submit_button("Save digital habits")
    if submitted:
        row = {"date": str(record_date), "screen_time": screen_time, "social_media_hours": social_media, "mood_effect": online_mood}
        save_row("digital_habits.csv", row, list(row.keys()))
        st.success("Digital habits saved locally.")
    st.markdown("#### Phishing awareness mini-quiz")
    st.write("You receive an unexpected email saying your account will be closed unless you click a link immediately. What is the safest action?")
    choice = st.radio("Choose one answer", [
        "Click quickly to avoid losing access",
        "Reply with your password",
        "Do not click; verify through the official website or support channel"
    ])
    if st.button("Check phishing answer"):
        if choice.startswith("Do not click"):
            st.success("Correct. Urgency and unexpected links can be warning signs. Verify independently.")
        else:
            st.error("Not quite. Avoid clicking unexpected links or sharing passwords. Verify using an official channel.")
    digital_df = load_csv("digital_habits.csv", ["date", "screen_time", "social_media_hours", "mood_effect"])
    if not digital_df.empty:
        st.markdown("#### Saved digital habit records")
        st.dataframe(digital_df.tail(20), use_container_width=True)

st.sidebar.divider()
st.sidebar.caption("PsychoHub • Student learning project")
