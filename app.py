import io
import os
import time
import uuid
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, send_file

from services.gemma_service import GemmaService, GemmaServiceError
from utils.image_handler import (
    ImageValidationError,
    cleanup_file,
    get_max_upload_bytes,
    validate_and_process_image,
)
from utils.pdf_generator import generate_study_notes_pdf
from utils.response_parser import ResponseParseError

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
NOTES_FOLDER = os.path.join(BASE_DIR, "generated_notes")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(NOTES_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = get_max_upload_bytes()

CONVERSATIONS = {}
MAX_SESSIONS = 20


def _cleanup_old_sessions():
    while len(CONVERSATIONS) >= MAX_SESSIONS:
        oldest_id = min(CONVERSATIONS, key=lambda k: CONVERSATIONS[k]["created_at"])
        old_session = CONVERSATIONS.pop(oldest_id, None)
        if old_session:
            cleanup_file(old_session.get("saved_path", ""))


def _cleanup_old_pdfs(max_age_seconds: int = 1800):
    now = time.time()
    if not os.path.isdir(NOTES_FOLDER):
        return
    for name in os.listdir(NOTES_FOLDER):
        if name.endswith(".pdf"):
            full_path = os.path.join(NOTES_FOLDER, name)
            try:
                if now - os.path.getmtime(full_path) > max_age_seconds:
                    os.remove(full_path)
            except OSError:
                pass


@app.errorhandler(413)
def file_too_large(_error):
    max_mb = round(get_max_upload_bytes() / (1024 * 1024), 1)
    return (
        jsonify(
            {"error": f"Uploaded file exceeds the maximum allowed size of {max_mb} MB."}
        ),
        413,
    )


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health_check():
    model_name = os.getenv("GEMMA_MODEL", "").strip()
    api_key_present = bool(
        os.getenv("GEMINI_API_KEY", "").strip()
        and os.getenv("GEMINI_API_KEY", "").strip() != "your_google_gemini_api_key_here"
    )
    return jsonify(
        {
            "status": "ok",
            "app": "DiagramIQ AI",
            "model": model_name or "not_configured",
            "api_key_configured": api_key_present,
            "max_upload_mb": round(get_max_upload_bytes() / (1024 * 1024), 1),
        }
    )


@app.route("/api/analyze", methods=["POST"])
def analyze_diagram_route():
    image_file = request.files.get("image")
    mode = request.form.get("mode", "beginner").strip().lower()
    user_question = request.form.get("question", "").strip()

    if mode not in ("beginner", "engineering", "viva"):
        mode = "beginner"

    saved_path = ""
    try:
        image_info = validate_and_process_image(image_file, UPLOAD_FOLDER)
        saved_path = image_info["saved_path"]

        gemma_service = GemmaService()
        analysis = gemma_service.analyze_diagram(
            image_bytes=image_info["image_bytes"],
            mime_type=image_info["mime_type"],
            mode=mode,
            user_question=user_question,
        )

        _cleanup_old_sessions()
        conversation_id = uuid.uuid4().hex
        initial_chat = []
        if user_question:
            initial_chat.append({"role": "user", "text": user_question})
            if analysis.get("user_question_answer"):
                initial_chat.append(
                    {"role": "assistant", "text": analysis["user_question_answer"]}
                )

        CONVERSATIONS[conversation_id] = {
            "created_at": time.time(),
            "saved_path": saved_path,
            "mime_type": image_info["mime_type"],
            "mode": mode,
            "analysis": analysis,
            "chat_history": initial_chat,
        }

        return jsonify(
            {
                "success": True,
                "conversation_id": conversation_id,
                "mode": mode,
                "model_used": gemma_service.model_name,
                "analysis": analysis,
            }
        )

    except ImageValidationError as err:
        cleanup_file(saved_path)
        return jsonify({"success": False, "error": str(err)}), 400
    except ResponseParseError as err:
        cleanup_file(saved_path)
        return jsonify({"success": False, "error": str(err)}), 502
    except GemmaServiceError as err:
        cleanup_file(saved_path)
        return jsonify({"success": False, "error": str(err)}), 503
    except Exception as err:
        cleanup_file(saved_path)
        return (
            jsonify(
                {
                    "success": False,
                    "error": f"Server error while analyzing diagram: {str(err)}",
                }
            ),
            500,
        )


@app.route("/api/ask", methods=["POST"])
def ask_followup_route():
    data = request.get_json(silent=True) or {}
    conversation_id = str(data.get("conversation_id", "")).strip()
    question = str(data.get("question", "")).strip()
    mode = str(data.get("mode", "")).strip().lower()

    if not conversation_id or conversation_id not in CONVERSATIONS:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "No active diagram session found. Please upload and analyze a diagram first.",
                }
            ),
            404,
        )

    if not question:
        return (
            jsonify({"success": False, "error": "Please enter a question first."}),
            400,
        )

    session = CONVERSATIONS[conversation_id]
    active_mode = mode if mode in ("beginner", "engineering", "viva") else session["mode"]
    saved_path = session.get("saved_path", "")

    if not saved_path or not os.path.isfile(saved_path):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The uploaded diagram expired. Please upload and analyze it again.",
                }
            ),
            410,
        )

    try:
        with open(saved_path, "rb") as f:
            image_bytes = f.read()

        gemma_service = GemmaService()
        answer = gemma_service.ask_followup(
            image_bytes=image_bytes,
            mime_type=session["mime_type"],
            question=question,
            mode=active_mode,
            analysis_summary=session["analysis"],
            chat_history=session["chat_history"],
        )

        session["chat_history"].append({"role": "user", "text": question})
        session["chat_history"].append({"role": "assistant", "text": answer})
        session["mode"] = active_mode

        return jsonify(
            {
                "success": True,
                "conversation_id": conversation_id,
                "answer": answer,
            }
        )

    except GemmaServiceError as err:
        return jsonify({"success": False, "error": str(err)}), 503
    except Exception as err:
        return (
            jsonify(
                {"success": False, "error": f"Could not answer question: {str(err)}"}
            ),
            500,
        )


@app.route("/api/generate-notes", methods=["POST"])
def generate_notes_route():
    data = request.get_json(silent=True) or {}
    conversation_id = str(data.get("conversation_id", "")).strip()
    analysis = data.get("analysis")

    if not isinstance(analysis, dict):
        if conversation_id and conversation_id in CONVERSATIONS:
            analysis = CONVERSATIONS[conversation_id]["analysis"]
        else:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": "No diagram analysis available to export. Please analyze a diagram first.",
                    }
                ),
                400,
            )

    pdf_path = ""
    try:
        _cleanup_old_pdfs()
        pdf_path = generate_study_notes_pdf(analysis, NOTES_FOLDER)

        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()

        cleanup_file(pdf_path)

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="DiagramIQ_Study_Notes.pdf",
        )
    except Exception as err:
        cleanup_file(pdf_path)
        return (
            jsonify(
                {"success": False, "error": f"Failed to generate PDF notes: {str(err)}"}
            ),
            500,
        )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)