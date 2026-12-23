"""Retours : les offres gardées ou écartées dans l'app « Candidatures ».

1. Export : python retours.py export <fichier>
   <fichier> = la collection « offres » de l'app (db_query avec as_file, une ligne JSON par
   document, une liste JSON, ou le fichier du bouton « Sauvegarder » de l'app). Écrit data/retours.json (titre, entreprise, type, tri).
2. Score : retours_ajustement(offre) compare le titre d'une nouvelle offre à ceux déjà
   triés (TF-IDF sur les mots du titre, sans service externe) et renvoie un bonus ou un
   malus : positif si elle ressemble à ce que l'on garde, négatif si elle ressemble à ce que l'on écarte.
"""
from __future__ import annotations

import json
import math
import re
import sys
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FICHIER = ROOT / "data" / "retours.json"

# poids de chaque décision : garder = +1, plus tard = +0,5, écarter = -1
POIDS_TRI = {"gardée": 1.0, "plus tard": 0.5, "écartée": -1.0}
VIDES = set("""de du des la le les l d et en a au aux pour un une h f x m hf fh stage stagiaire intern
internship alternance cdi cdd 2026 2027 2028 mois 6 fin etudes etude the of and in to for with paris france""".split())


def mots(titre: str) -> list[str]:
    t = "".join(c for c in unicodedata.normalize("NFKD", (titre or "").lower()) if not unicodedata.combining(c))
    toks = [w for w in re.findall(r"[a-z0-9&]+", t) if w not in VIDES and len(w) > 1]
    return toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]


def _vecteur(toks: list[str], idf: dict[str, float]) -> dict[str, float]:
    tf = Counter(toks)
    v = {w: n * idf.get(w, idf["_max"]) for w, n in tf.items()}
    norme = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {w: x / norme for w, x in v.items()}


def _cos(a: dict, b: dict) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


class Retours:
    def __init__(self, items: list[dict]):
        self.items = [r for r in items if r.get("tri") in POIDS_TRI and r.get("titre")]
        docs = [mots(r["titre"]) for r in self.items]
        df = Counter(w for d in docs for w in set(d))
        n = len(docs) or 1
        self.idf = {w: math.log((1 + n) / (1 + k)) + 1 for w, k in df.items()}
        self.idf["_max"] = math.log(1 + n) + 1
        self.vecs = [_vecteur(d, self.idf) for d in docs]
        # les écartées sont plus nombreuses : on équilibre les deux camps
        pos = sum(1 for r in self.items if POIDS_TRI[r["tri"]] > 0) or 1
        neg = sum(1 for r in self.items if POIDS_TRI[r["tri"]] < 0) or 1
        self.equilibre = {True: (pos + neg) / (2 * pos), False: (pos + neg) / (2 * neg)}

    def ajustement(self, titre: str, entreprise: str = "", k: int = 7, seuil: float = 0.2,
                   amplitude: float = 15.0, exclure: int | None = None) -> tuple[float, list[str]]:
        """Bonus/malus entre -amplitude et +amplitude, et les offres voisines qui l'expliquent."""
        if not self.items:
            return 0.0, []
        v = _vecteur(mots(titre), self.idf)
        sims = sorted(((_cos(v, w), i) for i, w in enumerate(self.vecs) if i != exclure), reverse=True)[:k]
        sims = [(s, i) for s, i in sims if s >= seuil]
        if not sims:
            return 0.0, []
        num = den = 0.0
        for s, i in sims:
            p = POIDS_TRI[self.items[i]["tri"]]
            w = s * self.equilibre[p > 0]
            num += w * p
            den += w
        # confiance : plus les voisins sont proches, plus l'ajustement compte
        conf = min(1.0, sims[0][0] / 0.6)
        voisins = [f"{self.items[i]['tri']} : {self.items[i]['titre'][:60]}" for _, i in sims[:3]]
        return amplitude * conf * num / den, voisins


@lru_cache(maxsize=1)
def charger() -> Retours:
    items = json.loads(FICHIER.read_text(encoding="utf-8")) if FICHIER.exists() else []
    return Retours(items)


def lire_offres(chemin: str) -> list[dict]:
    """Offres de l'app, depuis un export (liste ou une ligne par document) ou une sauvegarde de l'app."""
    brut = Path(chemin).read_text(encoding="utf-8").strip()
    try:
        obj = json.loads(brut)
    except json.JSONDecodeError:  # une ligne par document, éventuellement précédée d'un avertissement
        obj = [json.loads(l[l.index("{"):]) for l in brut.splitlines() if "{" in l]
    if isinstance(obj, dict):
        obj = list(obj["offres"].values()) if isinstance(obj.get("offres"), dict) else obj.get("offres") or [obj]
    return [d.get("data", d) for d in obj]


def export(chemin: str) -> None:
    out = []
    for x in lire_offres(chemin):
        if x.get("tri") in POIDS_TRI and not x.get("triAuto"):  # triAuto : nettoyage automatique, pas un choix de la personne
            out.append({"titre": x.get("poste") or x.get("titre"), "entreprise": x.get("entreprise"),
                        "type": x.get("type"), "tri": x["tri"], "source": x.get("source"),
                        "reperee": x.get("reperee")})
    out.sort(key=lambda r: (r.get("reperee") or "", r["entreprise"] or "", r["titre"] or ""))
    FICHIER.parent.mkdir(exist_ok=True)
    FICHIER.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(out)} décisions enregistrées dans {FICHIER.relative_to(ROOT)} : {dict(Counter(r['tri'] for r in out))}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "export":
        export(sys.argv[2])
    else:
        print(__doc__)
