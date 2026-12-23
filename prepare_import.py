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


def main(min_score: int = 0, base: str | None = None, max_offres: int | None = None):
    """min_score : score minimal ; base : export de la collection « offres » de l'app, qui sert à écarter
    les offres déjà suivies et à rafraîchir les retours ; max_offres : nombre maximal d'offres."""
    import retours
    from doublons import Index
    if base:  # les tris du jour servent tout de suite au score
        retours.export(base)
        retours.charger.cache_clear()
    from scoring import load_profile, score_offer
    P = load_profile()
    today = dt.date.today().isoformat()
    offres = []
    for f in sorted((ROOT / "data").glob("latest*.json")):  # latest.json (GitHub) + latest_<tag>.json (collecte locale)
        d = json.loads(f.read_text(encoding="utf-8"))
        if d["date"][:10] >= (dt.date.today() - dt.timedelta(days=1)).isoformat():
            offres += d["offres"]
    connues = Index()
    if base:
        for x in retours.lire_offres(base):
            connues.ajoute(x.get("entreprise"), x.get("poste"), x.get("lien"),
                           f"{x.get('entreprise')} : {x.get('poste')}", x.get("type"))
    scored = sorted(((score_offer(o, P), o) for o in offres), key=lambda t: -t[0]["score"])
    docs, seen_ids, stats = [], set(), {"sous le seuil": 0, "doublons": 0, "au-delà du plafond": 0}
    for r, o in scored:
        typ, dom, sc = r["type"], r["domaine"], r["score"]
        if sc < min_score:
            stats["sous le seuil"] += 1
            continue
        v = ville(o.get("lieu"))
        did = slug(f"{o['entreprise']} {o['titre']} {v}")
        if did in seen_ids or connues.doublon(o["entreprise"], o["titre"], o["url"], typ):
            stats["doublons"] += 1
            continue
        if max_offres and len(docs) >= max_offres:
            stats["au-delà du plafond"] += 1
            continue
        seen_ids.add(did)
        connues.ajoute(o["entreprise"], o["titre"], o["url"], did, typ)  # doublons entre sources du même jour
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
    (ROOT / "data" / "a_importer.json").write_text(json.dumps(docs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(offres)} offres collectées, {len(docs)} prêtes (score ≥ {min_score}"
          + (f", {max_offres} max" if max_offres else "") + ") ; écartées : "
          + ", ".join(f"{n} {k}" for k, n in stats.items()))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("min_score", nargs="?", type=int, default=0)
    ap.add_argument("--base", help="export des offres de l'app (db_query as_file, ou bouton Sauvegarder)")
    ap.add_argument("--max", type=int, dest="max_offres", help="nombre maximal d'offres à importer")
    a = ap.parse_args()
    main(a.min_score, a.base, a.max_offres)
