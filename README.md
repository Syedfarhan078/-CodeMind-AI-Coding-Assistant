⌬# ⌬ CODE MIND – AI Coding Assistant Chatbot

CODE MIND is an AI-powered coding assistant chatbot built using **Python**, **Streamlit**, and the **Groq API**. It helps developers and students solve programming-related problems, debug code, understand concepts, and receive AI-powered coding assistance through an interactive web interface.

---

<img width="1853" height="922" alt="image" src="https://github.com/user-attachments/assets/de067f50-08be-4d12-9f84-a2ff28b89ff8" />

<img width="1751" height="616" alt="image" src="https://github.com/user-attachments/assets/ae0a1ee8-7b56-42fe-aad8-2488f6683cbd" />

<img width="1840" height="912" alt="image" src="https://github.com/user-attachments/assets/334dd0e7-4224-41b2-8119-eb59266b1540" />


## 🚀 Features

- 🤖 AI-powered coding assistant
- 💡 Explains programming concepts
- 🐞 Helps identify and fix code bugs
- 📝 Generates code snippets
- 🔍 Reviews and optimizes code
- 💬 Interactive chat interface
- 📜 Chat history support
- ⚡ Fast responses powered by Groq LLMs
- 🎨 Clean and user-friendly Streamlit UI

---

## 🛠️ Tech Stack

- Python
- Streamlit
- Groq API
- python-dotenv
- JSON

---

## 📂 Project Structure

```
CODE-MIND/
│
├── app.py                 # Main Streamlit application
├── .env.example           # Example environment variables
├── .gitignore             # Ignored files
├── requirements.txt       # Python dependencies
├── chat_history.json      # Stores chat history
└── README.md              # Project documentation
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/CODE-MIND.git
```

```bash
cd CODE-MIND
```

---

### 2. Create a virtual environment

Windows

```bash
python -m venv venv
venv\Scripts\activate
```

Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure the API Key

Create a `.env` file in the project root.

```
GROQ_API_KEY=your_groq_api_key_here
```

---

### 5. Run the application

```bash
streamlit run app.py
```

---

## 📸 Application Preview

The chatbot provides an interactive interface where users can:

- Ask coding-related questions
- Debug errors
- Generate code
- Learn programming concepts
- Receive AI-generated explanations

---

## 🎯 Use Cases

- Programming assistance
- Bug fixing
- Code explanation
- Learning algorithms
- Interview preparation
- Debugging support
- Code optimization

---

## 🔒 Environment Variables

The project uses environment variables for security.

Required variable:

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Your Groq API Key |

Never upload your actual `.env` file to GitHub.

---

## 📦 Dependencies

- streamlit
- groq
- python-dotenv

Install all dependencies using:

```bash
pip install -r requirements.txt
```

---

## 👨‍💻 Author

**Syed Farhan**

B.Tech – Artificial Intelligence & Machine Learning

---

## 📄 License

This project is intended for educational and learning purposes.

---

## ⭐ Future Enhancements

- Multiple AI model support
- Voice-based interaction
- Code execution inside chatbot
- Dark/Light theme toggle
- File upload for code review
- Chat export feature
- Conversation memory
- Syntax highlighting
- Multi-language programming support

---

## 🙌 Acknowledgements

- Streamlit
- Groq
- Python
