import streamlit as st
from groq import Groq
import sqlite3
from datetime import datetime

# Configure Groq
api_key = st.secrets["GROQ_API_KEY"]
client = Groq(api_key)


# Database setup
def init_db():
    conn = sqlite3.connect('cases.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS cases
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  date TEXT,
                  age INTEGER,
                  gender TEXT,
                  complaints TEXT,
                  duration TEXT,
                  history TEXT,
                  analysis TEXT)''')
    conn.commit()
    conn.close()


def save_case(age, gender, complaints, duration, history, analysis):
    conn = sqlite3.connect('cases.db')
    c = conn.cursor()
    c.execute('''INSERT INTO cases 
                 (date, age, gender, complaints, duration, history, analysis)
                 VALUES (?, ?, ?, ?, ?, ?, ?)''',
              (datetime.now().strftime("%Y-%m-%d %H:%M"),
               age, gender, complaints, duration, history, analysis))
    conn.commit()
    conn.close()


def get_all_cases():
    conn = sqlite3.connect('cases.db')
    c = conn.cursor()
    c.execute('SELECT * FROM cases ORDER BY id DESC')
    cases = c.fetchall()
    conn.close()
    return cases


def analyze_symptoms(age, gender, complaints, duration, history):
    prompt = f"""
    You are an experienced clinical decision support assistant helping 
    doctors and medical students think through differential diagnoses.

    Patient Details:
    - Age: {age} years
    - Gender: {gender}
    - Chief Complaints: {complaints}
    - Duration: {duration}
    - Relevant History: {history}

    Provide a structured clinical analysis in this exact format:

    🔍 DIFFERENTIAL DIAGNOSES:
    List top 3-5 probable diagnoses with likelihood (High/Medium/Low)
    For each explain why it fits this presentation

    🧪 INVESTIGATIONS TO ORDER:
    List relevant investigations in order of priority
    Separate into: Immediate, Routine, If needed

    🚨 RED FLAG SYMPTOMS TO WATCH:
    List specific red flags for this presentation

    ⚡ URGENCY ASSESSMENT:
    Emergency / Urgent / Routine — with brief reason

    📋 CLINICAL PEARLS:
    One or two important points about this presentation

    ⚠️ DISCLAIMER:
    End with: This is a decision support tool only. 
    Clinical judgment of the treating physician is final.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500
    )
    return response.choices[0].message.content


# Initialize database
init_db()

# Page setup
st.set_page_config(
    page_title="Clinical Decision Support",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Clinical Decision Support Tool")
st.write("Enter patient details for differential diagnosis assistance")
st.warning("⚠️ For educational purposes only. Clinical judgment of treating physician is final.")

# Two column layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Patient Details")
    age = st.number_input("Patient Age", min_value=0, max_value=120, value=30)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    complaints = st.text_area(
        "Chief Complaints",
        placeholder="e.g. Fever, headache, neck stiffness for 3 days",
        height=100
    )
    duration = st.text_input(
        "Duration of Symptoms",
        placeholder="e.g. 3 days, 2 weeks, 6 months"
    )
    history = st.text_area(
        "Relevant History",
        placeholder="e.g. Diabetic, hypertensive, recent travel, medications",
        height=100
    )

    analyze_button = st.button("🔍 Analyze", use_container_width=True)

with col2:
    st.subheader("Clinical Analysis")
    if analyze_button:
        if complaints:
            with st.spinner("Analyzing symptoms..."):
                result = analyze_symptoms(
                    age, gender, complaints, duration, history
                )
                st.markdown(result)
                save_case(
                    age, gender, complaints,
                    duration, history, result
                )
                st.success("Case saved to database")
        else:
            st.error("Please enter chief complaints")

# Previous cases section
st.divider()
st.subheader("📁 Previous Cases")

if st.button("View Saved Cases"):
    cases = get_all_cases()
    if cases:
        for case in cases:
            with st.expander(
                    f"Case {case[0]} | {case[1]} | "
                    f"Age: {case[2]} | {case[3]}"
            ):
                st.write(f"**Complaints:** {case[4]}")
                st.write(f"**Duration:** {case[5]}")
                st.write(f"**History:** {case[6]}")
                st.markdown(case[7])
    else:
        st.info("No cases saved yet")
