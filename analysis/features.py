import ast
import json
import os


NODE_FEATURES = {
    ast.Assign: "assignment",
    ast.AnnAssign: "assignment",
    ast.AugAssign: "assignment",

    ast.If: "if",
    ast.For: "for",
    ast.While: "while",

    ast.FunctionDef: "def",
    ast.Return: "return",

    ast.List: "list",
    ast.Tuple: "tuple",
    ast.Dict: "dict",
    ast.Set: "set",

    ast.Import: "import",
    ast.ImportFrom: "import",

    ast.Try: "try_except",
    ast.With: "with",
    ast.Lambda: "lambda",
    ast.ClassDef: "class",

    ast.ListComp: "list_comprehension",
    ast.DictComp: "dict_comprehension",
    ast.SetComp: "set_comprehension",

    ast.Compare: "comparison",
    ast.BoolOp: "boolean_logic",
    ast.BinOp: "arithmetic",
    ast.JoinedStr: "f_string",

    ast.Assert: "assert",
    ast.Delete: "del_statement",
    ast.Pass: "pass"
}

if hasattr(ast, "Match"):
    NODE_FEATURES[ast.Match] = "match_case"

STRING_METHODS = {
    "lower", "upper", "strip", "lstrip", "rstrip", "split", "replace",
    "find", "count", "startswith", "endswith", "isdigit", "isalpha",
    "isalnum", "join", "capitalize", "title"
}

LIST_METHODS = {
    "append", "extend", "insert", "remove", "pop", "clear", "index",
    "count", "sort", "reverse", "copy"
}

DICT_METHODS = {
    "keys", "values", "items", "get", "update", "pop", "clear", "copy",
    "setdefault"
}

SET_METHODS = {
    "add", "remove", "discard", "pop", "clear", "union", "intersection",
    "difference", "update", "copy"
}

FILE_METHODS = {
    "readline": "readline",
    "readlines": "readlines",
    "write": "write",
    "close": "close"
}

BUILTIN_CALL_FEATURES = {
    "print": "print",
    "input": "input",
    "range": "range"
}

COLLECTION_CONVERSIONS = {"list", "tuple", "set", "dict"}


def load_materials():
    path = os.path.join(os.path.dirname(__file__), "..", "materials.json")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_allowed_until_week(materials, week):
    allowed = set()

    for w in sorted(materials.keys(), key=int):
        if int(w) <= week:
            allowed.update(materials[w])

    return allowed


def get_all_taught(materials):
    all_features = set()

    for features in materials.values():
        all_features.update(features)

    return all_features


def add_span(feature_spans, feature, node):
    if not hasattr(node, "lineno"):
        return

    start_line = node.lineno
    end_line = getattr(node, "end_lineno", start_line)
    start_col = getattr(node, "col_offset", 0)
    end_col = getattr(node, "end_col_offset", None)

    feature_spans.setdefault(feature, []).append({
        "start_line": start_line,
        "end_line": end_line,
        "start_col": start_col,
        "end_col": end_col
    })


def add_feature(features, feature_spans, feature, node):
    features.add(feature)
    add_span(feature_spans, feature, node)


def is_loop(node):
    return isinstance(node, (ast.For, ast.While))


def mark_nested_loops(tree, features, feature_spans):
    for node in ast.walk(tree):
        if not is_loop(node):
            continue

        for child in ast.iter_child_nodes(node):
            for inner in ast.walk(child):
                if inner is not node and is_loop(inner):
                    add_feature(features, feature_spans, "nested_loop", inner)


def mark_recursion(tree, features, feature_spans):
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue

        for inner in ast.walk(node):
            if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name):
                if inner.func.id == node.name:
                    add_feature(features, feature_spans, "recursion", inner)


def mark_function_features(node, features, feature_spans):
    has_arg_annotation = any(arg.annotation is not None for arg in node.args.args)
    has_return_annotation = node.returns is not None

    if has_arg_annotation or has_return_annotation:
        add_feature(features, feature_spans, "type_annotations", node)

    if node.name.startswith("__") and node.name.endswith("__"):
        add_feature(features, feature_spans, "dunder_method", node)


