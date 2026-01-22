from flask import Flask, render_template, request, redirect, url_for
import json, os

app = Flask(__name__)
DATA_FILE = "students.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data = load_data()
        data.append({
            "roll": int(request.form["roll"]),
            "name": request.form["name"],
            "age": int(request.form["age"]),
            "class": request.form["class"],
            "gender": request.form["gender"],
            "grades": {
                "maths": int(request.form["maths"]),
                "python": int(request.form["python"]),
                "ece": int(request.form["ece"])
            }
        })
        save_data(data)
        return redirect(url_for("display"))
    return render_template("add_student.html")

@app.route("/display")
def display():
    return render_template("display.html", students=load_data())

@app.route("/delete/<int:roll>")
def delete_student(roll):
    data = load_data()
    data = [s for s in data if s["roll"] != roll]
    save_data(data)
    return redirect(url_for("display"))

@app.route("/update", methods=["GET", "POST"])
def update():
    msg = ""
    if request.method == "POST":
        roll = int(request.form.get("roll"))
        data = load_data()

        for s in data:
            if s["roll"] == roll:
                s["name"] = request.form.get("name")
                s["age"] = int(request.form.get("age"))
                s["class"] = request.form.get("class")
                s["gender"] = request.form.get("gender")

                s["grades"]["maths"] = int(request.form.get("maths"))
                s["grades"]["python"] = int(request.form.get("python"))
                s["grades"]["ece"] = int(request.form.get("ece"))
                
                msg = "Updated successfully"
                break

        save_data(data)

    return render_template("update.html", message=msg)

@app.route("/search", methods=["GET", "POST"])
def search():
    results = []
    if request.method == "POST":
        keyword = request.form["keyword"].lower()
        data = load_data()
        for s in data:
            if keyword in s["name"].lower():
                results.append(s)
    return render_template("search.html", results=results)


import json
@app.route("/stats")
def stats():
    data = load_data()

    if not data:
        return render_template("statistics.html", subject_avg=None, rankings=None)

    subjects = ["maths", "python", "ece"]
    subject_avg = {}
    subject_max = {}
    subject_min = {}

    # Subject statistics
    for sub in subjects:
        scores = [s["grades"][sub] for s in data]
        subject_avg[sub] = round(sum(scores) / len(scores), 2)
        subject_max[sub] = max(scores)
        subject_min[sub] = min(scores)

    # Class average and ranking
    rankings = []
    for s in data:
        avg = sum(s["grades"].values()) / len(s["grades"])
        rankings.append({
            "roll": s["roll"],
            "name": s["name"],
            "avg": round(avg, 2)
        })

    # Sort rankings in descending order
    rankings = sorted(rankings, key=lambda x: x["avg"], reverse=True)

    # Class average
    class_avg = round(sum(r["avg"] for r in rankings) / len(rankings), 2)

    return render_template(
        "statistics.html",
        subject_avg=subject_avg,
        subject_max=subject_max,
        subject_min=subject_min,
        rankings=rankings,
        class_avg=class_avg
    )

if __name__ == "__main__":
    app.run(debug=True)
