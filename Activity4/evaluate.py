"""Evaluate Activity 3's unchanged Top-5 recommender against a judged corpus.

Run from anywhere: python Activity4/evaluate.py
Input: Activity3/corpus.csv, Activity3/recommender.py, ground_truth.csv.
Output: validation.csv, metrics.json, console log, confusion and metric charts.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

HERE = Path(__file__).resolve().parent
ACTIVITY3 = HERE.parent / "Activity3"
sys.path.insert(0, str(ACTIVITY3))
from recommender import Recommender  # noqa: E402; reuse, do not modify

SEED_ID = "IR-01"
TOP_K = 5
PALETTE = {
    "ink": "#213036",
    "teal": "#147C7B",
    "pale": "#E8F2EF",
    "offwhite": "#F8F7F3",
    "orange": "#BE6A3C",
    "gray": "#69797D",
}


def load_judgments(path: Path) -> dict[str, tuple[int, str]]:
    """Read manually judged binary relevance labels for the fixed test need."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"id", "relevant", "reason"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Judgment CSV must contain {sorted(required)}")
        rows = list(reader)
    labels: dict[str, tuple[int, str]] = {}
    for row in rows:
        doc_id = row["id"].strip()
        raw = row["relevant"].strip()
        if doc_id in labels or raw not in {"0", "1"}:
            raise ValueError(f"Duplicate ID or invalid label: {doc_id}")
        labels[doc_id] = (int(raw), row["reason"].strip())
    return labels


def save_charts(matrix: np.ndarray, scores: dict[str, float], out: Path) -> None:
    outfit = HERE / "assets/fonts/Outfit-Regular.ttf"
    if outfit.exists():
        font_manager.fontManager.addfont(str(outfit))
    family = "Outfit" if outfit.exists() else "DejaVu Sans"
    plt.rcParams.update({
        "font.family": family,
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, ax = plt.subplots(figsize=(6.6, 5.1), facecolor=PALETTE["offwhite"])
    ax.set_facecolor(PALETTE["offwhite"])
    ax.imshow(matrix, cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "aster", ["#FFFFFF", "#90C9C0", PALETTE["teal"]]), vmin=0, vmax=31)
    ax.set_xticks([0, 1], ["No", "Yes"])
    ax.set_yticks([0, 1], ["No", "Yes"])
    ax.set_xlabel("Retrieved by Top-5")
    ax.set_ylabel("Ground truth relevant")
    ax.set_title("Confusion matrix  |  37 eligible documents",
                 color=PALETTE["ink"], loc="left", pad=20, fontweight="bold")
    for (i, j), value in np.ndenumerate(matrix):
        name = { (0,0): "TN", (0,1): "FP", (1,0): "FN", (1,1): "TP" }[(i,j)]
        ax.text(j, i, f"{name}\n{value}", ha="center", va="center",
                color="white" if value > 15 else PALETTE["ink"],
                fontsize=16, fontweight="bold")
    for x in [0.5]:
        ax.axhline(x, color="#CFDBD9", lw=1)
        ax.axvline(x, color="#CFDBD9", lw=1)
    fig.tight_layout()
    fig.savefig(out / "confusion_matrix.png", dpi=210, facecolor=fig.get_facecolor())
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 3.5), facecolor=PALETTE["offwhite"])
    ax.set_facecolor(PALETTE["offwhite"])
    names = ["Precision", "Recall", "F1-score"]
    values = [scores[n] for n in names]
    bars = ax.barh(names[::-1], values[::-1],
                   color=[PALETTE["teal"], "#4A9D94", PALETTE["orange"]][::-1],
                   height=.48)
    ax.set_xlim(0, 1.03)
    ax.set_xlabel("Score (0 to 1)")
    ax.set_title("Top-5 quality  |  seed IR-01",
                 color=PALETTE["ink"], loc="left", pad=15, fontweight="bold")
    ax.grid(axis="x", color="#E0E6E3", zorder=0)
    ax.set_axisbelow(True)
    for bar in bars:
        ax.text(bar.get_width() + .018, bar.get_y() + bar.get_height()/2,
                f"{bar.get_width():.2f}", va="center", color=PALETTE["ink"],
                fontweight="bold")
    fig.tight_layout()
    fig.savefig(out / "metrics.png", dpi=210, facecolor=fig.get_facecolor())
    plt.close(fig)


