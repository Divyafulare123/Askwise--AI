import os
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.utils import secure_filename
from loaders.pdf_loader import PDFLoader
from llms.groq_llama import GroqLLM

study_bp = Blueprint("study", __name__)

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(__file__), "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

llm = GroqLLM()


def user_folder():
    folder = os.path.join(
        UPLOAD_FOLDER, str(session["user_id"])
    )
    os.makedirs(folder, exist_ok=True)
    return folder


@study_bp.route("/study-hub")
def study_hub():
    if "user_id" not in session:
        return redirect(url_for("login"))

    folder = user_folder()
    files = sorted(os.listdir(folder))

    return render_template(
        "study_hub.html",
        files=files,
        result=None,
        selected_file=None
    )


@study_bp.route("/study-hub/upload", methods=["POST"])
def upload_pdf():
    if "user_id" not in session:
        return redirect(url_for("login"))

    file = request.files.get("pdf")

    if not file or not file.filename:
        flash("Please select a PDF file.")
        return redirect(url_for("study.study_hub"))

    if not file.filename.lower().endswith(".pdf"):
        flash("Only PDF files are allowed.")
        return redirect(url_for("study.study_hub"))

    filename = secure_filename(file.filename)

    if not filename:
        flash("Invalid file name.")
        return redirect(url_for("study.study_hub"))

    folder = user_folder()
    file.save(os.path.join(folder, filename))

    flash("PDF uploaded successfully!")
    return redirect(url_for("study.study_hub"))


@study_bp.route("/study-hub/generate", methods=["POST"])
def generate_study_content():
    if "user_id" not in session:
        return redirect(url_for("login"))

    filename = secure_filename(
        request.form.get("filename", "")
    )
    action = request.form.get("action", "")

    if action not in ["summary", "questions", "notes"]:
        flash("Invalid study action.")
        return redirect(url_for("study.study_hub"))

    folder = user_folder()
    file_path = os.path.join(folder, filename)

    if not filename or not os.path.isfile(file_path):
        flash("PDF not found. Please upload it again.")
        return redirect(url_for("study.study_hub"))

    try:
        documents = PDFLoader().load(file_path)

        pdf_text = "\n\n".join(
            f"[Page {i + 1}]\n{doc.page_content}"
            for i, doc in enumerate(documents)
        )

        if not pdf_text.strip():
            flash("No readable text found in this PDF.")
            return redirect(url_for("study.study_hub"))

        pdf_text = pdf_text[:18000]

        prompts = {
            "summary": (
                "Create a clear, well-organized summary "
                "of this study material. Use headings and bullet points."
            ),
            "questions": (
                "Generate 15 important exam preparation questions "
                "with answers based only on this study material."
            ),
            "notes": (
                "Create detailed but easy-to-understand study notes "
                "using headings, key points and definitions."
            )
        }

        prompt = f"""
You are Askwise AI, a helpful study assistant.

Task: {prompts[action]}

Use the following PDF content:
{pdf_text}

If the document does not contain enough information,
clearly say so. Do not invent facts.
"""

        response = llm.invoke(prompt)
        result = (
            response if isinstance(response, str)
            else response.content
        )

        files = sorted(os.listdir(folder))

        return render_template(
            "study_hub.html",
            files=files,
            result=result,
            selected_file=filename
        )

    except Exception as error:
        flash(f"Could not process PDF: {error}")
        return redirect(url_for("study.study_hub"))