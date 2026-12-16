import os, json, random, textwrap
from datetime import date, datetime
from pathlib import Path
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
QUESTION_FILE = APP_DIR / "question_bank.csv"
GOOGLE_FORM_URL = os.getenv("GOOGLE_FORM_URL", "").strip()

st.set_page_config(page_title="PsychoHub", page_icon="🧠", layout="wide")
st.markdown("""<style>
.main {background:#fbfcfe;} [data-testid="stSidebar"] {background:#eef5f4;}
h1,h2,h3 {color:#236b63;} div.stButton>button {border-radius:9px;}
</style>""", unsafe_allow_html=True)

FILES = {
    "mood": DATA_DIR / "mood_logs.csv",
    "productivity": DATA_DIR / "productivity_logs.csv",
    "cyber": DATA_DIR / "cyber_logs.csv",
    "quiz": DATA_DIR / "quiz_history.csv",
    "feedback": DATA_DIR / "feedback.csv",
}

def load_data(key, columns):
    path=FILES[key]
    if path.exists():
        try:
            df=pd.read_csv(path)
            for c in columns:
                if c not in df.columns: df[c]=""
            return df[columns]
        except Exception: pass
    return pd.DataFrame(columns=columns)

def save_row(key,row,columns):
    df=load_data(key,columns)
    df=pd.concat([df,pd.DataFrame([row])],ignore_index=True)
    df.to_csv(FILES[key],index=False)

def chart(df,x,y,title,ylabel):
    if df.empty:
        st.info("No records yet. Add an entry to see your chart."); return
    fig,ax=plt.subplots(); ax.plot(df[x],df[y],marker="o")
    ax.set_title(title); ax.set_xlabel(x.replace("_"," ").title()); ax.set_ylabel(ylabel)
    ax.tick_params(axis="x",rotation=35); fig.tight_layout(); st.pyplot(fig); plt.close(fig)

def read_questions():
    if not QUESTION_FILE.exists(): return pd.DataFrame()
    df=pd.read_csv(QUESTION_FILE).fillna("")
    return df

st.sidebar.title("🧠 PsychoHub")
st.sidebar.caption("Psychology Student Assistant")
pages=["Dashboard","Mental Wellness","Psychology Learning","Clinical Assistant","Student Productivity","Cyberpsychology","Feedback & About"]
page=st.sidebar.radio("Navigate",pages)
st.title("PsychoHub")
st.caption("An integrated learning and self-monitoring space for psychology students.")

if page=="Dashboard":
    st.subheader("Welcome to your psychology learning space")
    q=read_questions()
    m=load_data("mood",["date","mood","stress","sleep_hours","reflection"])
    p=load_data("productivity",["date","study_hours","concentration","procrastination"])
    c=load_data("cyber",["date","screen_hours","phishing_score"])
    a,b,d,e=st.columns(4)
    a.metric("Practice MCQs",len(q) if not q.empty else 0); b.metric("Mood check-ins",len(m)); d.metric("Study records",len(p)); e.metric("Cyber records",len(c))
    st.info("Choose a module from the left menu. Your practice and tracker records are saved in the app's data folder on the server/device running it.")
    st.markdown("**Available modules**\n\n- Mental Wellness: mood, stress, sleep and guided self-help activities.\n- Psychology Learning: 900 practice MCQs across nine subjects.\n- Clinical Assistant: educational case formulation templates.\n- Student Productivity: study and concentration tracking.\n- Cyberpsychology: digital habits and phishing awareness.")
    st.warning("Privacy note: do not enter identifiable client information or sensitive personal health information. The basic CSV storage in this educational project is not encrypted.")