def main() -> None:
    out = HERE / "evidencias"
    out.mkdir(exist_ok=True)
    engine = Recommender(ACTIVITY3 / "corpus.csv")
    labels = load_judgments(HERE / "ground_truth.csv")
    eligible = [doc for doc in engine.documents if doc.id != SEED_ID]
    ids = {doc.id for doc in eligible}
    if set(labels) != ids:
        raise ValueError(
            f"Labels must cover all 37 eligible documents: "
            f"missing={sorted(ids-set(labels))}; extra={sorted(set(labels)-ids)}"
        )

    recommendations = engine.by_id(SEED_ID, top_k=TOP_K)
    retrieved = {item.document.id: item.score for item in recommendations}
    if len(retrieved) != TOP_K:
        raise ValueError("Expected exactly five positive-similarity results")
    y_true = [labels[doc.id][0] for doc in eligible]
    y_pred = [int(doc.id in retrieved) for doc in eligible]
    matrix = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = map(int, matrix.ravel())
    scores = {
        "Precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "Recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "F1-score": float(f1_score(y_true, y_pred, zero_division=0)),
    }
    assert (tn, fp, fn, tp) == (31, 2, 1, 3), "Result changed; review labels/model"

    # Persist the complete audit universe, not only the five returned results.
    with (out / "validation.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "title", "category", "ground_truth_relevant",
                         "retrieved_top5", "cosine_score", "judgment_reason"])
        for doc in eligible:
            writer.writerow([doc.id, doc.title, doc.category, labels[doc.id][0],
                             int(doc.id in retrieved),
                             f"{retrieved[doc.id]:.4f}" if doc.id in retrieved else "",
                             labels[doc.id][1]])
    result = {
        "seed_id": SEED_ID,
        "information_need": "Investigate and remedy the command display freeze after network reconnect",
        "top_k": TOP_K,
        "candidate_documents": len(eligible),
        "excluded_seed": SEED_ID,
        "relevant_documents": [doc.id for doc in eligible if labels[doc.id][0]],
        "retrieved": [
            {"id": r.document.id, "title": r.document.title,
             "score": round(r.score, 4), "relevant": bool(labels[r.document.id][0])}
            for r in recommendations
        ],
        "confusion_matrix": matrix.tolist(),  # rows true [No,Yes], columns retrieved [No,Yes]
        "counts": {"TN": tn, "FP": fp, "FN": fn, "TP": tp},
        "metrics": scores,
    }
    (out / "metrics.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    save_charts(matrix, scores, out)

    print("MAPS Activity 4 | Evaluation of the unchanged Activity 3 recommender")
    print(f"Information need: {result['information_need']}")
    print(f"Seed: {SEED_ID} | Top-K: {TOP_K} | Candidate universe: {len(eligible)}")
    print(f"Excluded seed: {SEED_ID} | Relevant labels: {', '.join(result['relevant_documents'])}")
    print("Rank  ID     Cosine   Relevant  Title")
    for rank, item in enumerate(recommendations, 1):
        doc = item.document
        print(f"{rank:>4}  {doc.id:<5}  {item.score:.4f}   "
              f"{'Yes' if labels[doc.id][0] else 'No ':<8}  {doc.title}")
    print(f"Confusion matrix [[TN, FP], [FN, TP]] = {matrix.tolist()}")
    print(f"TN={tn} FP={fp} FN={fn} TP={tp}")
    for name, value in scores.items():
        print(f"{name}: {value:.4f} ({value:.1%})")
    print("False negatives:", ", ".join(
        doc.id for doc in eligible if labels[doc.id][0] and doc.id not in retrieved
    ))
    print("Saved validation.csv, metrics.json, confusion_matrix.png, metrics.png")


if __name__ == "__main__":
    main()
