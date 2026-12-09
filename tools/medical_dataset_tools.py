import csv
import os
from typing import Dict, List, Optional
from difflib import SequenceMatcher
import math


MASTER_DATASET_PATH = "./data/medical_master_dataset.csv"
_HYBRID_CACHE: dict = {"path": None, "mtime": None, "index": None}
_MASTER_CACHE: dict = {"path": None, "mtime": None, "data": []}

SYMPTOM_SYNONYMS = {
    "headache": ["migraine", "head pain", "aching head", "cephalalgia"],
    "fever": ["high temperature", "pyrexia", "febrile", "feeling hot"],
    "cough": ["tussis", "coughing", "dry cough", "wet cough"],
    "nausea": ["feeling sick", "queasy", "upset stomach", "vomiting"],
    "fatigue": ["tired", "exhaustion", "weakness", "lethargy", "low energy"],
    "dizziness": ["vertigo", "lightheaded", "unsteady", "spinning"],
    "pain": ["ache", "soreness", "discomfort", "hurting"],
    "breath": ["breathing", "respiration", "shortness of breath", "dyspnea"],
    "chills": ["shivering", "feeling cold", "rigors"],
    "rash": ["skin irritation", "redness", "itching", "dermatitis"],
}


def _read_csv_rows(path: str) -> List[dict]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _norm_disease(value: str) -> str:
    return (value or "").strip().lower()


def build_master_dataset(
    symptoms_path: str = "./Diseases_and_Symptoms_dataset.csv",
    description_path: str = "./description.csv",
    precautions_path: str = "./precautions.csv",
    medications_path: str = "./medications.csv",
    diets_path: str = "./diets.csv",
    workouts_path: str = "./workout.csv",
    output_path: str = MASTER_DATASET_PATH,
) -> str:
    """
    Build one consolidated disease dataset CSV from multiple source CSV files.
    """
    disease_to_row: Dict[str, dict] = {}

    # 1) Base disease + symptoms from wide one-hot file
    symptom_rows = _read_csv_rows(symptoms_path)
    for row in symptom_rows:
        disease = row.get("diseases", "") or row.get("Disease", "")
        key = _norm_disease(disease)
        if not key:
            continue

        active_symptoms = []
        for col, val in row.items():
            if col.lower() in {"diseases", "disease"}:
                continue
            if str(val).strip() == "1":
                active_symptoms.append(col.strip())

        if key not in disease_to_row:
            disease_to_row[key] = {
                "disease": disease.strip(),
                "common_symptoms": ", ".join(active_symptoms),
                "description": "",
                "precautions": "",
                "medications": "",
                "diet": "",
                "workouts": "",
            }
        elif not disease_to_row[key]["common_symptoms"] and active_symptoms:
            disease_to_row[key]["common_symptoms"] = ", ".join(active_symptoms)

    # Helper to merge a single text field by disease.
    def merge_simple(path: str, disease_col: str, out_col: str, source_col: str):
        for row in _read_csv_rows(path):
            disease = row.get(disease_col, "")
            key = _norm_disease(disease)
            if not key:
                continue
            disease_to_row.setdefault(
                key,
                {
                    "disease": disease.strip(),
                    "common_symptoms": "",
                    "description": "",
                    "precautions": "",
                    "medications": "",
                    "diet": "",
                    "workouts": "",
                },
            )
            val = (row.get(source_col) or "").strip()
            if val:
                disease_to_row[key][out_col] = val

    merge_simple(description_path, "Disease", "description", "Description")
    merge_simple(medications_path, "Disease", "medications", "Medication")
    merge_simple(diets_path, "Disease", "diet", "Diet")
    merge_simple(workouts_path, "Disease", "workouts", "Workouts")

    # Precautions has 4 columns.
    for row in _read_csv_rows(precautions_path):
        disease = row.get("Disease", "")
        key = _norm_disease(disease)
        if not key:
            continue
        disease_to_row.setdefault(
            key,
            {
                "disease": disease.strip(),
                "common_symptoms": "",
                "description": "",
                "precautions": "",
                "medications": "",
                "diet": "",
                "workouts": "",
            },
        )
        precautions = [
            (row.get("Precaution_1") or "").strip(),
            (row.get("Precaution_2") or "").strip(),
            (row.get("Precaution_3") or "").strip(),
            (row.get("Precaution_4") or "").strip(),
        ]
        precautions = [p for p in precautions if p]
        if precautions:
            disease_to_row[key]["precautions"] = "; ".join(precautions)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fields = [
        "disease",
        "common_symptoms",
        "description",
        "precautions",
        "medications",
        "diet",
        "workouts",
    ]
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for _, row in sorted(disease_to_row.items(), key=lambda x: x[0]):
            writer.writerow({k: row.get(k, "") for k in fields})

    return output_path


