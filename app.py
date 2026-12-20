
from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_db_connection
import re

app = Flask(__name__)

CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://127.0.0.1:5500",
            "http://localhost:5500"
        ]
    }
})


# API 1: BACKEND AND DATABASE STATUS

@app.route("/api/health", methods=["GET"])
def health():

    connection = None

    try:
        connection = get_db_connection()

        return jsonify({
            "status": "success",
            "message": "Flask and MySQL are connected!",
            "database": "portfolio_db"
        })

    except Exception as error:

        app.logger.error("Database health check failed: %s", error)

        return jsonify({
            "status": "error",
            "message": "Database connection failed."
        }), 500

    finally:
        if connection and connection.is_connected():
            connection.close()


# API 2: GET ALL PROJECTS

@app.route("/api/projects", methods=["GET"])
def get_projects():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, name, category, description,
                   technologies, github
            FROM projects
            ORDER BY id DESC
        """)

        projects = cursor.fetchall()

        for project in projects:
            project["technologies"] = [
                tech.strip()
                for tech in (project["technologies"] or "").split(",")
                if tech.strip()
            ]

        return jsonify({
            "status": "success",
            "total_projects": len(projects),
            "projects": projects
        })

    except Exception as error:

        app.logger.error("Project retrieval failed: %s", error)

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve projects."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 3: GET SKILLS

@app.route("/api/skills", methods=["GET"])
def get_skills():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, name, category FROM skills ORDER BY id"
        )

        skills = cursor.fetchall()

        return jsonify({
            "status": "success",
            "skills": skills
        })

    except Exception as error:

        app.logger.error("Skills retrieval failed: %s", error)

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve skills."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 4: GET CERTIFICATIONS

@app.route("/api/certifications", methods=["GET"])
def get_certifications():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, name, provider, year
            FROM certifications
            ORDER BY id
        """)

        certifications = cursor.fetchall()

        return jsonify({
            "status": "success",
            "certifications": certifications
        })

    except Exception as error:

        app.logger.error("Certification retrieval failed: %s", error)

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve certifications."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 5: SAVE CONTACT MESSAGE

@app.route("/api/contact", methods=["POST"])
def submit_contact():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Invalid request data."
        }), 400

    name = data.get("name", "")
    email = data.get("email", "")
    subject = data.get("subject", "")
    message = data.get("message", "")

    if not all(isinstance(value, str)
               for value in [name, email, subject, message]):

        return jsonify({
            "status": "error",
            "message": "Invalid field values."
        }), 400

    name = name.strip()
    email = email.strip()
    subject = subject.strip()
    message = message.strip()

    if not all([name, email, subject, message]):
        return jsonify({
            "status": "error",
            "message": "All fields are required."
        }), 400

    if len(name) > 100 or len(email) > 254:
        return jsonify({
            "status": "error",
            "message": "Invalid input length."
        }), 400

    if len(subject) > 200 or len(message) > 5000:
        return jsonify({
            "status": "error",
            "message": "Subject or message is too long."
        }), 400

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        return jsonify({
            "status": "error",
            "message": "Please enter a valid email."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO messages
            (name, email, subject, message)
            VALUES (%s, %s, %s, %s)
        """

        values = (name, email, subject, message)

        cursor.execute(query, values)

        connection.commit()

        return jsonify({
            "status": "success",
            "message": "Your message was saved successfully!"
        }), 201

    except Exception as error:

        if connection and connection.is_connected():
            connection.rollback()

        app.logger.error("Contact submission failed: %s", error)

        return jsonify({
            "status": "error",
            "message": "Unable to save your message."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# START SERVER

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
