from flask import Flask, render_template, request, jsonify, session, send_file
from flask_session import Session
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os
import re

# Load API key
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

llm = ChatOpenAI(model="gpt-4o", temperature=0.7)

hr_agent = Agent(
    role='HR Interviewer',
    goal='Ask general behavioral interview questions',
    backstory="You're a friendly HR manager assessing soft skills.",
    verbose=True,
    allow_delegation=False,
    llm=llm
)

tech_agent = Agent(
    role='Technical Interviewer',
    goal='Ask technical questions related to the job role',
    backstory="You're a tech interviewer testing job-specific knowledge.",
    verbose=True,
    allow_delegation=False,
    llm=llm
)

feedback_agent = Agent(
    role='Feedback Evaluator',
    goal='Give instant feedback to candidate answers',
    backstory="You're an AI assistant who evaluates answers to interview questions.",
    verbose=True,
    allow_delegation=False,
    llm=llm
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start():
    data = request.get_json()
    session['name'] = data['name']
    session['role'] = data['role']
    session['question_number'] = 1
    session['state'] = 'waiting_for_ready'
    session['transcript'] = []
    return jsonify({"reply": f"Hi {session['name']}! Let's start your interview for '{session['role']}'. Are you ready?"})

@app.route('/reply', methods=['POST'])
def reply():
    user_message = request.get_json()['message'].strip().lower()
    state = session.get('state', 'welcome')

    if user_message == "stop":
        session['state'] = 'done'
        return jsonify({
            "reply": "🚪 Interview ended. Thank you and good luck!",
            "showDownload": True
        })

    if state == 'waiting_for_ready':
        if user_message in ["yes", "ok", "okay", "y"]:
            session['state'] = 'questioning'
            question_text = ask_question()
            return jsonify({"reply": f"❓ Question {session['question_number']}: {question_text}"})
        else:
            return jsonify({"reply": "👉 Please type 'yes' when you're ready to begin the interview."})

    if state == 'waiting_for_ok':
        if user_message in ["ok", "okay", "yes", "y", "next", "done"]:
            session['state'] = 'questioning'
            question_text = ask_question()
            return jsonify({"reply": f"❓ Question {session['question_number']}: {question_text}"})
        else:
            return jsonify({"reply": "👉 Please type 'ok' when you're ready for the next question."})

    if state == 'questioning':
        answer = user_message
        qn = session.get('question_number', 1)
        question_text = session.get('last_question', f"Question {qn}")

        feedback_task = Task(
            description=f"Evaluate this answer: {answer}",
            agent=feedback_agent,
            expected_output="Constructive feedback on the provided answer."
        )
        feedback_crew = Crew(agents=[feedback_agent], tasks=[feedback_task])
        raw_feedback = feedback_crew.kickoff()
        raw_feedback = raw_feedback.output if hasattr(raw_feedback, "output") else str(raw_feedback)

        matches = re.findall(r'\*\*([^*]+)\*\*:(.*?)(?=\*\*|$)', raw_feedback)
        formatted_feedback = "<br>".join([
            f"{i+1}. {key.strip()}: {value.strip()}"
            for i, (key, value) in enumerate(matches)
        ]) if matches else raw_feedback

        session['transcript'].append({
            "question": question_text,
            "answer": answer,
            "feedback": raw_feedback
        })

        if qn >= 10:
            session['state'] = 'done'
            return jsonify({
                "reply": f"✅ Feedback:<br>{formatted_feedback}<br><br>🎉 That's all! Thank you, {session['name']}!",
                "showDownload": True
            })

        session['state'] = 'waiting_for_ok'
        session['question_number'] += 1
        return jsonify({
            "reply": f"✅ Feedback:<br>{formatted_feedback}<br><br>👉 Type 'ok' when you're ready for the next question."
        })

    if state == 'done':
        return jsonify({"reply": "✅ Interview already finished. Refresh to start again.", "showDownload": True})

    return jsonify({"reply": "⚠️ Something went wrong. Please refresh."})

@app.route('/download')
def download():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    flowables = []

    flowables.append(Paragraph(f"Interview Summary for {session['name']} ({session['role']})", styles['Title']))
    flowables.append(Spacer(1, 12))

    for i, item in enumerate(session.get('transcript', []), 1):
        flowables.append(Paragraph(f"❓ Question {i}: {item['question']}", styles['Heading3']))
        flowables.append(Paragraph(f"💬 Answer: {item['answer']}", styles['Normal']))
        flowables.append(Paragraph(f"✅ Feedback: {item['feedback']}", styles['Normal']))
        flowables.append(Spacer(1, 12))

    flowables.append(Paragraph("🙏 Thank you for participating in the interview!", styles['Italic']))
    doc.build(flowables)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="interview_summary.pdf", mimetype='application/pdf')

def ask_question():
    role = session.get('role', 'Professional')
    qn = session.get('question_number', 1)
    agent = hr_agent if qn % 2 == 1 else tech_agent

    task = Task(
        description=f"Ask a {role}-related interview question number {qn}.",
        agent=agent,
        expected_output="A single interview question"
    )
    crew = Crew(agents=[agent], tasks=[task])
    question = crew.kickoff()
    question = question.output if hasattr(question, "output") else str(question)
    session['last_question'] = question
    return question

if __name__ == '__main__':
    app.run(debug=True)

