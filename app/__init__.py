import os
from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app():
    load_dotenv()
    app = Flask(__name__)

    # Security & DB configurations
    app.config["SECRET_KEY"] = "dev-secret-key-change-in-production"

    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
        basedir, "app.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # File Upload Configurations
    upload_folder = os.path.join(basedir, "uploads")
    os.makedirs(upload_folder, exist_ok=True)  # Create uploads folder if missing
    app.config["UPLOAD_FOLDER"] = upload_folder
    app.config["MAX_CONTENT_LENGTH"] = (
        5 * 1024 * 1024
    )  # Limit uploads to 5 MB

    db.init_app(app)

    # Import models
    from app import models

    # Register blueprints
    from app.routes import main

    app.register_blueprint(main)

    return app