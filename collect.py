"""Collecte quotidienne d'offres d'emploi (recherches définies dans config.yaml).

Sources : LinkedIn, Indeed (via JobSpy) ; HelloWork, Welcome to the Jungle et JobTeaser
via Apify (ces sites refusent les serveurs GitHub). Les anciennes voies directes
(HelloWork JobSpy, WTTJ Algolia, JobTeaser, VIE Business France) restent désactivables.

Sorties :
  data/latest.json          nouvelles offres du jour (jamais vues avant)
  data/history/AAAA-MM-JJ.json  archive du jour
  data/seen.json            identifiants déjà collectés (déduplication)
  data/run_report.json      état de chaque source (ok / erreur / nb offres)
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import traceback
from pathlib import Path
from urllib.parse import quote, urlencode

import requests
import yaml

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
NOW = dt.datetime.now(dt.timezone.utc)


# --------------------------------------------------------------------------
# Format commun d'une offre
# --------------------------------------------------------------------------
def offer(source, title, company, url, location=None, contract=None,
          date_posted=None, description=None, salary=None, query=None):
    url = (url or "").split("?")[0] if source != "indeed" else (url or "")
    key = hashlib.sha1(
        f"{(company or '').lower().strip()}|{(title or '').lower().strip()}".encode()
    ).hexdigest()[:16]
    return {
        "id": key,
        "source": source,
        "titre": (title or "").strip(),
        "entreprise": (company or "").strip(),
        "lieu": location,
        "contrat": contract,
        "date_publication": str(date_posted)[:10] if date_posted else None,
        "url": url,
        "salaire": salary,
        "description": (description or "")[:4000] or None,
        "requete": query,
        "collecte_le": NOW.date().isoformat(),
    }


def session():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "fr-FR,fr;q=0.9"})
    return s


# --------------------------------------------------------------------------
# LinkedIn, Indeed, HelloWork via JobSpy
# --------------------------------------------------------------------------
def jobspy_source(site, cfg):
    from jobspy import scrape_jobs

    out = []
    # HelloWork exige tous les mots de la requête : il a ses propres requêtes courtes (config.yaml)
    site_cfg = cfg.get(site) or {}
    queries = site_cfg.get("queries") or cfg["queries"]
    pairs = [(loc, q) for loc in cfg["locations"] for q in queries]
    for extra in cfg.get("locations_extra") or []:
        pairs += [(extra["location"], q) for q in (site_cfg.get("queries") or extra["queries"])]
    if True:
        for loc, q in pairs:
            kwargs = dict(
                site_name=[site], search_term=q, location=loc,
                results_wanted=cfg["results_per_query"],
                hours_old=site_cfg.get("hours_old") or cfg["hours_old"], verbose=0,
            )
            if site == "indeed":
                kwargs["country_indeed"] = "France"
            if site == "hellowork":
                kwargs["fetch_description"] = True  # peu d'offres : on peut lire les annonces
            try:
                df = scrape_jobs(**kwargs)
            except Exception as e:  # une requête qui échoue n'arrête pas la source
                print(f"  [{site}] '{q}' : {e}", file=sys.stderr)
                continue
            if site == "hellowork":
                print(f"  [hellowork] {loc} / '{q}' : {len(df)} offres")
            for r in df.to_dict("records"):
                sal = None
                if r.get("min_amount") == r.get("min_amount") and r.get("min_amount"):
                    sal = f"{r.get('min_amount')}-{r.get('max_amount')} {r.get('currency') or ''} {r.get('interval') or ''}".strip()
                jt = r.get("job_type")
                out.append(offer(
                    site, r.get("title"), r.get("company"),
                    r.get("job_url_direct") if site == "hellowork" and r.get("job_url_direct") else r.get("job_url"),
                    location=r.get("location"),
                    contract=str(jt) if jt == jt and jt else None,
                    date_posted=r.get("date_posted") if r.get("date_posted") == r.get("date_posted") else None,
                    description=r.get("description") if isinstance(r.get("description"), str) else None,
                    salary=sal, query=q,
                ))
            time.sleep(4 if site == "linkedin" else 2)
    return out


# --------------------------------------------------------------------------
# Welcome to the Jungle : index Algolia public utilisé par le site
# --------------------------------------------------------------------------
WTTJ_DEFAULT = {"app": "CSEKHVMS53", "index": "wttj_jobs_production_fr"}


def wttj_keys(s):
    html = s.get("https://www.welcometothejungle.com/fr/jobs", timeout=30).text
    app = re.search(r'ALGOLIA_APPLICATION_ID["\']?\s*[:=]\s*["\']([A-Z0-9]{8,})', html)
    key = re.search(r'ALGOLIA_API_KEY_CLIENT["\']?\s*[:=]\s*["\']([a-f0-9]{32})', html)
    idx = re.search(r'ALGOLIA_JOBS_INDEX(?:_FR)?["\']?\s*[:=]\s*["\']([\w-]+)', html)
    if not key:
        raise RuntimeError("clé Algolia introuvable dans la page WTTJ")
    return {
        "app": app.group(1) if app else WTTJ_DEFAULT["app"],
        "key": key.group(1),
        "index": idx.group(1) if idx else WTTJ_DEFAULT["index"],
    }


def wttj(cfg):
    s = session()
    k = wttj_keys(s)
    url = f"https://{k['app'].lower()}-dsn.algolia.net/1/indexes/*/queries"
    headers = {
        "X-Algolia-Application-Id": k["app"],
        "X-Algolia-API-Key": k["key"],
        "Referer": "https://www.welcometothejungle.com/",
        "Origin": "https://www.welcometothejungle.com",
    }
    since = int((NOW - dt.timedelta(hours=cfg["hours_old"])).timestamp())
    contracts = [f"contract_type:{c}" for c in cfg["wttj_contracts"]]
    out = []
    for q in cfg["queries"]:
        params = urlencode({
            "query": q, "hitsPerPage": cfg["results_per_query"],
            "facetFilters": json.dumps([contracts, ["offices.country_code:FR"]]),
            "numericFilters": json.dumps([f"published_at_timestamp>={since}"]),
        })
        r = s.post(url, headers=headers, timeout=30,
                   json={"requests": [{"indexName": k["index"], "params": params}]})
        r.raise_for_status()
        for h in r.json()["results"][0]["hits"]:
            org = h.get("organization") or {}
            office = (h.get("offices") or [{}])[0]
            link = f"https://www.welcometothejungle.com/fr/companies/{org.get('slug')}/jobs/{h.get('slug')}"
            out.append(offer(
                "wttj", h.get("name"), org.get("name"), link,
                location=", ".join(x for x in [office.get("city"), office.get("country")] if x),
                contract=h.get("contract_type"), date_posted=h.get("published_at"),
                description=h.get("summary") or h.get("profile"),
                salary=(f"{h.get('salary_minimum')}-{h.get('salary_maximum')} {h.get('salary_currency') or ''}"
                        if h.get("salary_minimum") else None),
                query=q,
            ))
        time.sleep(1)
    return out


# --------------------------------------------------------------------------
# JobTeaser : pages de recherche publiques (sans compte)
# --------------------------------------------------------------------------
def _walk(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def jobteaser(cfg):
    s = session()
    out = []
    for q in cfg["queries"]:
        for c in cfg["jobteaser_contracts"]:
            url = f"https://www.jobteaser.com/fr/job-offers?q={quote(q)}&contract={c}&location=France"
            r = s.get(url, timeout=30)
            if r.status_code in (403, 429) or "captcha" in r.text.lower()[:5000]:
                raise RuntimeError(f"JobTeaser bloque la collecte (HTTP {r.status_code})")
            r.raise_for_status()
            m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S)
            found = 0
            if m:
                for d in _walk(json.loads(m.group(1))):
                    title = d.get("title") or d.get("name")
                    comp = d.get("company") or d.get("organization") or {}
                    cname = comp.get("name") if isinstance(comp, dict) else comp
                    link = d.get("url") or d.get("path") or (
                        f"/fr/job-offers/{d['slug']}" if d.get("slug") and cname else None)
                    if title and cname and link and ("contract" in d or "contract_type" in d or "slug" in d):
                        if link.startswith("/"):
                            link = "https://www.jobteaser.com" + link
                        out.append(offer("jobteaser", title, cname, link,
                                         location=str(d.get("location") or d.get("locations") or "")[:120] or None,
                                         contract=c, date_posted=d.get("published_at") or d.get("publishedAt"),
                                         query=q))
                        found += 1
            if not found:  # repli : données JSON-LD
                for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', r.text, re.S):
                    for d in _walk(json.loads(blk)):
                        if d.get("@type") == "JobPosting":
                            out.append(offer("jobteaser", d.get("title"),
                                             (d.get("hiringOrganization") or {}).get("name"),
                                             d.get("url"), contract=c,
                                             date_posted=d.get("datePosted"), query=q))
            time.sleep(3)
    return out


# --------------------------------------------------------------------------
# VIE : Business France (mon-vie-via)
# --------------------------------------------------------------------------
def vie_business_france(cfg):
    s = session()
    url = "https://civiweb-api-prd.azurewebsites.net/api/Offers/search"
    out = []
    for q in {"stratégie", "strategy", "transformation", "business analyst", "consulting"}:
        body = {"limit": 50, "skip": 0, "query": q, "missionsTypesIds": ["1"],
                "gerographicZones": [], "countriesIds": [], "studiesLevelId": [],
                "companiesSizes": [], "specializationsIds": [], "entreprisesIds": [0],
                "missionStartDate": None}
        r = s.post(url, json=body, timeout=30,
                   headers={"Origin": "https://mon-vie-via.businessfrance.fr",
                            "Referer": "https://mon-vie-via.businessfrance.fr/"})
        r.raise_for_status()
        for d in r.json().get("result", []):
            created = d.get("creationDate") or d.get("startBroadcastDate")
            if created and created[:10] < (NOW - dt.timedelta(days=7)).date().isoformat():
                continue
            out.append(offer(
                "vie", d.get("missionTitle"), d.get("organizationName"),
                f"https://mon-vie-via.businessfrance.fr/offres/{d.get('id')}",
                location=", ".join(x for x in [d.get("cityName"), d.get("countryName")] if x),
                contract="vie", date_posted=created,
                description=d.get("missionDescription"), query=q,
            ))
        time.sleep(1)
    return out



# --------------------------------------------------------------------------
# JobTeaser via Apify (offres publiques, crédit gratuit de 5 $/mois)
# --------------------------------------------------------------------------
def _get(d, *path):
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _apify_run(actor, body, max_items, max_usd, token):
    url = (f"https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"
           f"?maxItems={max_items}&maxTotalChargeUsd={max_usd:.3f}&timeout=280")
    r = requests.post(url, json=body, timeout=300, headers={"Authorization": f"Bearer {token}"})
    if r.status_code >= 400:
        m = re.search(r"run ID: (\w+)", r.text)
        if m:  # journal du run Apify pour comprendre l'échec
            log = requests.get(f"https://api.apify.com/v2/actor-runs/{m.group(1)}/log",
                               headers={"Authorization": f"Bearer {token}"}, timeout=30).text
            print("---- journal Apify (fin) ----\n" + log[-3000:], file=sys.stderr)
        raise RuntimeError(f"Apify HTTP {r.status_code} : {r.text[:400]}")
    return r.json()


def apify_usage(token):
    """Consommation Apify du mois (USD) et plafond du plan gratuit."""
    r = requests.get("https://api.apify.com/v2/users/me/limits", headers={"Authorization": f"Bearer {token}"}, timeout=30)
    d = r.json().get("data", {})
    return d.get("current", {}).get("monthlyUsageUsd") or 0.0, d.get("limits", {}).get("maxMonthlyUsageUsd") or 5.0


def apify_jobteaser(cfg):
    """JobTeaser public via l'acteur shahidirfan (avec descriptions). Budget protégé."""
    a = cfg["apify_jobteaser"]
    token = _apify_token_budget("JobTeaser", a)
    items = []
    for q in a["queries"]:
        body = {"keyword": q, "location": "France", "language": "fr",
                "posted_within": a["posted_within"], "results_wanted": a["par_recherche"]}
        got = _apify_run(a["actor"], body, a["par_recherche"], a["max_usd_par_recherche"], token)
        print(f"  [apify] '{q}' : {len(got)} offres")
        items += got
    skip = set(a.get("types_exclus", []))
    out = []
    for d in items:
        if (d.get("job_type_code") or "") in skip or not d.get("title"):
            continue
        out.append(offer("jobteaser", d.get("title"), d.get("company"), d.get("job_url"),
                         location=d.get("location"), contract=d.get("job_type"),
                         date_posted=d.get("date_posted"), salary=d.get("salary"),
                         description=d.get("description_text"), query="apify"))
    return out


