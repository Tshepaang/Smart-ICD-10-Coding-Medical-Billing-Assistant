from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import re
from icd_data import ICD10_CODES, ICD_LOOKUP, ICD_TO_BILLING, BILLING_BY_CODE

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)


def tokenize(text: str):
    # tokenization + lowercasing
    return re.findall(r"[a-zA-Z0-9#]+", text.lower())


def score_code(note_tokens, code_obj):

    score = 0
    all_terms = [code_obj["title"]] + code_obj.get("synonyms", [])
    terms_tokens = []
    for t in all_terms:
        terms_tokens += tokenize(t)
    for tok in note_tokens:
        if tok in terms_tokens:
            score += 1

    title_toks = set(tokenize(code_obj["title"]))
    overlap = len(title_toks.intersection(set(note_tokens)))
    score += overlap * 0.5
    return score


def age_sex_check(code_obj, age, sex):
    rule = code_obj.get("age_sex", {})
    if not rule:
        return True, None
    ok_sex = (rule.get("sex") is None) or (sex and sex.upper() == rule.get("sex"))
    ok_age = True
    if "min_age" in rule and age is not None:
        ok_age = ok_age and (age >= rule["min_age"])
    if "max_age" in rule and age is not None:
        ok_age = ok_age and (age <= rule["max_age"])
    if not ok_sex or not ok_age:
        return False, f"Age/Sex rule: expected {rule}, got age={age}, sex={sex}"
    return True, None


@app.post("/api/suggest")
def suggest():
    data = request.get_json(force=True)
    note = data.get("note", "") or ""
    age = data.get("age")
    sex = data.get("sex")
    tokens = tokenize(note)
    # simple ranker
    scored = []
    for code in ICD10_CODES:
        s = score_code(tokens, code)

        if "fracture" in tokens and code["code"].startswith("S"):
            s += 1.5
        if "pregnancy" in tokens or "delivery" in tokens or "labour" in tokens or "labor" in tokens:
            if code["code"].startswith("O"):
                s += 1.5
        if s > 0:
            scored.append((s, code))

    scored.sort(key=lambda x: x[0], reverse=True)
    suggestions = []
    for s, code in scored[:5]:
        ok, why = age_sex_check(code, age, sex)
        rationale = []
        if not ok:
            rationale.append(why)
            
        rationale.append(f"Matched terms for {code['code']} based on note text.")
        suggestions.append({
            "code": code["code"],
            "title": code["title"],
            "confidence": min(0.95, 0.4 + s * 0.1),
            "rationale": rationale,
            "prompts": []
        })

    #diabetes + retinopathy
    text_lc = note.lower()
    if ("diabetes" in text_lc or "dm" in text_lc) and "retinopathy" in text_lc:
        suggestions.insert(0, {
            "code": "H36.0",
            "title": "Diabetic retinopathy",
            "confidence": 0.9,
            "rationale": ["Detected 'diabetes' + 'retinopathy' → consider diabetic eye disease; check local combo code guidance."],
            "prompts": []
        })

    return jsonify({"suggestions": suggestions})


@app.post("/api/validate")
def validate():
    data = request.get_json(force=True)
    diagnoses = data.get("diagnoses", [])
    age = data.get("age")
    sex = data.get("sex")
    errors = []
    warnings = []

    # Age/Sex checks
    for code in diagnoses:
        code_obj = ICD_LOOKUP.get(code)
        if not code_obj:
            continue
        ok, why = age_sex_check(code_obj, age, sex)
        if not ok:
            errors.append({"code": code, "message": why})

    # Excludes1 check
    if "I10" in diagnoses:
        for c in ["I11", "I12", "I13", "I15"]:
            if c in diagnoses:
                errors.append({"code": "I10", "message": f"Excludes1: I10 may not be coded with {c}."})

    
    if any(c.startswith("S") for c in diagnoses):
        warnings.append({"message": "Injury detected. Add external cause (V–Y) and place/activity if known."})

    return jsonify({"errors": errors, "warnings": warnings, "prompts": []})


@app.post("/api/bill")
def bill():
    data = request.get_json(force=True)
    diagnoses = data.get("diagnoses", [])
    payer = data.get("payer", "DEMO")

    items = []
    seen = set()
    for dx in diagnoses:
        mapped = ICD_TO_BILLING.get(dx, [])
        for bcode in mapped:
            if bcode in seen:
                continue
            seen.add(bcode)
            b = BILLING_BY_CODE.get(bcode)
            if b:
                items.append({
                    "billing_code": b["billing_code"],
                    "description": b["description"],
                    "units": 1,
                    "price": b["price"],
                    "scheme": payer
                })

    total = sum(x["price"] * x["units"] for x in items)
    return jsonify({"items": items, "totals": {"grand_total": total}})



@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