def mark_call_features(node, features, feature_spans):
    if isinstance(node.func, ast.Name):
        name = node.func.id

        if name in BUILTIN_CALL_FEATURES:
            add_feature(features, feature_spans, BUILTIN_CALL_FEATURES[name], node)

        if name == "open":
            add_feature(features, feature_spans, "file_open", node)

        if name in COLLECTION_CONVERSIONS:
            add_feature(features, feature_spans, "collection_conversions", node)

        if name == "super":
            add_feature(features, feature_spans, "super_call", node)

        return

    if not isinstance(node.func, ast.Attribute):
        return

    attr = node.func.attr
    feature = None

    if attr in FILE_METHODS:
        feature = FILE_METHODS[attr]
    elif attr in STRING_METHODS:
        feature = "string_methods"
    elif attr in LIST_METHODS:
        feature = "list_methods"
    elif attr in DICT_METHODS:
        feature = "dict_methods"
    elif attr in SET_METHODS:
        feature = "set_methods"

    if feature:
        add_feature(features, feature_spans, feature, node)
    else:
        add_feature(features, feature_spans, "method_call", node)

    if isinstance(node.func.value, ast.Call) and isinstance(node.func.value.func, ast.Name):
        if node.func.value.func.id == "super":
            add_feature(features, feature_spans, "super_call", node)


def mark_attribute_features(node, features, feature_spans):
    if isinstance(node.value, ast.Name) and node.value.id == "self":
        add_feature(features, feature_spans, "self_attribute", node)


def mark_list_features(node, features, feature_spans):
    for element in node.elts:
        if isinstance(element, ast.List):
            add_feature(features, feature_spans, "nested_list", node)
            return


def extract_features(code):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return set(), {}

    features = set()
    feature_spans = {}

    for node in ast.walk(tree):
        for node_type, feature in NODE_FEATURES.items():
            if isinstance(node, node_type):
                add_feature(features, feature_spans, feature, node)

        if isinstance(node, ast.FunctionDef):
            mark_function_features(node, features, feature_spans)

        if isinstance(node, ast.AnnAssign):
            add_feature(features, feature_spans, "type_annotations", node)

        if isinstance(node, ast.Call):
            mark_call_features(node, features, feature_spans)

        if isinstance(node, ast.Attribute):
            mark_attribute_features(node, features, feature_spans)

        if isinstance(node, ast.ClassDef) and node.bases:
            add_feature(features, feature_spans, "inheritance", node)

        if isinstance(node, ast.For) and isinstance(node.target, (ast.Tuple, ast.List)):
            add_feature(features, feature_spans, "for_unpacking", node)

        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Slice):
                add_feature(features, feature_spans, "slicing", node)
            else:
                add_feature(features, feature_spans, "indexing", node)

        if isinstance(node, ast.List):
            mark_list_features(node, features, feature_spans)

    mark_nested_loops(tree, features, feature_spans)
    mark_recursion(tree, features, feature_spans)

    return features, feature_spans


def spans_for_features(features, feature_spans):
    spans = []

    for feature in features:
        spans.extend(feature_spans.get(feature, []))

    return spans


def analyze_material_fit(code, week):
    materials = load_materials()

    try:
        week = int(week)
    except (TypeError, ValueError):
        return {
            "score": "0%",
            "score_value": 0,
            "future_spans": [],
            "unknown_spans": [],
            "used_features": [],
            "future_features": [],
            "unknown_features": []
        }

    used, feature_spans = extract_features(code)

    if not used:
        return {
            "score": "100%",
            "score_value": 100,
            "future_spans": [],
            "unknown_spans": [],
            "used_features": [],
            "future_features": [],
            "unknown_features": []
        }

    allowed = get_allowed_until_week(materials, week)
    all_taught = get_all_taught(materials)

    learned = used & allowed
    future = (used - allowed) & all_taught
    unknown = used - all_taught

    score_value = round(len(learned) / len(used) * 100)

    return {
        "score": f"{score_value}%",
        "score_value": score_value,
        "future_spans": spans_for_features(future, feature_spans),
        "unknown_spans": spans_for_features(unknown, feature_spans),
        "used_features": sorted(used),
        "future_features": sorted(future),
        "unknown_features": sorted(unknown)
    }
