import ast
import keyword
import os
from difflib import SequenceMatcher

from analysis.features import analyze_material_fit


def read_file_content(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def safe_percentage(value):
    return f"{round(value * 100)}%"


def text_similarity(text_a, text_b):
    forward = SequenceMatcher(None, text_a, text_b).ratio()
    backward = SequenceMatcher(None, text_b, text_a).ratio()
    return (forward + backward) / 2


def preprocess_raw_code(code):
    lines = [line.rstrip() for line in code.splitlines()]
    filtered = [line for line in lines if line.strip()]
    return "\n".join(filtered)


class IdentifierNormalizer(ast.NodeTransformer):
    def __init__(self):
        self.name_map = {}
        self.counter = 1

    def get_placeholder(self, original_name):
        if original_name in self.name_map:
            return self.name_map[original_name]

        new_name = f"VAR_{self.counter}"
        self.name_map[original_name] = new_name
        self.counter += 1
        return new_name

    def should_keep_name(self, name):
        if keyword.iskeyword(name):
            return True

        if name in {
            "True", "False", "None",
            "print", "len", "range", "enumerate",
            "sum", "min", "max", "sorted",
            "list", "dict", "set", "tuple",
            "str", "int", "float", "bool",
            "open", "super", "self", "cls"
        }:
            return True

        return False

    def visit_FunctionDef(self, node):
        if not self.should_keep_name(node.name):
            node.name = self.get_placeholder(node.name)

        self.generic_visit(node)
        return node

    def visit_AsyncFunctionDef(self, node):
        if not self.should_keep_name(node.name):
            node.name = self.get_placeholder(node.name)

        self.generic_visit(node)
        return node

    def visit_ClassDef(self, node):
        if not self.should_keep_name(node.name):
            node.name = self.get_placeholder(node.name)

        self.generic_visit(node)
        return node

    def visit_Name(self, node):
        if not self.should_keep_name(node.id):
            node.id = self.get_placeholder(node.id)
        return node

    def visit_arg(self, node):
        if not self.should_keep_name(node.arg):
            node.arg = self.get_placeholder(node.arg)
        return node


def normalize_python_code(code):
    try:
        tree = ast.parse(code)
        normalizer = IdentifierNormalizer()
        normalized_tree = normalizer.visit(tree)
        ast.fix_missing_locations(normalized_tree)
        return ast.dump(normalized_tree, annotate_fields=False, include_attributes=False)
    except SyntaxError:
        return preprocess_raw_code(code)


def compute_pair_metrics_from_prepared(file_a, file_b):
    raw_similarity = text_similarity(file_a["raw"], file_b["raw"])
    normalized_similarity = text_similarity(file_a["normalized"], file_b["normalized"])

    return {
        "raw_similarity": raw_similarity,
        "normalized_similarity": normalized_similarity
    }


def combined_score(metrics):
    return (
        metrics["raw_similarity"] * 0.40
        + metrics["normalized_similarity"] * 0.60
    )


def prepare_files(folder, file_names):
    prepared = {}

    for file_name in file_names:
        path = os.path.join(folder, file_name)
        code = read_file_content(path)

        prepared[file_name] = {
            "name": file_name,
            "code": code,
            "raw": preprocess_raw_code(code),
            "normalized": normalize_python_code(code)
        }

    return prepared


def find_best_ai_match(student_file, ai_files):
    best_match_name = None
    best_raw = 0.0
    best_normalized = 0.0
    best_score = -1.0

    for ai_name, ai_file in ai_files.items():
        metrics = compute_pair_metrics_from_prepared(student_file, ai_file)
        score = combined_score(metrics)

        if score > best_score:
            best_score = score
            best_match_name = ai_name
            best_raw = metrics["raw_similarity"]
            best_normalized = metrics["normalized_similarity"]

    return {
        "match_name": best_match_name,
        "raw": best_raw,
        "normalized": best_normalized
    }


def build_student_matches(prepared_students, file_names):
    best_matches = {}

    for file_name in file_names:
        best_matches[file_name] = {
            "match_name": None,
            "raw": 0.0,
            "normalized": 0.0,
            "score": -1.0
        }

    for i in range(len(file_names)):
        for j in range(i + 1, len(file_names)):
            name_a = file_names[i]
            name_b = file_names[j]

            file_a = prepared_students[name_a]
            file_b = prepared_students[name_b]

            metrics = compute_pair_metrics_from_prepared(file_a, file_b)
            score = combined_score(metrics)

            if score > best_matches[name_a]["score"]:
                best_matches[name_a] = {
                    "match_name": name_b,
                    "raw": metrics["raw_similarity"],
                    "normalized": metrics["normalized_similarity"],
                    "score": score
                }

            if score > best_matches[name_b]["score"]:
                best_matches[name_b] = {
                    "match_name": name_a,
                    "raw": metrics["raw_similarity"],
                    "normalized": metrics["normalized_similarity"],
                    "score": score
                }

    return best_matches


def build_analysis_results(upload_folder, file_names, ai_folder=None, ai_file_names=None, week=None, task_number=None):
    results = []

    if ai_file_names is None:
        ai_file_names = []

    prepared_students = prepare_files(upload_folder, file_names)
    student_matches = build_student_matches(prepared_students, file_names)

    if ai_folder and ai_file_names:
        prepared_ai_files = prepare_files(ai_folder, ai_file_names)
    else:
        prepared_ai_files = {}

    for file_name in file_names:
        student_file = prepared_students[file_name]
        student_match = student_matches[file_name]

        if prepared_ai_files:
            ai_match = find_best_ai_match(student_file, prepared_ai_files)
        else:
            ai_match = {
                "match_name": None,
                "raw": 0.0,
                "normalized": 0.0
            }

        if student_match["match_name"] is None:
            student_best_name = None
            student_raw = "-"
            student_normalized = "-"
            student_raw_value = None
            student_normalized_value = None
        else:
            student_best_name = student_match["match_name"]
            student_raw = safe_percentage(student_match["raw"])
            student_normalized = safe_percentage(student_match["normalized"])
            student_raw_value = round(student_match["raw"] * 100)
            student_normalized_value = round(student_match["normalized"] * 100)

        if ai_match["match_name"] is None:
            ai_best_name = "Puudub"
        else:
            ai_best_name = ai_match["match_name"]

        material_result = analyze_material_fit(student_file["code"], week)

        results.append({
            "file_name": file_name,
            "week": week,
            "task_number": task_number,

            "best_match_name": student_best_name,
            "raw_similarity": student_raw,
            "normalized_similarity": student_normalized,
            "raw_similarity_value": student_raw_value,
            "normalized_similarity_value": student_normalized_value,

            "ai_best_match_name": ai_best_name,
            "ai_raw_similarity": safe_percentage(ai_match["raw"]),
            "ai_normalized_similarity": safe_percentage(ai_match["normalized"]),
            "ai_raw_similarity_value": round(ai_match["raw"] * 100),
            "ai_normalized_similarity_value": round(ai_match["normalized"] * 100),

            "material_similarity": material_result["score"],
            "material_similarity_value": material_result["score_value"],
            "material_future_spans": material_result["future_spans"],
            "material_unknown_spans": material_result["unknown_spans"],
            "used_features": material_result["used_features"],
            "future_features": material_result["future_features"],
            "unknown_features": material_result["unknown_features"]
        })

    return results