# --------------------------------------------------------------------------
def _apify_token_budget(nom, a):
    """Jeton Apify, et arrêt de la source si le crédit du mois est presque consommé."""
    token = (os.environ.get("APIFY_TOKEN") or "").strip()
    if not token:
        raise RuntimeError("APIFY_TOKEN absent (secret GitHub à ajouter)")
    used, cap = apify_usage(token)
    if used >= cap * a["stop_a_pct_du_credit"] / 100:
        raise RuntimeError(f"Crédit Apify presque épuisé ({used:.2f} $ sur {cap:.0f} $) : {nom} suspendu")
    return token


def apify_wttj(cfg):
    """Welcome to the Jungle via Apify (acteur logiover), France uniquement. Budget protégé.

    L'acteur rend les offres de la plus récente à la plus ancienne mais ne filtre ni la date
    ni le lieu : on lit les N plus récentes de chaque requête courte, puis on garde
    les offres françaises de moins de hours_old (seen.json écarte celles déjà vues).
    """
    a = cfg["apify_wttj"]
    token = _apify_token_budget("WTTJ", a)
    since = (NOW - dt.timedelta(hours=a.get("hours_old") or cfg["hours_old"])).date().isoformat()
    queries = a["queries"] if isinstance(a["queries"], dict) else {q: a.get("max_jobs", 10) for q in a["queries"]}
    items = []
    for q, n in queries.items():
        body = {"query": q, "language": "fr", "contractTypes": a["contracts"],
                "maxJobs": n, "fetchJobDetails": True}
        if a.get("experience_max") is not None:
            body["experienceMax"] = a["experience_max"]
        # 0,0025 $ par offre : plafond calculé sur le nombre d'offres demandé
        got = _apify_run(a["actor"], body, n, 0.0025 * n + 0.005, token)
        print(f"  [apify wttj] '{q}' : {len(got)} offres reçues")
        for d in got:
            d["_requete"] = q
        items += got
    out, hors_fr, vieilles = [], 0, 0
    for d in items:
        offices = d.get("offices") or []
        if offices and not any((o or {}).get("countryCode") == "FR" for o in offices):
            hors_fr += 1
            continue  # hors France
        if (d.get("publishedAt") or "9999")[:10] < since:
            vieilles += 1
            continue
        o0 = offices[0] if offices else {}
        desc = re.sub(r"<[^>]+>", " ", d.get("description") or "")
        out.append(offer("wttj", d.get("title"), d.get("companyName"), d.get("url"),
                         location=", ".join(x for x in [o0.get("city"), o0.get("country")] if x) or None,
                         contract=d.get("contractType"), date_posted=d.get("publishedAt"),
                         description=re.sub(r"\s+", " ", desc).strip(), query=f"apify wttj : {d['_requete']}"))
    print(f"  [apify wttj] {len(items)} reçues, {hors_fr} hors France, {vieilles} trop anciennes, {len(out)} gardées")
    return out


