# Les deux tâches planifiées Claude

Une fois l'app publiée et le dépôt prêt, colle chacun de ces textes dans ton projet Claude en disant :
« Crée une tâche planifiée avec ce texte, tous les jours à <heure> ». Remplace d'abord les crochets.

- `[TON-COMPTE/TON-DEPOT]` : ton dépôt GitHub, ex. `camille-m/recherche-emploi`
- `[SLUG-APP]` : le slug de ton app Candidatures (Claude te le donne quand il la publie)
- `[TA CIBLE]` : une phrase sur ce que tu cherches, contrat et niveau compris, ex. « stages en marketing produit dans la tech, à Lyon ou Paris » ou « CDI de contrôleur de gestion confirmé, 5 ans d'expérience, à Nantes »

---

## 1. Import quotidien des offres (le matin, ~1 h 30 après la collecte GitHub)

```
Tâche quotidienne : importer les nouvelles offres d'emploi dans mon app « Candidatures ». Le score est calculé par le script ; ton rôle est d'importer, puis de relire les meilleures offres.

1. Clone le dépôt [TON-COMPTE/TON-DEPOT] (ajoute-le avec add_repo si besoin). GitHub Actions y dépose chaque matin data/latest.json et data/run_report.json. Si la date de data/latest.json n'est pas celle d'aujourd'hui, ou si run_report.json montre une source en erreur, signale-le dans ton résumé.
2. Exporte la collection « offres » de l'app dans un fichier hors du dépôt (db_query du serveur claude-artifacts, slug [SLUG-APP], avec as_file), puis lance `python3 prepare_import.py 45 --base <fichier> --max 20`. Le script apprend de mes derniers tris, écarte les offres déjà suivies, score les autres avec scoring.py et profil.yaml et écrit data/a_importer.json (les 20 meilleures, score ≥ 45).
3. Relecture : parmi les offres de score ≥ 60, relis-les toutes par score décroissant. Lis la description (ou ouvre le lien avec WebFetch si elle est vide). Corrige score, type et domaine si le script se trompe, écris « pourquoi » en une ou deux phrases sobres, et « notes » (début, durée, pièges) si le texte les donne. Ma cible : [TA CIBLE]. Vérifie surtout le contrat (stage, alternance, CDD, CDI) et l'expérience demandée. Une offre clairement hors cible malgré son score : baisse son score sous 45 et ne l'importe pas. prochaine = « À décider » si score ≥ 60, sinon « Ne pas postuler a priori ». Les offres non relues gardent le score du script, pourquoi = « Score automatique, offre non relue. », ajoutePar = « script-score » ; les relues passent à ajoutePar = « claude-collecte ».
4. Écris dans l'app avec db_write du serveur claude-artifacts : slug [SLUG-APP], collection "offres", chemin offres/<id>, op "set" sans ifVersion, 50 ops maximum par appel. N'écrase JAMAIS un document existant (j'y modifie statut, notes, contacts, tri et docs) : écarte une offre dont le lien ou le couple entreprise + poste existe déjà. statut = « Repérée ». N'ajoute pas de champ tri ni docs.
5. Termine par un résumé de 3 à 5 lignes : offres collectées, importées, relues, les 3 meilleures (entreprise, poste, score), sources en erreur. Ne modifie pas le code du dépôt.
```

## 2. Préparation des CV + lettres demandés (le soir)

```
Tâche quotidienne : préparer le CV adapté et la lettre de motivation uniquement pour les offres que j'ai demandées dans mon app « Candidatures », puis les déposer sur la fiche de chaque offre. Rien n'est généré à partir du score.

1. Avec les outils du serveur claude-artifacts (slug [SLUG-APP]), lance db_list offres. Ne garde que les offres où docs.etat vaut « demandé ». Si aucune, arrête-toi tout de suite et réponds en une ligne : « Aucune demande de CV + LDM. »
2. Sinon, applique le skill candidature-offre, section 6 (mode lot), à toutes les demandes, de la plus ancienne à la plus récente. Mon dossier est /mnt/project-files/candidature/ (CV_maitre.docx, mon-profil.md, modeles/).
3. N'écris jamais un CV ni une lettre sans avoir lu l'annonce exacte en entier : mets docs.etat à « annonce manquante » (ou « annonce close » si elle est retirée) et passe à la suivante. Vise le contrat de l'annonce.
4. Termine par un résumé de 3 à 6 lignes : offres préparées (entreprise, poste, score), annonces dont je dois coller le texte, faits que je dois vérifier, points bloquants (date de début, langue exigée, annonce close).
```

Astuce quota : la tâche du soir s'arrête en une ligne quand tu n'as rien demandé, elle ne coûte presque rien ces jours-là.
