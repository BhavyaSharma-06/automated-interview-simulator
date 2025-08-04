# Automated Interview Simulator

An AI-powered interview bot built using **Flask**, **CrewAI**, and **OpenAI**. It simulates an interactive interview experience with instant feedback on your answers.

---

## 🔥 Features

* Simulates HR and technical interviews based on the chosen role (e.g., Web Developer, Software Engineer, etc.)
* Asks 10 personalized questions (5 HR + 5 Technical alternately)
* Evaluates your answers instantly and provides professional feedback
* Automatically generates and offers a downloadable PDF summary of your interview
* Built with a clean ChatGPT-style UI (Purple-Black theme)

---

## 🚀 How to Run the Project (Step-by-Step)

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/automated-interview-simulator.git
cd automated-interview-simulator
```

### 2. Create Virtual Environment (only once)

```bash
python -m venv venv
```

### 3. Activate the Environment

* On **Windows**:

```bash
venv\Scripts\activate
```

* On **Mac/Linux**:

```bash
source venv/bin/activate
```

### 4. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 5. Add Your OpenAI API Key

Create a `.env` file and add:

```
OPENAI_API_KEY=your_openai_api_key_here
```

### 6. Run the Flask App

```bash
python app.py
```

Then visit: `http://127.0.0.1:5000/` in your browser

---

## 🧠 Tech Stack

* **Frontend**: HTML, CSS (Dark theme), JavaScript (vanilla)
* **Backend**: Python Flask
* **AI**: CrewAI Agents + OpenAI (GPT-4o)
* **PDF Generator**: ReportLab
* **Session Management**: Flask-Session

---

## 📄 Folder Structure

```
├── app.py                # Main Flask backend
├── templates/
│   └── index.html        # Frontend HTML
├── static/
│   ├── style.css         # CSS styling
│   └── script.js         # JS logic for chat
├── requirements.txt      # Python dependencies
├── .env                  # OpenAI API key (not pushed)
```

---

## 📥 PDF Summary

At the end of your interview, click the green button:
**"Download Interview Summary"**
You’ll get a well-formatted PDF with:

* Questions asked
* Your answers
* Feedback given by the AI

---

## 🙋‍♂️ Author

**Bhavya Sharma**
Made with 💜 using Flask + CrewAI + GPT-4o

---



