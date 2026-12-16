"""Prépare les offres de data/latest.json pour l'app « Candidatures ».

Produit data/a_importer.json : un document par offre au format de l'app,
avec le score de scoring.py (grille de profil.yaml). Claude relit les
meilleures offres et ajuste le score et le « pourquoi » avant d'écrire dans l'app.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = {"linkedin": "LinkedIn", "indeed": "Indeed", "hellowork": "HelloWork",
       "wttj": "Welcome to the Jungle", "jobteaser": "JobTeaser", "vie": "Autre"}


def slug(s: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
    s = s.replace("œ", "oe").replace("æ", "ae")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:120].strip("-")


def ville(lieu: str | None) -> str:
    return (lieu or "").split(",")[0].strip()


def main(min_score: int = 0):
    from scoring import load_profile, score_offer
    P = load_profile()
    today = dt.date.today().isoformat()
    offres = []
    for f in sorted((ROOT / "data").glob("latest*.json")):  # latest.json (GitHub) + latest_<tag>.json (collecte locale)
        d = json.loads(f.read_text(encoding="utf-8"))
        if d["date"][:10] >= (dt.date.today() - dt.timedelta(days=1)).isoformat():
            offres += d["offres"]
    docs, seen_ids = [], set()
    for o in offres:
        r = score_offer(o, P)  # scoring gratuit du script (profil.yaml)
        typ, dom, sc = r["type"], r["domaine"], r["score"]
        if sc < min_score:
            continue
        v = ville(o.get("lieu"))
        did = slug(f"{o['entreprise']} {o['titre']} {v}")
        if did in seen_ids:
            continue
        seen_ids.add(did)
        docs.append({
            "id": did,
            "data": {
                "entreprise": o["entreprise"], "poste": o["titre"], "type": typ,
                "statut": "Repérée", "score": sc, "pourquoi": "; ".join(r.get("motifs") or []), "notes": "",
                "domaine": dom, "ville": v, "source": SRC.get(o["source"], "Autre"),
                "lien": o["url"], "reperee": today, "publiee": o.get("date_publication") or "",
                "salaire": o.get("salaire") or "",
                "description": (o.get("description") or "")[:2000],
                "prochaine": "À décider" if sc >= 60 else "Ne pas postuler a priori",
                "prochaineDate": "", "postuleLe": "", "cvldm": "", "contacts": [],
                "ajoutePar": "script-score",
                "maj": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        })
    docs.sort(key=lambda d: -d["data"]["score"])
    (ROOT / "data" / "a_importer.json").write_text(json.dumps(docs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(docs)} offres prêtes (pré-score ≥ {min_score})")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