def apify_hellowork(cfg):
    """HelloWork via Apify (acteur dami_studio) : le site refuse les serveurs GitHub (Cloudflare).

    Un run par lieu avec toutes ses requêtes, triées par date et limitées à posted_within.
    """
    a = cfg["apify_hellowork"]
    token = _apify_token_budget("HelloWork", a)
    out = []
    for lieu in a["lieux"]:
        body = {"searchQueries": lieu["queries"], "location": lieu["location"],
                "contractTypes": a["contracts"], "postedWithin": a["posted_within"],
                "sortBy": "date", "maxItems": a["max_par_lieu"],
                "includeDetails": True, "includeDescription": True}
        if lieu.get("radius_km"):
            body["radiusKm"] = lieu["radius_km"]
        try:
            got = _apify_run(a["actor"], body, a["max_par_lieu"], a["max_usd_par_lieu"], token)
        except Exception as e:  # un lieu en échec n'arrête pas les autres
            print(f"  [apify hellowork] {lieu['location']} : {e}", file=sys.stderr)
            continue
        par_q = {}
        for d in got:
            par_q[d.get("searchQuery")] = par_q.get(d.get("searchQuery"), 0) + 1
            desc = " ".join(x for x in [d.get("descriptionText"), d.get("requirementsText")] if x)
            out.append(offer("hellowork", d.get("title"), d.get("companyName"), d.get("jobUrl"),
                             location=d.get("locationLabel") or d.get("city"),
                             contract=d.get("contractType"), date_posted=d.get("postedAt"),
                             description=re.sub(r"\s+", " ", desc).strip() or None,
                             salary=d.get("salaryText"),
                             query=f"apify hellowork : {d.get('searchQuery')} ({lieu['location']})"))
        print(f"  [apify hellowork] {lieu['location']} : {len(got)} offres {par_q}")
    return out


