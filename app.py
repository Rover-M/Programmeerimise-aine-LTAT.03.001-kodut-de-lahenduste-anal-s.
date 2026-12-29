import json
import os
import re
import time
from flask import Flask, abort, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from analysis.similarity import build_analysis_results, read_file_content

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
AI_SOLUTIONS_FOLDER = os.path.join(BASE_DIR, "AI_solutions")
MATERIALS_PATH = os.path.join(BASE_DIR, "materials.json")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["AI_SOLUTIONS_FOLDER"] = AI_SOLUTIONS_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AI_SOLUTIONS_FOLDER, exist_ok=True)

analysis_results_memory = None
analysis_meta_memory = None

TASK_NUMBERS = [1, 2, 3, 4, 5]


def load_material_weeks():
    try:
        with open(MATERIALS_PATH, "r", encoding="utf-8") as f:
            materials = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return list(range(1, 16))

    return sorted([int(week) for week in materials.keys()])


def allowed_file(filename):
    return filename.lower().endswith(".py")


def extract_number(filename):
    match = re.search(r"\d+", filename)
    return int(match.group()) if match else float("inf")


def get_python_files(folder):
    files = []

    for name in os.listdir(folder):
        path = os.path.join(folder, name)

        if os.path.isfile(path) and allowed_file(name):
            files.append(name)

    files.sort(key=lambda file_name: (extract_number(file_name), file_name.lower()))
    return files


def parse_ai_solution_name(filename):
    match = re.match(r"^.+?_(\d+)_(\d+)\.py$", filename, re.IGNORECASE)

    if not match:
        return None

    return {
        "week": int(match.group(1)),
        "task": int(match.group(2))
    }


def get_uploaded_python_files():
    return get_python_files(UPLOAD_FOLDER)


def get_ai_solution_files(week=None, task_number=None):
    files = get_python_files(AI_SOLUTIONS_FOLDER)

    if week is None or task_number is None:
        return files

    filtered = []

    for file_name in files:
        info = parse_ai_solution_name(file_name)

        if not info:
            continue

        if info["week"] == int(week) and info["task"] == int(task_number):
            filtered.append(file_name)

    filtered.sort(key=str.lower)
    return filtered


def get_analysis_result(file_name):
    if not analysis_results_memory:
        return None

    for result in analysis_results_memory:
        if result["file_name"] == file_name:
            return result

    return None


def get_spans_for_line(spans, line_number, line_length):
    result = []

    for span in spans:
        if not (span["start_line"] <= line_number <= span["end_line"]):
            continue

        if span["start_line"] == span["end_line"]:
            start = span.get("start_col", 0)
            end = span.get("end_col", line_length)
        elif line_number == span["start_line"]:
            start = span.get("start_col", 0)
            end = line_length
        elif line_number == span["end_line"]:
            start = 0
            end = span.get("end_col", line_length)
        else:
            start = 0
            end = line_length

        if end is None:
            end = line_length

        start = max(0, min(start, line_length))
        end = max(start, min(end, line_length))

        result.append((start, end))

    return result


def make_segments(line, future_spans, unknown_spans, line_number):
    line_length = len(line)
    marks = ["normal"] * max(line_length, 1)

    for start, end in get_spans_for_line(future_spans, line_number, line_length):
        for i in range(start, end):
            if i < len(marks):
                marks[i] = "future"

    for start, end in get_spans_for_line(unknown_spans, line_number, line_length):
        for i in range(start, end):
            if i < len(marks):
                marks[i] = "unknown"

    if line_length == 0:
        return [{"text": "", "type": "normal"}]

    segments = []
    current_type = marks[0]
    current_text = line[0]

    for i in range(1, line_length):
        if marks[i] == current_type:
            current_text += line[i]
        else:
            segments.append({
                "text": current_text,
                "type": current_type
            })
            current_type = marks[i]
            current_text = line[i]

    segments.append({
        "text": current_text,
        "type": current_type
    })

    return segments


def prepare_code_lines(code, result):
    future_spans = []
    unknown_spans = []

    if result:
        future_spans = result.get("material_future_spans", [])
        unknown_spans = result.get("material_unknown_spans", [])

    prepared = []

    for index, line in enumerate(code.splitlines(), start=1):
        prepared.append({
            "number": index,
            "segments": make_segments(line, future_spans, unknown_spans, index)
        })

    return prepared