elif page=="Mental Wellness":
    st.header("🌿 Mental Wellness Tracker")
    st.write("A brief self-monitoring tool. It is for reflection and general wellbeing, not diagnosis or treatment.")
    with st.form("mood_form"):
        d=st.date_input("Date",date.today()); mood=st.selectbox("How are you feeling?",["Happy","Calm","Okay","Sad","Anxious","Angry","Tired","Overwhelmed"])
        stress=st.slider("Stress level (1 = very low, 10 = very high)",1,10,5)
        sleep=st.number_input("Sleep last night (hours)",0.0,24.0,7.0,0.5)
        reflection=st.text_area("Optional reflection: What may have influenced your mood?")
        submitted=st.form_submit_button("Save mood entry")
        if submitted:
            save_row("mood",{"date":str(d),"mood":mood,"stress":stress,"sleep_hours":sleep,"reflection":reflection},["date","mood","stress","sleep_hours","reflection"])
            st.success("Mood entry saved.")
    st.subheader("Guided self-help activities")
    activity=st.selectbox("Choose an activity",["Slow breathing","5-4-3-2-1 grounding","Thought check","Small-step activity planning","Gratitude reflection","Study break reset"])
    activities={
    "Slow breathing":["Sit comfortably and relax your shoulders.","Breathe in gently for 4 counts.","Breathe out slowly for 6 counts.","Repeat for 1–2 minutes. Stop if you feel dizzy or uncomfortable."],
    "5-4-3-2-1 grounding":["Name 5 things you can see.","Notice 4 things you can feel.","Identify 3 things you can hear.","Notice 2 things you can smell and 1 thing you can taste, if possible.","Return attention to the room and your next manageable step."],
    "Thought check":["Write down the situation.","Name the thought that appeared.","Identify the feeling and its intensity.","Ask: what evidence supports this thought, and what evidence may not support it?","Write a more balanced thought. This is reflection, not a requirement to force positive thinking."],
    "Small-step activity planning":["Choose one task that matters to you.","Break it into a step that takes 5–10 minutes.","Decide when and where you will do it.","Afterwards, notice how you feel and what helped."],
    "Gratitude reflection":["Write one small thing you appreciated today.","Describe why it mattered to you.","If nothing comes to mind, write one thing you managed to get through today."],
    "Study break reset":["Pause your screen and stand up if comfortable.","Stretch gently or walk for two minutes.","Drink some water.","Choose the single next study task and restart with a short focus period."]}
    with st.container(border=True):
        for i,step in enumerate(activities[activity],1): st.write(f"**{i}.** {step}")
    st.caption("If an activity increases distress, stop and choose something else. For persistent or severe distress, seek support from a qualified mental health professional or trusted local service.")
    df=load_data("mood",["date","mood","stress","sleep_hours","reflection"])
    if not df.empty:
        st.subheader("Your mood history"); st.dataframe(df,use_container_width=True)
        chart(df,"date","stress","Stress over time","Stress (1–10)")
        st.download_button("Download mood records (CSV)",df.to_csv(index=False),"mood_logs.csv","text/csv")

elif page=="Psychology Learning":
    st.header("📚 Psychology Learning Centre")
    df=read_questions()
    if df.empty: st.error("Question bank not found. Keep question_bank.csv in the same folder as app.py.")
    else:
        st.success(f"{len(df)} practice questions available across {df['subject'].nunique()} subject areas.")
        subjects=sorted(df.subject.unique().tolist())
        subject=st.selectbox("Subject",["All subjects"]+subjects)
        levels=st.multiselect("Difficulty",["Easy","Medium","Advanced"],default=["Easy","Medium","Advanced"])
        count=st.select_slider("Questions in this practice set",options=[5,10,15,20,25,30,40,50],value=10)
        if st.button("Generate new practice set"):
            pool=df.copy()
            if subject!="All subjects": pool=pool[pool.subject==subject]
            if levels: pool=pool[pool.difficulty.isin(levels)]
            if pool.empty: st.warning("No questions match these filters.")
            else:
                chosen=pool.sample(n=min(count,len(pool)),random_state=random.randint(1,999999)).to_dict("records")
                st.session_state.quiz_items=chosen; st.session_state.quiz_submitted=False
        if "quiz_items" in st.session_state:
            items=st.session_state.quiz_items
            with st.form("practice_quiz"):
                answers={}
                for i,item in enumerate(items):
                    st.markdown(f"**Q{i+1}. {item['question']}**")
                    opts=[item['option_a'],item['option_b'],item['option_c'],item['option_d']]
                    answers[str(item['id'])]=st.radio("Choose one answer",opts,key=f"answer_{item['id']}_{i}",index=None)
                    st.caption(f"{item['subject']} · {item['difficulty']}")
                submitted=st.form_submit_button("Submit answers")
            if submitted:
                score=0
                for i,item in enumerate(items):
                    selected=answers.get(str(item['id']))
                    correct=item['correct_answer']
                    is_correct=selected==correct
                    score+=int(is_correct)
                    st.write(("✅ Correct" if is_correct else f"❌ Correct answer: **{correct}**")+f" — {item['explanation']}")
                st.success(f"Your score: {score}/{len(items)} ({score/len(items)*100:.0f}%)")
                save_row("quiz",{"date_time":datetime.now().isoformat(timespec="minutes"),"subject":subject,"questions":len(items),"score":score,"percentage":round(score/len(items)*100,1)},["date_time","subject","questions","score","percentage"])
                st.session_state.quiz_submitted=True
        hist=load_data("quiz",["date_time","subject","questions","score","percentage"])
        if not hist.empty:
            st.subheader("Practice history"); st.dataframe(hist,use_container_width=True)
            st.download_button("Download quiz history",hist.to_csv(index=False),"quiz_history.csv","text/csv")

