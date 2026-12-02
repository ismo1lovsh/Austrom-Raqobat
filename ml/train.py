"""Murojaatlarni tasniflash modelini o'qitish.

Uchta vazifa, har biri alohida model:
  organ     — qaysi idoraga yo'naltirish (SES / SOLIQ / RAQOBAT / OZSTANDART)
  tur       — muammo turi (12 ta)
  jiddiylik — past / o'rta / yuqori

Yondashuv: TF-IDF (so'z 1-2 gram + belgi 2-5 gram, imlo xatolari va
apostrofsiz yozuvga chidamli) + Logistic Regression (ehtimollik beradi,
tushuntirish uchun eng muhim so'zlarni ko'rsatish mumkin).
Baholash: 80/20 stratifikatsiyalangan bo'linma, accuracy, macro-F1, xatolar matritsasi.
"""
import csv
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from textnorm import norm  # noqa: E402

TASKS = ["organ", "tur", "jiddiylik"]


def pipe():
    feats = FeatureUnion([
        ("w", TfidfVectorizer(preprocessor=norm, ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        ("c", TfidfVectorizer(preprocessor=norm, analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True, max_features=40000)),
    ])
    return Pipeline([("f", feats), ("m", LogisticRegression(max_iter=3000, C=6, class_weight="balanced"))])


def main():
    rows = list(csv.DictReader(open(ROOT / "data" / "complaints_synth.csv", encoding="utf-8")))
    X = [r["matn"] for r in rows]
    idx = np.arange(len(rows))
    tr, te = train_test_split(idx, test_size=0.2, random_state=42, stratify=[r["tur"] for r in rows])
    models, metrics = {}, {"n_train": int(len(tr)), "n_test": int(len(te)), "trained_at": time.strftime("%Y-%m-%d %H:%M"),
                           "method": "TF-IDF (so'z + belgi n-gram) + Logistic Regression", "tasks": {}}
    for task in TASKS:
        y = np.array([r[task] for r in rows])
        m = pipe().fit([X[i] for i in tr], y[tr])
        pred = m.predict([X[i] for i in te])
        labels = sorted(set(y))
        rep = classification_report(y[te], pred, labels=labels, output_dict=True, zero_division=0)
        metrics["tasks"][task] = {
            "accuracy": round(float(accuracy_score(y[te], pred)), 4),
            "f1_macro": round(float(f1_score(y[te], pred, average="macro")), 4),
            "labels": labels,
            "confusion": confusion_matrix(y[te], pred, labels=labels).tolist(),
            "per_class": {k: {"precision": round(v["precision"], 3), "recall": round(v["recall"], 3), "f1": round(v["f1-score"], 3),
                              "support": int(v["support"])} for k, v in rep.items() if k in labels},
        }
        # ishlab chiqarish uchun butun ma'lumotda qayta o'qitamiz
        models[task] = pipe().fit(X, y)
        print(f"{task:10s} acc={metrics['tasks'][task]['accuracy']:.3f}  macroF1={metrics['tasks'][task]['f1_macro']:.3f}")
    # 4-model: mantiqiy tekshiruv (asosli / arzimas / tegishli_emas)
    vr = list(csv.DictReader(open(ROOT / "data" / "validity_synth.csv", encoding="utf-8")))
    VX, Vy = [r["matn"] for r in vr], np.array([r["asos"] for r in vr])
    vtr, vte = train_test_split(np.arange(len(vr)), test_size=0.2, random_state=42, stratify=Vy)
    m = pipe().fit([VX[i] for i in vtr], Vy[vtr]); pred = m.predict([VX[i] for i in vte]); labels = sorted(set(Vy))
    metrics["tasks"]["asos"] = {"accuracy": round(float(accuracy_score(Vy[vte], pred)), 4), "f1_macro": round(float(f1_score(Vy[vte], pred, average="macro")), 4),
                                "labels": labels, "confusion": confusion_matrix(Vy[vte], pred, labels=labels).tolist(), "per_class": {}}
    models["asos"] = pipe().fit(VX, Vy)
    print(f"{'asos':10s} acc={metrics['tasks']['asos']['accuracy']:.3f}  macroF1={metrics['tasks']['asos']['f1_macro']:.3f}")
    joblib.dump(models, ROOT / "ml" / "model.joblib", compress=3)
    json.dump(metrics, open(ROOT / "ml" / "metrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