# Descriptions LinkedIn : récupérées seulement pour les offres nouvelles
# --------------------------------------------------------------------------
def linkedin_descriptions(offers, max_n=45):
    from bs4 import BeautifulSoup
    s = session()
    done = 0
    for o in offers:
        if o["source"] != "linkedin" or o.get("description"):
            continue
        m = re.search(r"/jobs/view/(?:[^/?]*-)?(\d+)", o["url"])
        if not m or done >= max_n:
            continue
        try:
            url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{m.group(1)}"
            r = s.get(url, timeout=20)
            if r.status_code == 429:  # LinkedIn limite le débit : on attend 90 s puis on réessaie une fois
                print("  [linkedin] 429 : pause 90 s", file=sys.stderr)
                time.sleep(90)
                r = s.get(url, timeout=20)
            if r.status_code == 429:
                print("  [linkedin] 429 persistant : arrêt des descriptions", file=sys.stderr)
                break
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            box = soup.select_one("div.show-more-less-html__markup") or soup.select_one("div.description__text")
            if box:
                o["description"] = re.sub(r"\s+", " ", box.get_text(" ", strip=True))[:4000]
                done += 1
        except Exception as e:
            print(f"  [linkedin] description {m.group(1)} : {e}", file=sys.stderr)
        time.sleep(6)
    print(f"  [linkedin] {done} descriptions récupérées")