elif page=="Clinical Assistant":
    st.header("🗂️ Clinical Psychology Student Assistant")
    st.warning("Educational template only. Use fictional or properly de-identified information. Do not enter names, contact details, addresses or identifying details. This tool does not diagnose.")
    with st.form("case_form"):
        code=st.text_input("Fictional case code (e.g., CASE-001)"); age=st.number_input("Age",0,110,18)
        referral=st.text_area("Reason for referral"); presenting=st.text_area("Presenting complaints (client's reported concerns)")
        history=st.text_area("History of presenting concerns (onset, duration, frequency, context)")
        observations=st.text_area("Behavioural observations"); mse=st.text_area("MSE notes (appearance, behaviour, speech, mood, affect, thought, perception, cognition, insight)")
        strengths=st.text_area("Strengths and protective resources")
        pre=st.text_area("Predisposing factors"); precip=st.text_area("Precipitating factors"); perpet=st.text_area("Perpetuating factors"); protect=st.text_area("Protective factors")
        goals=st.text_area("Learning/support goals and possible next steps"); submitted=st.form_submit_button("Create case summary")
    if submitted:
        summary=f"""EDUCATIONAL CASE SUMMARY\nCase code: {code or 'Untitled'}\nAge: {age}\n\nREFERRAL\n{referral}\n\nPRESENTING COMPLAINTS\n{presenting}\n\nHISTORY\n{history}\n\nBEHAVIOURAL OBSERVATIONS\n{observations}\n\nMENTAL STATUS EXAMINATION\n{mse}\n\nSTRENGTHS\n{strengths}\n\n4Ps FORMULATION\nPredisposing: {pre}\nPrecipitating: {precip}\nPerpetuating: {perpet}\nProtective: {protect}\n\nLEARNING / SUPPORT GOALS\n{goals}\n\nEducational template only. Not a diagnosis or treatment plan."""
        st.download_button("Download case summary (.txt)",summary,f"{code or 'case'}_summary.txt","text/plain")
        st.success("Your educational case summary is ready to download.")
    st.subheader("Suggested session note structure")
    st.markdown("1. Session focus  2. Client-reported update  3. Activities discussed  4. Observations  5. Agreed next step  6. Supervisor feedback")

elif page=="Student Productivity":
    st.header("📅 Student Productivity Tracker")
    with st.form("productivity_form"):
        d=st.date_input("Date",date.today(),key="prod_date"); hours=st.number_input("Study hours",0.0,24.0,2.0,0.5)
        concentration=st.slider("Concentration (1–10)",1,10,6); procrastination=st.slider("Procrastination (1–10)",1,10,5)
        submitted=st.form_submit_button("Save productivity record")
        if submitted:
            save_row("productivity",{"date":str(d),"study_hours":hours,"concentration":concentration,"procrastination":procrastination},["date","study_hours","concentration","procrastination"])
            st.success("Productivity record saved.")
    df=load_data("productivity",["date","study_hours","concentration","procrastination"])
    if not df.empty:
        df["study_hours"]=pd.to_numeric(df.study_hours,errors="coerce"); df["concentration"]=pd.to_numeric(df.concentration,errors="coerce")
        a,b=st.columns(2); a.metric("Average study hours",f"{df.study_hours.mean():.1f}"); b.metric("Average concentration",f"{df.concentration.mean():.1f}/10")
        st.dataframe(df,use_container_width=True); chart(df,"date","study_hours","Study hours over time","Hours")
        st.download_button("Download productivity records",df.to_csv(index=False),"productivity_logs.csv","text/csv")

