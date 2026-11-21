from flask import Flask, render_template_string, request,render_template, redirect, url_for, session, flash
from auth import create_table, register_user, verify_user
from config import EMBEDDING_MODEL, PINECONE_INDEX
from embeddings.sentence_transformer import SentenceEmbedding
from llms.groq_llama import GroqLLM
from pipeline import RAGPipeline
from retrievers.retriever import Retriever
from vectorstores.pinecone_store import PineconeStore
from study_hub import study_bp


app = Flask(__name__)
app.register_blueprint(study_bp)
app.secret_key = "askwise_secret_key_2026"
create_table()  # Create the users table if it doesn't exist

embedding = SentenceEmbedding(EMBEDDING_MODEL).get_model()
vectorstore = PineconeStore(PINECONE_INDEX, embedding).connect()
rag = RAGPipeline(Retriever(vectorstore), GroqLLM())

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Askwise AI</title>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #080d1b;
    color: #f5f7ff;
    min-height: 100vh;
}

.container {
    max-width: 1050px;
    margin: auto;
    padding: 30px 20px;
}

.header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 15px 20px;
    border: 1px solid #252e49;
    border-radius: 18px;
    background: #111a30;
}

.logo {
    font-size: 25px;
    font-weight: 800;
    color: #a78bfa;
}

.status {
    color: #4ade80;
    font-size: 13px;
}

.hero {
    text-align: center;
    margin: 95px 0 45px;
}

.hero h1 {
    font-size: clamp(32px, 6vw, 52px);
    margin-bottom: 12px;
}

.hero h1 span {
    background: linear-gradient(90deg, #a78bfa, #38bdf8);
    -webkit-background-clip: text;
    color: transparent;
}

.hero p {
    color: #9ba8c5;
    font-size: 16px;
}

.chat-box {
    max-width: 800px;
    margin: auto;
    background: #111a30;
    border: 1px solid #303b5b;
    border-radius: 20px;
    padding: 18px;
    box-shadow: 0 15px 50px #0007;
}

textarea {
    width: 100%;
    min-height: 100px;
    resize: vertical;
    background: transparent;
    border: none;
    outline: none;
    color: white;
    font-size: 17px;
    font-family: inherit;
}

textarea::placeholder {
    color: #7785a5;
}

.bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-top: 12px;
}

.hint {
    color: #8190ae;
    font-size: 12px;
}

button {
    border: none;
    border-radius: 12px;
    padding: 13px 25px;
    color: white;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    background: linear-gradient(100deg, #7c3aed, #2563eb);
}

button:hover {
    opacity: .9;
    transform: translateY(-1px);
}

.answer {
    max-width: 800px;
    margin: 30px auto;
    padding: 25px;
    border: 1px solid #344467;
    border-radius: 18px;
    background: #111a30;
}

.answer h3 {
    color: #a78bfa;
    margin-top: 0;
}

.answer-text {
    color: #e0e7ff;
    line-height: 1.8;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.footer {
    text-align: center;
    margin-top: 65px;
    color: #66738f;
    font-size: 12px;
}

@media(max-width:600px) {
    .hero { margin-top: 65px; }
    .bottom { align-items: flex-end; }
    .hint { max-width: 150px; }
}
</style>
</head>

<body>
<div class="container">

    <div class="header">
        <div class="logo">✦ Askwise AI</div>
        <div class="status">● AI Assistant Online</div>
    </div>

    <a href="/study-hub" style="
    color: white;
    text-decoration: none;
    background: #7c3aed;
    padding: 10px 18px;
    border-radius: 10px;
    font-weight: bold;
">
    📚 Study Hub
</a>

   <div class="hero">
    <p class="eyebrow">Your PDFs, understood</p>

    <h1>
        Answers from your
        <br>
        <span>PDF library.</span>
    </h1>

    <p>
        Ask questions about the PDFs indexed in your knowledge base.
    </p>

    <p class="sub-text">
        Answers are grounded in those documents, with page sources.
    </p>
</div>

    <form method="POST" id="askForm">
        <div class="chat-box">
            <textarea
                id="question"
                name="question"
                placeholder="Ask your question here..."
                required
            >{{ question or '' }}</textarea>

            <div class="bottom">
                <div class="hint">↵ Enter to ask · Shift + Enter for new line</div>
                <button type="submit" id="askButton">Askwise ↗</button>
            </div>
        </div>
    </form>

    {% if answer %}
    <div class="answer">
        <h3>✦ Askwise Answer</h3>
        <div class="answer-text">{{ answer }}</div>
    </div>
    {% endif %}

    <div class="footer">
        Powered by AI · Askwise Intelligent Knowledge Assistant
    </div>

</div>

<script>
const questionBox = 
document.getElementById("question");
const askForm = 
document.getElementById("askForm");

questionBox.addEventListener("keydown", 
function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();

        if (questionBox.value.trim().length > 0) {
            askForm.submit();
        }
    }
});
</script>

</body>
</html>
"""

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user = verify_user(email, password)

        if user:
            session["user_id"] = user[0]
            session["email"] = user[1]
            return redirect(url_for("home"))

        return "Invalid email or password. Please try again."

    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        if len(password) < 8:
            return "Password must contain at least 8 characters."

        success, message = register_user(email, password)

        if success:
            return redirect(url_for("login"))

        return message

    return """
    <h2>Askwise Sign Up</h2>
    <form method="POST">
        <input type="email" name="email" placeholder="Email" required>
        <input type="password" name="password" placeholder="Password (min 8 characters)" required>
        <button type="submit">Create Account</button>
    </form>
    """

@app.route("/", methods=["GET", "POST"])
def home():
    if "user_id" not in session:
        return redirect("/login")
    question = ""
    answer_text = ""

    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if question:
            response = rag.ask(question)
            answer_text = response if isinstance(response, str) else response.content

    return render_template_string(PAGE, question=question, answer=answer_text)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
print(app.url_map)
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=False)