def render_upload_template():
    uploaded_files = get_uploaded_python_files()

    return render_template(
        "upload.html",
        uploaded_files=uploaded_files,
        weeks=load_material_weeks(),
        task_numbers=TASK_NUMBERS,
        analysis_meta=analysis_meta_memory
    )


@app.route("/")
def home():
    return redirect(url_for("upload_page"))


@app.route("/upload")
def upload_page():
    return render_upload_template()


@app.route("/upload-files", methods=["POST"])
def upload_files():
    files = request.files.getlist("files")

    for file in files:
        if not file or not file.filename.strip():
            continue

        safe_name = secure_filename(file.filename)

        if not allowed_file(safe_name):
            continue

        path = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
        file.save(path)

    return redirect(url_for("upload_page"))


@app.route("/delete-all-files", methods=["POST"])
def delete_all_files():
    global analysis_results_memory, analysis_meta_memory

    for name in os.listdir(UPLOAD_FOLDER):
        path = os.path.join(UPLOAD_FOLDER, name)

        if os.path.isfile(path):
            os.remove(path)

    analysis_results_memory = None
    analysis_meta_memory = None

    return redirect(url_for("upload_page"))


@app.route("/analysis")
def analysis_page():
    uploaded_files = get_uploaded_python_files()

    return render_template(
        "analysis.html",
        results=analysis_results_memory,
        uploaded_files=uploaded_files,
        weeks=load_material_weeks(),
        task_numbers=TASK_NUMBERS,
        analysis_meta=analysis_meta_memory
    )


@app.route("/run-analysis", methods=["POST"])
def run_analysis_route():
    global analysis_results_memory, analysis_meta_memory

    uploaded_files = get_uploaded_python_files()
    week = request.form.get("week", "").strip()
    task_number = request.form.get("task_number", "").strip()

    try:
        week = int(week)
        task_number = int(task_number)
    except ValueError:
        analysis_results_memory = None
        analysis_meta_memory = None
        return redirect(url_for("analysis_page"))

    ai_files = get_ai_solution_files(week, task_number)
    start_time = time.perf_counter()

    if uploaded_files:
        analysis_results_memory = build_analysis_results(
            upload_folder=app.config["UPLOAD_FOLDER"],
            file_names=uploaded_files,
            ai_folder=app.config["AI_SOLUTIONS_FOLDER"],
            ai_file_names=ai_files,
            week=week,
            task_number=task_number
        )
    else:
        analysis_results_memory = None

    elapsed_seconds = round(time.perf_counter() - start_time, 2)
    analysis_meta_memory = {
        "week": week,
        "task_number": task_number,
        "student_file_count": len(uploaded_files),
        "ai_file_count": len(ai_files),
        "elapsed_seconds": elapsed_seconds
    }

    return redirect(url_for("analysis_page"))


@app.route("/comparison")
def comparison_page():
    file_a = request.args.get("file_a", "").strip()
    file_b = request.args.get("file_b", "").strip()

    uploaded_files = get_uploaded_python_files()
    ai_files = get_ai_solution_files()

    if not file_a or not file_b:
        return render_template(
            "comparison.html",
            comparison_ready=False
        )

    if file_a not in uploaded_files:
        abort(404)

    if file_b not in uploaded_files and file_b not in ai_files:
        abort(404)

    path_a = os.path.join(app.config["UPLOAD_FOLDER"], file_a)

    if file_b in uploaded_files:
        path_b = os.path.join(app.config["UPLOAD_FOLDER"], file_b)
    else:
        path_b = os.path.join(app.config["AI_SOLUTIONS_FOLDER"], file_b)

    file_a_content = read_file_content(path_a)
    file_b_content = read_file_content(path_b)

    result_a = get_analysis_result(file_a)

    if file_b in uploaded_files:
        result_b = get_analysis_result(file_b)
    else:
        result_b = None

    return render_template(
        "comparison.html",
        file_a_name=file_a,
        file_b_name=file_b,
        file_a_lines=prepare_code_lines(file_a_content, result_a),
        file_b_lines=prepare_code_lines(file_b_content, result_b),
        comparison_ready=True
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
