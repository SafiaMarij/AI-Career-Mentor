import os
from flask import Blueprint, jsonify, request, session, current_app, render_template
from werkzeug.utils import secure_filename
from app import db
from app.models import User, Resume
from app.utils import extract_text_from_pdf
from app.ai_services import analyze_resume_with_ai

main = Blueprint('main', __name__)

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    """Checks if the file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@main.route('/')
def home():
    """Health check endpoint."""
    return render_template("index.html")

@main.route('/register')
def register_page():
    return render_template("register.html")



@main.route('/api/register', methods=['POST'])
def register():
    """Registers a new user."""
    data = request.get_json() or {}

    email = data.get('email')
    password = data.get('password')

    # Basic input validation
    if not email or not password:
        return jsonify({"status": "error", "message": "Email and password are required"}), 400

    # Check if user already exists
    if User.query.filter_by(email=email).first():
        return jsonify({"status": "error", "message": "Email is already registered"}), 400

    # Create new user
    new_user = User(email=email)
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "User registered successfully!",
        "user": {"id": new_user.id, "email": new_user.email}
    }), 201


@main.route('/api/login', methods=['POST'])
def login():
    """Logs in an existing user and creates a session."""
    data = request.get_json() or {}

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"status": "error", "message": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()

    # Validate user credentials
    if user is None or not user.check_password(password):
        return jsonify({"status": "error", "message": "Invalid email or password"}), 401

    # Store user identity in encrypted session cookie
    session['user_id'] = user.id

    return jsonify({
        "status": "success",
        "message": "Logged in successfully!",
        "user": {"id": user.id, "email": user.email}
    }), 200


@main.route('/api/logout', methods=['POST'])
def logout():
    """Clears the active session."""
    session.pop('user_id', None)
    return jsonify({"status": "success", "message": "Logged out successfully!"}), 200


@main.route('/api/me', methods=['GET'])
def get_current_user():
    """Returns the currently logged-in user details."""
    user_id = session.get('user_id')

    if not user_id:
        return jsonify({"status": "error", "message": "Unauthorized. Please log in."}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404

    return jsonify({
        "status": "success",
        "user": {"id": user.id, "email": user.email}
    }), 200


@main.route("/api/upload-resume", methods=["POST"])
def upload_resume():
    """Handles PDF resume upload, extracts text, and saves to database."""
    # Check if user is logged in
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(
            {"status": "error", "message": "Unauthorized. Please log in first."}
        ), 401

    # Check if file part exists in request
    if "file" not in request.files:
        return jsonify(
            {"status": "error", "message": "No file part in the request"}
        ), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify(
            {"status": "error", "message": "No selected file"}
        ), 400

    # Validate file extension
    if file and allowed_file(file.filename):
        # Sanitize filename to prevent Directory Traversal attacks
        filename = secure_filename(file.filename)
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(save_path)

        # Extract & clean text
        parsed_text = extract_text_from_pdf(save_path)

        if not parsed_text:
            return jsonify(
                {
                    "status": "error",
                    "message": "Failed to extract text from PDF. Ensure it is not an image scan.",
                }
            ), 400

        # Save record in database
        resume_record = Resume(
            filename=filename, parsed_text=parsed_text, user_id=user_id
        )
        db.session.add(resume_record)
        db.session.commit()

        return jsonify(
            {
                "status": "success",
                "message": "Resume uploaded and parsed successfully!",
                "resume": {
                    "id": resume_record.id,
                    "filename": resume_record.filename,
                    "character_count": len(parsed_text),
                },
            }
        ), 201

    return jsonify(
        {
            "status": "error",
            "message": "Invalid file type. Only PDF files are allowed.",
        }
    ), 400


@main.route("/api/analyze-resume/<int:resume_id>", methods=["POST"])
def analyze_resume(resume_id):
    """Fetches uploaded resume text and runs Gemini AI analysis on it."""
    user_id = session.get("user_id")
    if not user_id:
        return jsonify(
            {"status": "error", "message": "Unauthorized. Please log in first."}
        ), 401

    # Fetch resume belonging to the logged-in user
    resume = Resume.query.filter_by(id=resume_id, user_id=user_id).first()
    if not resume:
        return jsonify(
            {"status": "error", "message": "Resume not found or access denied."}
        ), 404

    # Run AI Analysis
    ai_result = analyze_resume_with_ai(resume.parsed_text)

    if "error" in ai_result:
        return jsonify(
            {"status": "error", "message": ai_result["error"]}
        ), 500

    return jsonify(
        {
            "status": "success",
            "resume_id": resume.id,
            "filename": resume.filename,
            "analysis": ai_result,
        }
    ), 200
@main.route('/dashboard')
def dashboard():
    return render_template("dashboard.html")
@main.route('/login')
def login_page():
    return render_template("login.html")
@main.route('/resume')
def resume_page():
    return render_template("resume.html")