---
name: candidature-offre
description: "Prépare le CV adapté et/ou la lettre de motivation pour une ou plusieurs offres, à partir du CV maître .docx et de la fiche mon-profil.md. Pour \"CV\", \"LDM\", \"lettre de motivation\", \"candidature\", \"prépare les offres demandées\"."
---

# Candidature : CV adapté + lettre de motivation

Ce skill ne contient aucune donnée personnelle. Tout ce qui te concerne vit dans ton dossier de candidature :

| Fichier | Rôle |
|---|---|
| `CV_maitre.docx` | Ton CV à jour. Seule source des faits (dates, chiffres, intitulés). |
| `mon-profil.md` | Ta disponibilité, ta cible, tes expériences en réserve, tes règles de style, le slug de ton app. |
| `modeles/` (facultatif) | Une lettre que tu as validée, qui sert de référence de ton et de longueur. |

Emplacement : dans un projet Claude, `/mnt/project-files/candidature/`. Ailleurs, les fichiers joints à la conversation. S'il manque le CV maître ou mon-profil.md, les demander avant d'écrire quoi que ce soit. Ne jamais reconstruire un CV de mémoire.

**Toujours lire `mon-profil.md` en entier avant de commencer** : ses règles passent avant celles de ce skill.

## 0. Ce qui est demandé

| Signal | Livrable |
|---|---|
| "CV", "adapte mon CV" | CV seul |
| "LDM", "lettre", "cover letter" | LDM seule |
| Offre sans précision, "candidature", "les deux" | CV + LDM |
| "prépare les offres demandées", "lance le lot" | Mode lot (section 6) |

Plusieurs offres dans un message : une paire de fichiers par offre, sans confirmation intermédiaire. Pas d'offre : demander le lien ou le texte. Modification après coup : repartir du fichier livré.

**Nouveau CV envoyé** : renommer l'ancien `CV_maitre_<AAAA-MM-JJ>.docx`, copier le nouveau en `CV_maitre.docx`, le convertir en PDF. Si mon-profil.md contredit le nouveau CV, c'est le CV qui a raison : le signaler.

## 1. Lire l'offre et chercher sur l'équipe

1. Lire l'offre en entier (WebFetch sur le lien). Relever : intitulé exact, équipe, secteur, missions, profil, mots-clés répétés, langue, date de début, type d'employeur.
2. Date de début incompatible avec la disponibilité de mon-profil.md : produire quand même, annoncer la vraie disponibilité franchement dans la lettre, et le signaler.
3. Recherche web sur l'équipe (pas seulement le groupe) : rôle, secteurs, actualité récente. Il faut 1 ou 2 faits précis et sourcés, pas la page vitrine.

## 2. Adapter le CV

Modifier le .docx maître sur place pour garder exactement la mise en page (skill docx : dézipper, éditer `word/document.xml`, rezipper ; ou python-docx run par run, car un paragraphe est souvent coupé en plusieurs runs). Pour ajouter une puce, dupliquer une puce existante.

Ce qui peut changer :
- **Ligne de titre** : le poste tel que l'offre le nomme, et la disponibilité.
- **Accroche** (3 lignes max) : l'entreprise et l'équipe, reliées à 1 ou 2 expériences.
- **Expériences** : ordre, et remplacement par une expérience « en réserve » de mon-profil.md quand elle colle mieux. Verbes alignés sur l'offre.
- **Cours, compétences** : sélection et ordre selon les mots-clés de l'offre.

Ce qui ne change jamais : chiffres, dates, noms, intitulés de poste, diplômes. Ne rien inventer, ne rien gonfler.

Mots-clés (ATS) : relever 6 à 10 mots-clés de l'offre, en couvrir au moins 70 % sans forcer. Offre en anglais : traduire tout le CV.

Contrôle : convertir en PDF (`soffice --headless --convert-to pdf`), vérifier **une seule page** (`pdfinfo`), regarder le rendu en image. Si ça déborde : raccourcir l'accroche, retirer une puce, réduire les cours.

Fichier : `CV_<Prenom>_<Nom>_<Entreprise>.docx` + PDF.

## 3. Écrire la lettre

