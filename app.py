from flask import Flask, render_template, request, jsonify
from weather import get_current_time, get_current_date, get_weather_safe

app = Flask(__name__)


def build_welcome_message(name: str) -> str:
    """Returns the welcome message for the given name."""
    name = name.strip()
    if not name:
        raise ValueError("Name cannot be empty")
    return f"Welcome back, {name}!"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/greet", methods=["POST"])
def greet():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()

    if not name:
        return jsonify({"error": "Name is required"}), 400

    try:
        message = build_welcome_message(name)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    weather = get_weather_safe()

    return jsonify({
        "message": message,
        "time": get_current_time(),
        "date": get_current_date(),
        "weather": weather,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