def _tokenize(text: str) -> set:
    # Light tokenizer; enough for rule-based CSV matching.
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in (text or ""))
    tokens = [t for t in cleaned.split() if len(t) > 2]
    
    # Simple synonym expansion
    expanded = set(tokens)
    for t in tokens:
        if t in SYMPTOM_SYNONYMS:
            expanded.update(SYMPTOM_SYNONYMS[t])
            
    return expanded


def _tokenize_list(text: str) -> list:
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in (text or ""))
    return [t for t in cleaned.split() if len(t) > 2]


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _build_hybrid_index(path: str) -> Optional[dict]:
    if not os.path.exists(path):
        return None

    rows = _read_csv_rows(path)
    if not rows:
        return None

    docs = []
    tokenized_docs = []
    for row in rows:
        disease = row.get("disease", "")
        symptoms = row.get("common_symptoms", "")
        description = row.get("description", "")
        precautions = row.get("precautions", "")
        doc_text = " ".join([disease, symptoms, description, precautions]).strip()
        docs.append(doc_text)
        tokenized_docs.append(_tokenize_list(doc_text))

    # BM25 (true implementation) when available, otherwise fallback.
    bm25 = None
    try:
        from rank_bm25 import BM25Okapi

        bm25 = BM25Okapi(tokenized_docs)
    except Exception:
        bm25 = None

    # Transformer embeddings when available, otherwise fallback.
    model = None
    doc_embeddings = None
    try:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("all-MiniLM-L6-v2")
        vectors = model.encode(docs, normalize_embeddings=True, convert_to_numpy=True)
        doc_embeddings = vectors.tolist()
    except Exception:
        model = None
        doc_embeddings = None

    return {
        "rows": rows,
        "docs": docs,
        "tokenized_docs": tokenized_docs,
        "bm25": bm25,
        "embed_model": model,
        "doc_embeddings": doc_embeddings,
    }


def _get_hybrid_index(path: str) -> Optional[dict]:
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return None

    if (
        _HYBRID_CACHE["index"] is not None
        and _HYBRID_CACHE["path"] == path
        and _HYBRID_CACHE["mtime"] == mtime
    ):
        return _HYBRID_CACHE["index"]

    index = _build_hybrid_index(path)
    _HYBRID_CACHE["path"] = path
    _HYBRID_CACHE["mtime"] = mtime
    _HYBRID_CACHE["index"] = index
    return index


def _minmax(values: List[float]) -> List[float]:
    if not values:
        return []
    vmin = min(values)
    vmax = max(values)
    if vmax - vmin <= 1e-12:
        return [0.0 for _ in values]
    return [(v - vmin) / (vmax - vmin) for v in values]


def _get_master_data(path: str) -> List[dict]:
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return []

    if (
        _MASTER_CACHE["data"]
        and _MASTER_CACHE["path"] == path
        and _MASTER_CACHE["mtime"] == mtime
    ):
        return _MASTER_CACHE["data"]

    data = _read_csv_rows(path)
    # Pre-tokenize for speed
    for row in data:
        row["_tokens"] = _tokenize(row.get("disease", "") + " " + row.get("common_symptoms", ""))

    _MASTER_CACHE["path"] = path
    _MASTER_CACHE["mtime"] = mtime
    _MASTER_CACHE["data"] = data
    return data


