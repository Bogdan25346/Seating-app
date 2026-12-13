import math
import os
import random
from flask import Flask, jsonify, render_template, request

app = Flask(
    __name__ if __name__ == "__main__" else None,
    root_path=os.path.abspath(os.path.dirname(__file__)),
    )


def parse_restrictions(raw_text):
    """Перетворює текст обмежень у множину небажаних пар."""
    forbidden = set()
    items = raw_text.replace("\n", ",").split(",")
    for item in items:
        item = item.strip()
        if not item:
            continue
        for sep in ["-", "—", "–", ":"]:
            if sep in item:
                parts = [p.strip().lower() for p in item.split(sep) if p.strip()]
                if len(parts) == 2:
                    forbidden.add(tuple(sorted(parts)))
                break
    return forbidden


def generate_seating(students, forbidden_pairs, max_attempts=5000):
    """Генерує випадкову розсадку з урахуванням обмежень."""
    total_students = len(students)
    if total_students == 0:
        return [], True

    num_desks = math.ceil(total_students / 2)
    shuffled = students[:]

    for _ in range(max_attempts):
        shuffled = students[:]
        random.shuffle(shuffled)

        desks = []
        valid = True

        for i in range(num_desks):
            s1 = shuffled[i * 2]
            s2 = shuffled[i * 2 + 1] if (i * 2 + 1) < total_students else None

            if s1 and s2:
                pair = tuple(sorted([s1.lower(), s2.lower()]))
                if pair in forbidden_pairs:
                    valid = False
                    break

            desks.append({"left": s1, "right": s2})

        if valid:
            return desks, True

    desks = []
    for i in range(num_desks):
        s1 = shuffled[i * 2]
        s2 = shuffled[i * 2 + 1] if (i * 2 + 1) < total_students else None
        desks.append({"left": s1, "right": s2})
    return desks, False


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/seat", methods=["POST"])
def api_seat():
    data = request.get_json() or {}
    raw_students = data.get("students", "")
    raw_restrictions = data.get("restrictions", "")

    students = [
        s.strip() for s in raw_students.replace("\n", ",").split(",") if s.strip()
    ]
    forbidden = parse_restrictions(raw_restrictions)

    desks, success = generate_seating(students, forbidden)

    return jsonify(
        {
            "desks": desks,
            "total_students": len(students),
            "total_desks": len(desks),
            "success": success,
        }
    )


if __name__ == "__main__":
    app.run(debug=True)