elif page=="Cyberpsychology":
    st.header("🔐 Cyberpsychology & Digital Behaviour")
    st.write("Reflect on digital habits and practise safer online behaviour.")
    with st.form("cyber_form"):
        d=st.date_input("Date",date.today(),key="cyber_date"); screen=st.number_input("Daily recreational screen time (hours)",0.0,24.0,3.0,0.5)
        q1=st.radio("An email says your account will close unless you click an unfamiliar link immediately. What is safest?",["Click quickly","Open the official website/app separately to verify","Forward it to friends"],index=1)
        q2=st.radio("A message asks you to share a one-time password (OTP). What should you do?",["Share it if sender looks familiar","Never share it; contact the service through official channels","Post it in a group"],index=1)
        q3=st.radio("A website asks for personal information that is not needed for the service. What should you do?",["Provide it to continue","Pause and check why it is needed and whether the site is genuine","Use the same password everywhere"],index=1)
        submitted=st.form_submit_button("Save digital wellbeing record")
        if submitted:
            score=sum([q1=="Open the official website/app separately to verify",q2=="Never share it; contact the service through official channels",q3=="Pause and check why it is needed and whether the site is genuine"])
            save_row("cyber",{"date":str(d),"screen_hours":screen,"phishing_score":score},["date","screen_hours","phishing_score"])
            st.success(f"Record saved. Safety awareness score: {score}/3")
    df=load_data("cyber",["date","screen_hours","phishing_score"])
    if not df.empty:
        st.dataframe(df,use_container_width=True); st.download_button("Download cyber records",df.to_csv(index=False),"cyber_logs.csv","text/csv")
    st.caption("This short quiz is educational and does not measure overall cybersecurity competence.")

elif page=="Feedback & About":
    st.header("💬 Feedback and About PsychoHub")
    with st.form("feedback_form"):
        rating=st.slider("How useful is PsychoHub?",1,5,4); module=st.selectbox("Which module did you use?",["Dashboard","Mental Wellness","Psychology Learning","Clinical Assistant","Student Productivity","Cyberpsychology"])
        comment=st.text_area("Suggestions or feedback (do not include personal or clinical information)")
        submitted=st.form_submit_button("Submit feedback")
        if submitted:
            save_row("feedback",{"date_time":datetime.now().isoformat(timespec="minutes"),"rating":rating,"module":module,"comment":comment},["date_time","rating","module","comment"])
            st.success("Thank you. Feedback saved in this app's data folder.")
    if GOOGLE_FORM_URL:
        st.markdown(f"[Open the external Google Form feedback link]({GOOGLE_FORM_URL})")
    else:
        st.info("To connect your own Google Form, add its public responder URL as GOOGLE_FORM_URL in the app's environment/secrets. A Google Form link has not been supplied, so no external form is connected yet.")
    st.subheader("Project overview")
    st.write("PsychoHub is a beginner-friendly Python and Streamlit project for psychology students. It demonstrates variables, functions, conditional logic, forms, CSV data handling, random sampling and charts.")
    st.subheader("Privacy and limitations")
    st.markdown("- Not a diagnostic or treatment tool.\n- Clinical templates are for supervised educational practice only.\n- Do not enter identifiable or confidential client data.\n- CSV files are not encrypted.\n- Basic app records are not a reliable visitor counter and may not persist on cloud hosting.\n- For multi-user analytics, secure storage, authentication and consent are required.")
    fb=load_data("feedback",["date_time","rating","module","comment"])
    if not fb.empty: st.download_button("Download feedback records",fb.to_csv(index=False),"feedback.csv","text/csv")

st.sidebar.divider(); st.sidebar.caption("PsychoHub | Educational project")