def query_master_dataset(user_input: str, path: str = MASTER_DATASET_PATH) -> Optional[dict]:
    if not os.path.exists(path):
        return None

    user_tokens = _tokenize(user_input)
    if not user_tokens:
        return None

    rows = _get_master_data(path)
    if not rows:
        return None

    best = None
    best_score = 0.0
    
    user_input_lower = user_input.lower()

    for row in rows:
        disease = row.get("disease", "")
        candidate_tokens = row["_tokens"]
        
        if not candidate_tokens:
            continue

        overlap = user_tokens & candidate_tokens
        # Jaccard-like score favored towards user input coverage
        score = len(overlap) / max(len(user_tokens), 1)

        # Boost if the disease name itself is mentioned
        if disease and disease.lower() in user_input_lower:
            score += 0.6

        if score > best_score:
            best_score = score
            best = row

    # If the user's symptoms are well-represented in a disease row, consider it a match
    if best and best_score >= 0.6:
        return {
            "match_score": round(best_score, 4),
            "disease": best.get("disease", ""),
            "common_symptoms": best.get("common_symptoms", ""),
            "description": best.get("description", ""),
            "precautions": best.get("precautions", ""),
            "medications": best.get("medications", ""),
            "diet": best.get("diet", ""),
            "workouts": best.get("workouts", ""),
        }
    return None


def query_master_dataset_topk(
    user_input: str,
    path: str = MASTER_DATASET_PATH,
    k: int = 3,
) -> List[dict]:
    """
    Return top-k retrieval results with bm25-like, embedding-like and combined scores.
    Scores are lightweight heuristics intended for transparent ranking, not clinical certainty.
    """
    index = _get_hybrid_index(path)
    if index is None:
        return []

    query_tokens = _tokenize_list(user_input)
    if not query_tokens:
        return []

    rows = index["rows"]
    docs = index["docs"]

    # True BM25 when library available; otherwise token-overlap fallback.
    if index["bm25"] is not None:
        raw_bm25 = index["bm25"].get_scores(query_tokens).tolist()
    else:
        qset = set(query_tokens)
        raw_bm25 = []
        for doc_tokens in index["tokenized_docs"]:
            dset = set(doc_tokens)
            if not dset:
                raw_bm25.append(0.0)
                continue
            raw_bm25.append(len(qset & dset) / len(dset))

    bm25_scores = _minmax([float(x) for x in raw_bm25])

    # True transformer embeddings when available; otherwise SequenceMatcher fallback.
    if index["embed_model"] is not None and index["doc_embeddings"] is not None:
        query_vec = index["embed_model"].encode(
            [user_input], normalize_embeddings=True, convert_to_numpy=True
        )[0].tolist()
        embedding_scores = [
            _cosine_similarity(query_vec, doc_vec) for doc_vec in index["doc_embeddings"]
        ]
        embedding_scores = _minmax(embedding_scores)
    else:
        embedding_scores = [
            SequenceMatcher(None, user_input.lower(), doc.lower()).ratio()
            for doc in docs
        ]
        embedding_scores = _minmax(embedding_scores)

    scored: List[dict] = []
    for i, row in enumerate(rows):
        disease = row.get("disease", "")
        symptoms = row.get("common_symptoms", "")
        description = row.get("description", "")
        precautions = row.get("precautions", "")

        bm25_score = bm25_scores[i] if i < len(bm25_scores) else 0.0
        embedding_score = embedding_scores[i] if i < len(embedding_scores) else 0.0
        combined_score = (0.6 * bm25_score) + (0.4 * embedding_score)

        scored.append(
            {
                "condition": disease,
                "symptoms": symptoms,
                "description": description,
                "precautions": precautions,
                "bm25_score": round(bm25_score, 4),
                "embedding_score": round(embedding_score, 4),
                "combined_score": round(combined_score, 4),
            }
        )

    scored.sort(key=lambda x: x["combined_score"], reverse=True)
    return scored[: max(1, k)]


def format_dataset_answer(match: dict) -> str:
    disease = match.get("disease", "a possible condition")
    description = match.get("description", "").strip()
    precautions = match.get("precautions", "").strip()

    # Select only the most critical parts for a voice response
    parts = [f"Based on your symptoms, this may be related to {disease}."]
    if description:
        # Just the first sentence of the description to keep it snappy
        parts.append(description.split(".")[0] + ".")
    
    if precautions:
        # One or two precautions only
        first_precaution = precautions.split(";")[0].split(",")[0]
        parts.append(f"I recommend: {first_precaution}.")

    parts.append("Note that this is not a diagnosis. Please consult a doctor for a proper evaluation.")

    return " ".join(parts)