Si `modeles/` contient une lettre validée, la relire avant chaque lettre pour le ton, la longueur et le rythme, sans recopier ses phrases. Mise en page : `scripts/build_ldm.py lettre.json sortie.docx` (voir l'en-tête du script). Passer ensuite la lettre dans le skill `ecriture-anti-ia` s'il est installé.

**Format par défaut** (mon-profil.md peut le changer) : une page pleine, 380 à 440 mots, Times New Roman 12 pt, marges 2 cm, justifié. En-tête nom + contacts du CV, destinataire, lieu et date, objet avec l'intitulé exact, « Madame, Monsieur, ». Langue de l'offre.

**Cinq paragraphes :**
1. **Accroche** (2-3 phrases) : ce qui attire dans ce métier, relié à une expérience vécue. Finit sur la candidature avec le nom exact de l'équipe.
2. **Parcours** (3-4 phrases) : ce que chaque formation a apporté, relié à l'idée de l'accroche. Pas une chronologie.
3. **Une seule expérience racontée** (4 phrases) : contexte, démarche, ce que tu y as fait, ce que tu en as compris. Ne jamais lister les expériences : c'est le rôle du CV.
4. **Pourquoi eux + apport** (4-5 phrases) : un fait réel et vérifié sur l'équipe ; ne pas fabriquer de lien qui n'existe pas ; jamais les mauvais résultats de l'entreprise. Puis ce que tu prendras en charge dès les premières semaines, avec le vocabulaire de l'offre.
5. **Clôture** (2 phrases) : disponibilité, envie d'en parler de vive voix, formule de politesse.

**Erreurs à éviter** : lettre générique où seul le nom change ; redite du CV ; flatterie (« leader », « prestigieux ») ; adjectifs sur soi sans fait ; chiffre différent du CV ; survendre une mission courte ; marqueurs IA (« véritable », « au cœur de », « fort de », « levier », « s'inscrire dans », tirets cadratins, « non seulement… mais aussi », « ce n'est pas X, c'est Y », triplets d'adjectifs, morale en conclusion).

**Avant de livrer** : (1) test du remplacement sur le paragraphe 4 : avec le nom d'un concurrent, la phrase reste-t-elle vraie ? Si oui, la réécrire ; (2) chaque phrase sur une expérience apporte-t-elle quelque chose d'absent du CV ? (3) aucune liste d'expériences ; (4) nombre de mots et page pleine ; (5) lue à voix haute, la personne pourrait-elle la dire en entretien ? Puis donner une auto-critique de 3 lignes et les faits à confirmer.

Fichier : `LDM_<Prenom>_<Nom>_<Entreprise>.docx` + PDF.

## 4. Ce que la personne reçoit

Les fichiers, plus une note courte par offre : le fait trouvé sur l'équipe (avec la source), les expériences retenues et pourquoi, les mots-clés couverts, un score de matching /100 honnête avec 2 à 4 manques et comment les anticiper en entretien, et les points à vérifier (date, langue, faits).

## 5. Retours sur les lettres

Quand la personne commente une lettre (trop long, pas son ton, une tournure qu'elle n'aime pas), proposer d'ajouter la règle dans la section « Mes règles de style » de mon-profil.md, pour les lettres suivantes.

## 6. Mode lot : les documents demandés dans l'app « Candidatures »

Rien n'est généré d'après le score : c'est la personne qui choisit les offres dans l'app. Le slug de l'app est dans mon-profil.md.

1. `db_list` sur la collection `offres` de l'app. Traiter **seulement les offres où `docs.etat == "demandé"`**, toutes, par `docs.demandeLe` croissant. Aucune : s'arrêter.
2. Passer chaque demande à `docs.etat = "en cours"` (`db_write` op `update` avec le `ifVersion` lu). Appliquer `docs.consigne` s'il y en a une ; offre qui a déjà des documents : régénérer, version de la lettre + 1.
3. Sections 1 à 3. Fichiers dans `candidature/<Entreprise>_<poste-court>/`.
4. Charger les 4 fichiers dans l'app avec `upload_asset` (les urls rendues sont `/_blob/<id>`). Si l'outil répond que assets n'est pas déclaré : `read_declaration`, puis `declare_capabilities` en gardant ce qui y est et en ajoutant `assets: {}`.
5. `db_write` op `update` :
   ```
   docs: { etat: "prêts",
           cv:  { url: <pdf>, docx: <docx>, maj: <ISO>, chemin: "candidature/<dossier>/<fichier>.docx" },
           ldm: { url: <pdf>, docx: <docx>, version: <n>, maj: <ISO>, chemin: "…" } },
   cvldm: "CV + LDM du <JJ/MM>", maj: <ISO>
   ```
   et `statut: "Prête à envoyer"` seulement si le statut était « À préparer ». Ne toucher à aucun autre champ. Refus pour version : relire et recommencer. Échec de génération : remettre `docs.etat = "demandé"`.
6. Signaler les points bloquants offre par offre.
