"""Repère les doublons d'offres : même poste chez le même employeur, même si l'intitulé ou la raison
sociale varient d'une source à l'autre (« Deloitte (KXIOP) » / « Deloitte France », « H/F », « Stage - »…),
et les annonces relayées par un intermédiaire (Talents Handicap, cabinets de recrutement).
"""
from __future__ import annotations

import re
import unicodedata

RELAIS = ["talents handicap", "targetjobs", "vhr global", "hellowork", "jobteaser", "indeed", "welcome to the jungle",
          "michael page", "page personnel", "robert walters", "hays", "randstad", "adecco"]
MOTS_SOCIETE = set("""groupe group france sa sas sasu se the company co inc ltd llc en et de du des la le
paris holding international global europe services consulting conseil a""".split())
MOTS_TITRE = set("""h f x m n hf fh stage stagiaire intern internship de du des la le les l d et en a au aux pour
un une fin etudes etude d'etudes mois 3 4 5 6 cdi cdd 2026 2027 janvier fevrier mars avril mai juin juillet
aout septembre octobre novembre decembre january february march april may june july august september
october november december jan feb the of and in to for with paris france idf ile defense puteaux
courbevoie f/h h/f tfe pfe offre ref consultant consultante""".split())


def _norm(s: str | None) -> str:
    s = "".join(c for c in unicodedata.normalize("NFKD", (s or "").lower()) if not unicodedata.combining(c))
    return s.replace("’", "'")


def societe(nom: str | None) -> frozenset[str]:
    s = re.sub(r"\(.*?\)|\|.*$|-\s*\d{6,}|\d{6,}", " ", _norm(nom))
    toks = [t for t in re.findall(r"[a-z0-9&]+", s) if t not in MOTS_SOCIETE and len(t) > 1]
    return frozenset(toks[:3])


def titre(t: str | None) -> frozenset[str]:
    s = _norm(t)
    s = re.sub(r"\b[hfxmn]\s*/\s*[hfxmn](\s*/\s*[hfxmn])?\b", " ", s)
    return frozenset(w for w in re.findall(r"[a-z0-9&+]+", s) if w not in MOTS_TITRE and len(w) > 1)


def contrat(poste: str | None, type_offre: str | None = None) -> str | None:
    """Nature du contrat quand elle est sûre : un stage et un CDI au même intitulé sont deux offres."""
    t = _norm(poste)
    if type_offre in ("Stage", "Alternance", "VIE"):
        return type_offre
    if re.search(r"alternan|apprenti", t):
        return "Alternance"
    if re.search(r"\bv\.?i\.?e\b|volontariat", t):
        return "VIE"
    if re.search(r"\bstage\b|stagiaire|\bintern\b|internship", t):
        return "Stage"
    if type_offre == "CDI" or re.search(r"\bcdi\b|junior|confirme|senior", t):
        return "CDI"
    return None


def relais(nom: str | None) -> bool:
    n = _norm(nom)
    return any(r in n for r in RELAIS)


def _meme_societe(a: frozenset, b: frozenset) -> bool:
    return bool(a) and bool(b) and (a <= b or b <= a)


def _proches(a: frozenset, b: frozenset, seuil: float) -> bool:
    if not a or not b:
        return False
    inter = len(a & b)
    return inter / len(a | b) >= seuil or (min(len(a), len(b)) >= 3 and inter / min(len(a), len(b)) >= 0.9)


def _lien(l: str) -> str:
    """Lien normalisé : on garde la requête pour Indeed (viewjob?jk=…), on l'enlève ailleurs."""
    l = (l or "").strip()
    if "indeed." not in l:
        l = l.split("?")[0]
    return l.rstrip("/")


class Index:
    """Offres déjà connues (base de l'app + offres du lot déjà retenues)."""

    def __init__(self):
        self.items: list[tuple[frozenset, frozenset, str, str, str | None]] = []
        self.liens: set[str] = set()

    def ajoute(self, entreprise: str | None, poste: str | None, lien: str | None = None, ref: str = "",
               type_offre: str | None = None):
        self.items.append((societe(entreprise), titre(poste), ref, entreprise or "", contrat(poste, type_offre)))
        if lien:
            self.liens.add(_lien(lien))

    def doublon(self, entreprise: str | None, poste: str | None, lien: str | None = None,
                type_offre: str | None = None) -> str | None:
        """Renvoie la référence de l'offre déjà connue, ou None."""
        if lien and _lien(lien) in self.liens:
            return "même lien"
        s, t, c = societe(entreprise), titre(poste), contrat(poste, type_offre)
        est_relais = relais(entreprise)
        for s2, t2, ref, ent2, c2 in self.items:
            if c and c2 and c != c2:
                continue
            if _meme_societe(s, s2) and _proches(t, t2, 0.75):
                return ref
            # annonce relayée : le titre seul suffit, mais il doit être presque identique
            if (est_relais or relais(ent2)) and _proches(t, t2, 0.85):
                return ref
        return None
