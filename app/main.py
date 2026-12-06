
from flask import Flask, jsonify, request

app = Flask(__name__)

students = []


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Student Management API is running"})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/students", methods=["GET"])
def get_students():
    return jsonify(students), 200


@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    name = data.get("name")
    age = data.get("age")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Valid student name is required"}), 400

    if type(age) is not int or age < 1 or age > 120:
        return jsonify({"error": "Age must be between 1 and 120"}), 400

    student = {
        "id": len(students) + 1,
        "name": name.strip(),
        "age": age
    }

    students.append(student)

    return jsonify(student), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
