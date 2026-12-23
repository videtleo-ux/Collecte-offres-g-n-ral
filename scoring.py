"""Scoring gratuit des offres, sans appel à un modèle externe.

score = grille de mots-clés (profil.yaml)  [+ similarité sémantique, optionnelle].
Utilisable seul : python scoring.py data/latest.json
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent


def norm(s: str | None) -> str:
    s = "".join(c for c in unicodedata.normalize("NFKD", (s or "").lower()) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.replace("’", "'"))


def has(text: str, word: str) -> bool:
    w = norm(word)
    if len(w) <= 3 or w.endswith(" "):  # mots courts : frontière de mot
        return re.search(r"(?<![a-z0-9])" + re.escape(w.strip()) + r"(?![a-z0-9])", text) is not None
    return w in text


def load_profile():
    return yaml.safe_load((ROOT / "profil.yaml").read_text(encoding="utf-8"))


TITRES_JUNIOR = ["junior", "jeune diplome", "debutant", "analyst", "associate", "consultant"]


def contract_type(titre: str, contrat: str | None, desc: str = "", P: dict | None = None) -> str:
    """Stage, Alternance, VIE, Graduate, CDD, Freelance, CDI junior, CDI, ou Autre (l'annonce ne le dit pas)."""
    P = P or {}
    t, c = norm(titre), norm(contrat).replace("_", " ").replace("-", " ")
    if re.search(r"\bv\.?i\.?e\b|volontariat", t) or c == "vie":
        return "VIE"
    if re.search(r"alternan|apprenti", t) or re.search(r"alternan|alternating|apprenti", c):
        return "Alternance"
    if re.search(r"\bstage\b|stagiaire|\bintern\b|internship|visiting associate", t) or re.search(r"internship|\bstage\b", c):
        return "Stage"
    if re.search(r"graduate|programme jeunes", t) or "graduate" in c:
        return "Graduate"
    if re.search(r"\bcdd\b", t) or re.search(r"\bcdd\b|^contract$|temporary|fixed term", c):
        return "CDD"
    if "freelance" in t or "freelance" in c:
        return "Freelance"
    if not c and (m := re.search(r"contrat\W{1,3}(cdi|cdd|stage|alternance)\b", desc)):  # « Type de contrat : CDI »
        if m[1] != "cdi":
            return {"cdd": "CDD", "stage": "Stage", "alternance": "Alternance"}[m[1]]
        c = "cdi"
    # un titre de titres_junior n'est « junior » que si rien n'indique un poste confirmé
    experimente = (annees_experience(desc) or 0) > 2 or re.search(r"senior|confirme|experimente|manager|director|directeur|directrice|head of", t)
    if re.search(r"junior|jeunes? diplome|debutant", t) or not experimente and any(has(t, w) for w in P.get("titres_junior", TITRES_JUNIOR)):
        return "CDI junior"
    if re.search(r"\bcdi\b", t) or re.search(r"\bcdi\b|full ?time|permanent", c):
        return "CDI"
    return "Autre"


def score_offer(o: dict, P: dict | None = None) -> dict:
    """o : titre, entreprise, lieu, contrat, description (clés de l'offre collectée)."""
    P = P or load_profile()
    titre, ent = norm(o.get("titre")), norm(o.get("entreprise"))
    desc = norm(o.get("description"))
    lieu = norm(o.get("lieu"))
    head = f"{titre} {ent}"
    full = f"{head} {desc}"
    typ = contract_type(o.get("titre") or "", o.get("contrat"), desc, P)

    # 1. domaine : on cherche d'abord dans le titre, puis dans la description (pondérée).
    #    Chaque famille de profil.yaml > domaine a un libellé, des points et des mots.
    dom_pts, dom = P["domaine"]["autre"], "Autre"
    best = (0, None)
    for key, spec in P["domaine"].items():
        if key == "autre":
            continue
        label = spec.get("libelle") or key.replace("_", " ").capitalize()
        if any(has(head, w) for w in spec["mots"]):
            pts = spec["points"]
        elif any(has(desc, w) for w in spec["mots"][:6]):
            pts = spec["points"] * 0.6
        else:
            continue
        if pts > best[0]:
            best = (pts, label)
    if best[1]:
        dom_pts, dom = best

    # 2. missions (20)
    hits = sum(1 for w in P["missions"]["mots"] if has(full, w))
    mis = min(P["missions"]["max"], hits * 4) if desc else (14 if dom != "Autre" else 5)

    # 3. contrat (15)
    ct = P["contrat"]
    con = ct.get(typ.lower().replace(" ", "_"), ct["autre"])  # « CDI junior » -> cdi_junior

    # 4. structure (15)
    S = P["structure"]
    if any(has(ent, w) for w in S["top"]):
        stru = S["points_top"]
    elif any(has(ent, w) for w in S["grands_groupes"]):
        stru = S["points_groupe"]
    else:
        stru = S["points_autre"]

    # 5. profil (15)
    pf = P["profil"]
    prof = min(pf["max"], 2 * sum(1 for w in pf["mots_plus"] if has(full, w)) + (4 if dom != "Autre" else 0)
               + (4 if any(has(lieu, w) for w in pf["lieux"]) else 1))

    # 6. conditions (5)
    cond = P["conditions"]["max"] if (o.get("salaire") or desc) else 3

    s = dom_pts + mis + con + stru + prof + cond
    motifs = []
    souple = typ in (P.get("types_souples") or [])  # types de contrat où l'on accepte plus de choses
    fort = any(has(titre, w) for w in P.get("fort", []))
    protege = any(has(titre, w) for w in P.get("titres_proteges", []))

    # niveau : au-dessus (« senior ») ou en dessous (« trop_junior ») de ce que l'on cherche
    ans = annees_experience(desc)
    J = P.get("trop_junior") or {}
    if any(has(titre, w) for w in P.get("senior") or []) and not re.search(r"aupres d|assistant|bras droit", titre):
        s -= 25
        motifs.append("poste trop senior")
    elif ans and ans > P.get("experience_max_ans", 2):
        s -= 25
        motifs.append(f"{ans} ans d'expérience demandés")
    elif any(has(titre, w) for w in J.get("mots") or []):
        s -= J.get("penalite", 25)
        motifs.append("poste trop junior")
    elif ans and ans < P.get("experience_min_ans", 0):
        s -= J.get("penalite", 25)
        motifs.append(f"{ans} an{'s' if ans > 1 else ''} d'expérience demandé{'s' if ans > 1 else ''} seulement")

    # types de contrat que l'on ne cherche pas
    T = P.get("types_ecartes") or {}
    if typ in (T.get("types") or []):
        s -= T.get("penalite", 25)
        motifs.append("contrat non précisé" if typ == "Autre" else f"contrat non recherché ({typ})")

    # familles de postes que l'on écarte (sauf types souples et titres protégés)
    F = P.get("familles_ecartees") or {}
    fam = next((k for k, mots in F.items() if k != "penalite" and any(has(titre, w) for w in mots)), None)
    if fam and not souple and not protege:
        s -= F.get("penalite", 20)
        motifs.append(f"famille écartée ({fam.replace('_', ' ')})")

    # début annoncé avant sa disponibilité
    D = P.get("debut_trop_tot")
    if D and D.get("mois") and debut_trop_tot(titre, desc, D["mois"]):
        s -= D["penalite"]
        motifs.append(D.get("motif") or "début trop tôt")

    # villes hors de la zone visée (sauf types souples)
    V = P.get("autres_villes")
    if V and not souple and any(has(f"{titre} {lieu}", w) for w in V["mots"]):
        s -= V["penalite"]
        motifs.append(V.get("motif") or "ville hors zone")

    if any(has(head, w) for w in P["hors_cible"]):
        if souple:
            s -= 10
        else:
            s = s - 15 if fort else min(s, 20)
        motifs.append("hors cible")

    # retours : ressemblance avec les offres déjà gardées ou écartées dans l'app
    ret, voisins = 0.0, []
    if P.get("retours") and not o.get("_sans_retours"):
        from retours import charger
        ret, voisins = charger().ajustement(o.get("titre") or "", o.get("entreprise") or "",
                                            amplitude=P["retours"].get("amplitude", 15),
                                            exclure=o.get("_exclure_retour"))
        s += ret
    s = int(max(0, min(100, round(s))))
    return {"score": s, "domaine": dom, "type": typ, "motifs": motifs, "voisins": voisins,
            "detail": {"domaine": round(dom_pts), "missions": mis, "contrat": con,
                       "structure": stru, "profil": prof, "conditions": cond, "retours": round(ret)}}


MOIS_CTX = r"(?:debut|demarrage|commencement|a partir d[eu']?|des|start(?:ing)?(?: date)?|from|beginning)"


def debut_trop_tot(titre: str, desc: str, mois: list[str]) -> bool:
    """Début annoncé en janvier-mars : dans le titre (« Stage - Janvier 2027 »), ou dans la description
    juste après un mot comme « début », « à partir de », « start »."""
    m = "|".join(re.escape(x) for x in mois)
    if re.search(rf"(?<![a-z])(?:{m})(?![a-z])", titre):
        return True
    return re.search(rf"{MOIS_CTX}\W{{1,3}}(?:le \d{{1,2}} |\d{{1,2}} )?(?:{m})\.?(?![a-z])\W*(?:2027|2026)?", desc) is not None


def annees_experience(desc: str) -> int | None:
    """Nombre d'années d'expérience exigées (« 5 ans d'expérience », « 3+ years of experience »)."""
    best = None
    motifs = [r"(\d{1,2})\s*(?:\+|(?:a|ou|to) \d{1,2}|-\s?\d{1,2})?\s*(?:ans|an|annees|annee|years?)\s+(?:minimum\s+)?"
              r"(?:d'|de |of )(?:\w+ ){0,2}?(?:experience|exp)",
              r"experience (?:[\w']+ ){0,3}?(?:d'au moins|de|minimum|minimum de|of)\s+(\d{1,2})\s*(?:(?:a|ou|to) \d{1,2}\s*)?(?:ans|an|annees|years?)\b"]
    for motif in motifs:
        for m in re.finditer(motif, desc):
            n = int(m.group(1))
            if n < 15:
                best = max(best or 0, n)
    return best


if __name__ == "__main__":
    P = load_profile()
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for o in sorted(data["offres"], key=lambda o: -score_offer(o, P)["score"]):
        r = score_offer(o, P)
        print(r["score"], r["type"], r["domaine"], "|", o["titre"][:70], "|", o["entreprise"])
