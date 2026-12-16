# PsychoHub – Psychology Student Assistant

## Included
- Five student-focused modules: Mental Wellness, Psychology Learning, Clinical Assistant, Student Productivity, and Cyberpsychology.
- 900 practice MCQ items across nine subject areas. Each question includes four options, a correct answer, an explanation, a topic and a difficulty level. Several questions reinforce the same core concept using different question stems.
- Guided wellbeing activities: slow breathing, 5-4-3-2-1 grounding, thought checking, small-step activity planning, gratitude reflection and study-break reset.
- Clinical educational template with presenting concerns, history, behavioural observations, MSE and 4Ps.
- Quiz history, tracker charts, CSV downloads and an in-app feedback form.
- Optional external Google Form link through the `GOOGLE_FORM_URL` environment variable.

## Run on Windows
1. Extract the ZIP file.
2. Open the `PsychoHub_Enhanced` folder.
3. Double-click `run_psychohub.bat`, or open PowerShell in this folder.
4. Run `python -m pip install -r requirements.txt` once.
5. Run `python -m streamlit run app.py`.

## Edit the question bank
Open `question_bank.csv` in Excel or a text editor. Add rows using the same column headings. Keep `answer` as A, B, C or D and ensure `correct_answer` exactly matches one option.

## Google Forms
Create a Google Form, copy its responder link, then set an environment variable named `GOOGLE_FORM_URL` to that link before launching Streamlit. The app also includes its own feedback form. A Google Form is not automatically created or connected by this package because the owner's form URL and permissions are required. Google Forms feedback does not count every app visitor.

## Deploy/update on Streamlit Community Cloud
Upload or commit `app.py`, `question_bank.csv`, `requirements.txt` and `README.md` to the same GitHub repository and branch used by your Streamlit app. Streamlit Cloud will rebuild after the commit. Keep the files in the repository root.

## Privacy and limitations
This is an educational student project, not a clinically validated product. It does not diagnose or replace professional care. Use fictional or properly de-identified case material only. The CSV files are not encrypted. Streamlit Cloud local storage may not persist and is not a secure multi-user database. Do not collect sensitive health or client data.
