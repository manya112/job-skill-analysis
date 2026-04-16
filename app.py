from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import PyPDF2
import csv
import subprocess

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- USERS (FIXED) ----------------
users = {}

@app.route("/signup", methods=["POST"])
def signup():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"message": "No data received"}), 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"message": "Missing fields"}), 400

        if username in users:
            return jsonify({"message": "User already exists"}), 400

        users[username] = password

        return jsonify({"message": "Signup successful"}), 200

    except Exception as e:
        print("SIGNUP ERROR:", str(e))
        return jsonify({"message": "Server error"}), 500


@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        if users.get(username) == password:
            return jsonify({"message": "Login successful"})
        else:
            return jsonify({"message": "Invalid credentials"}), 401

    except Exception as e:
        print("LOGIN ERROR:", str(e))
        return jsonify({"message": "Server error"}), 500


# ---------------- SKILLS ----------------
SKILLS_DB = {
    "frontend developer": ["html", "css", "javascript", "react"],
    "backend developer": ["python", "flask", "node", "mongodb"],
    "full stack developer": ["html", "css", "javascript", "react", "python", "flask", "mongodb"],
    "data analyst": ["python", "sql", "excel", "pandas"]
}

PROJECT_KEYWORDS = ["project", "dashboard", "api", "system", "app"]
ACHIEVEMENT_WORDS = ["improved", "optimized", "increased", "%", "faster", "reduced"]


# ---------------- TEXT EXTRACTION ----------------
def extract_text(filepath):
    text = ""

    if filepath.endswith(".txt"):
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

    elif filepath.endswith(".pdf"):
        with open(filepath, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""

    elif filepath.endswith(".csv"):
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                text += " ".join(row) + " "

    return text.lower()


# ---------------- EXTRACTION ----------------
def extract_skills(text):
    all_skills = set(sum(SKILLS_DB.values(), []))
    skills = [skill for skill in all_skills if skill in text]
    return list(set([s.lower() for s in skills]))  # ✅ CLEANED


def detect_projects(text):
    return sum(1 for word in PROJECT_KEYWORDS if word in text)


def detect_achievements(text):
    return any(word in text for word in ACHIEVEMENT_WORDS)


# ---------------- AI INSIGHT ----------------
def generate_ai_insight(skills, score, projects):
    insights = []
    suggestions = []

    # ---------------- INSIGHTS ----------------
    if score >= 75:
        insights.append("Strong resume with a solid technical skill set.")
    elif score >= 50:
        insights.append("Good profile but there is room for improvement.")
    else:
        insights.append("Resume needs improvement to match industry standards.")

    if projects == 0:
        insights.append("No projects detected in your resume.")
    elif projects < 2:
        insights.append("Add more projects to strengthen your profile.")

    if len(skills) < 5:
        insights.append("Limited number of skills detected.")

    # ---------------- SUGGESTIONS (FIXED 🔥) ----------------
    # ❗ Always give suggestions (even if all skills exist)

    if "react" not in skills:
        suggestions.append("Add React to improve frontend development skills.")

    if "mongodb" not in skills:
        suggestions.append("Include database technologies like MongoDB.")

    if "sql" not in skills:
        suggestions.append("Add SQL for better data handling skills.")

    if projects == 0:
        suggestions.append("Include at least 2 real-world projects.")

    if projects < 2:
        suggestions.append("Work on more practical projects.")

    # ✅ ALWAYS ADD THESE (MAIN FIX)
    suggestions.append("Add GitHub portfolio link to showcase your work.")
    suggestions.append("Improve resume formatting for better ATS score.")
    suggestions.append("Include measurable achievements (e.g., improved performance by 20%).")

    return insights, suggestions


# ---------------- C++ ----------------
def run_cpp_analyzer(filepath):
    try:
        process = subprocess.run(
            ["resume_analyzer.exe", filepath],
            capture_output=True,
            text=True,
            timeout=5
        )

        output = process.stdout.strip()

        if not output:
            return {"score": 0, "skills": []}

        lines = output.split("\n")

        score = int(lines[0].split(":")[1]) if "Score:" in lines[0] else 0
        skills = lines[1].split(":")[1].split(",") if len(lines) > 1 else []

        return {"score": score, "skills": skills}

    except Exception as e:
        print("C++ ERROR:", str(e))
        return {"score": 0, "skills": []}


# ---------------- ANALYZE ----------------
@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        if "resume" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["resume"]
        role = request.form.get("role", "").lower()

        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        text = extract_text(filepath)

        if not text.strip():
            return jsonify({
                "score": 0,
                "matched": [],
                "missing": [],
                "skills": [],
                "resume_text": "",
                "projects_detected": 0,
                "insights": [],
                "suggestions": []
            })

        extracted_skills = extract_skills(text)
        required_skills = SKILLS_DB.get(role, [])

        matched = [s for s in required_skills if s in extracted_skills]
        missing = [s for s in required_skills if s not in extracted_skills]

        # ✅ SCORING (kept your logic, just safer)
        skill_score = (len(matched) / len(required_skills)) * 60 if required_skills else 0
        project_count = detect_projects(text)
        project_score = min(project_count * 10, 20)
        achievement_score = 20 if detect_achievements(text) else 0

        total_score = int(skill_score + project_score + achievement_score)

        # ✅ AI Insight + Suggestions
        insights, suggestions = generate_ai_insight(
            extracted_skills, total_score, project_count
        )

        cpp_result = run_cpp_analyzer(filepath)

        return jsonify({
            "score": total_score,
            "matched": matched,
            "missing": missing,
            "skills": extracted_skills,
            "resume_text": text,
            "projects_detected": project_count,
            "cpp_score": cpp_result["score"],
            "cpp_skills": cpp_result["skills"],
            "insights": insights,            # ✅ FIXED
            "suggestions": suggestions       # ✅ FIXED
        })

    except Exception as e:
        print("ANALYZE ERROR:", str(e))
        return jsonify({"error": "Server error"}), 500


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)