# --------------------------------------------------------------------------
def main():
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    runners = {
        "linkedin": lambda: jobspy_source("linkedin", cfg),
        "indeed": lambda: jobspy_source("indeed", cfg),
        "hellowork": lambda: jobspy_source("hellowork", cfg),
        "wttj": lambda: wttj(cfg),
        "jobteaser": lambda: jobteaser(cfg),
        "vie_business_france": lambda: vie_business_france(cfg),
        "apify_jobteaser": lambda: apify_jobteaser(cfg),
        "apify_wttj": lambda: apify_wttj(cfg),
        "apify_hellowork": lambda: apify_hellowork(cfg),
    }
    only = set(sys.argv[1:])
    report, offers = {}, []
    for name, run in runners.items():
        if only:
            if name not in only:
                continue
        elif not cfg["sources"].get(name):
            continue
        t = time.time()
        try:
            got = run()
            report[name] = {"statut": "ok", "offres": len(got)}
            offers += got
        except Exception as e:
            report[name] = {"statut": "erreur", "erreur": str(e)[:300]}
            traceback.print_exc()
        report[name]["secondes"] = round(time.time() - t)
        print(name, report[name])

    tag = os.environ.get("COLLECT_TAG", "")
    sfx = f"_{tag}" if tag else ""
    excl = [w.lower() for w in cfg.get("exclude_title_words", [])]
    seen_path = DATA / f"seen{sfx}.json"
    seen = set(json.loads(seen_path.read_text(encoding="utf-8"))) if seen_path.exists() else set()
    seen_all = set(seen)
    if os.environ.get("COLLECT_FRESH") == "1":  # test : on ignore l'historique pour le tri, mais on le garde en mémoire
        seen = set()
    new, ids = [], set()
    for o in offers:
        if not o["titre"] or not o["url"] or o["id"] in seen or o["id"] in ids:
            continue
        if any(w in o["titre"].lower() for w in excl):
            continue
        ids.add(o["id"])
        new.append(o)

    try:
        linkedin_descriptions(new)
    except Exception:
        traceback.print_exc()
    DATA.mkdir(exist_ok=True)
    (DATA / "history").mkdir(exist_ok=True)
    payload = {"date": NOW.isoformat(), "nouvelles_offres": len(new), "offres": new}
    (DATA / f"latest{sfx}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "history" / f"{NOW.date()}{sfx}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    seen_path.write_text(json.dumps(sorted(seen_all | seen | ids)), encoding="utf-8")
    report["_total_nouvelles"] = len(new)
    (DATA / f"run_report{sfx}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(new)} nouvelles offres")


if __name__ == "__main__":
    main()
