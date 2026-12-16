# Kit recherche d'emploi

Un système pour chercher un stage ou un premier emploi sans y passer ses soirées. Aucune ligne de code à écrire : tout se règle en modifiant deux fichiers texte dans ton navigateur.

**Ce que ça fait :**

1. **Chaque matin**, un robot (GitHub Actions) va chercher les nouvelles offres sur LinkedIn, Indeed et HelloWork, en option aussi sur JobTeaser et Welcome to the Jungle. Il donne à chacune une note sur 100 d'après **ce que toi tu cherches**.
2. **Dans l'app Candidatures**, tu tries les offres en trois touches : garder, plus tard, écarter. L'app suit ensuite chaque candidature (postulé, relance à J+10, entretiens, tests, interlocuteurs, échanges) et affiche un tableau de bord.
3. **Ton IA prépare le CV et la lettre** pour les offres que tu gardes. Tu peux utiliser Claude, ChatGPT, Gemini, Mistral, ou ton propre assistant CV / lettre si tu en as déjà un.

C'est gratuit côté robot. Pour l'IA, c'est ton abonnement habituel.

---

## Choisis ton parcours

| | **A. Avec Claude** | **B. Avec une autre IA** (ou ton propre assistant) | **C. Sans IA** |
|---|---|---|---|
| Collecte et note des offres | Automatique | Automatique | Automatique |
| Arrivée des offres dans l'app | Automatique | Un bouton « Importer » le matin | Un bouton « Importer » le matin |
| CV et lettre | Générés seuls, déposés dans l'app | Un bouton copie la demande, tu la colles dans ton IA | Tu les fais toi-même |
| Où vivent tes données | Ton compte Claude | Ton navigateur (pense à « Sauvegarder ») | Ton navigateur |
| Il te faut | Un abonnement Claude avec projets et tâches planifiées | N'importe quelle IA | Rien de plus |

Les étapes 1 à 3 sont communes à tous. Ensuite, suis la partie de ton parcours.

---

## Étapes communes (environ 20 minutes)

### 1. Créer ton dépôt GitHub

Un « dépôt », c'est un dossier en ligne où le robot range les offres.

1. Crée un compte gratuit sur github.com si tu n'en as pas.
2. En haut de cette page, clique sur le bouton vert **Use this template**, puis **Create a new repository**.
3. Donne-lui un nom (par exemple `ma-recherche`), choisis **Private**, et clique **Create repository**.
4. Dans ton nouveau dépôt, va dans **Settings** (en haut à droite), puis **Actions** → **General**. Tout en bas, dans **Workflow permissions**, coche **Read and write permissions** et clique **Save**.

### 2. Dire au robot ce que tu cherches

Deux fichiers à modifier. Sur GitHub, clique sur le fichier, puis sur le crayon ✏️ en haut à droite. Quand tu as fini, clique **Commit changes**.

- **`config.yaml`** contient **tes recherches**. Remplace les lignes sous `queries:` par tes mots-clés (un par ligne, entre guillemets, courts), et la ville sous `locations:`.
- **`profil.yaml`** contient **ta grille de notation**. Chaque partie est expliquée dans le fichier. Remplace les mots d'exemple (métiers, employeurs, villes, ce que tu ne veux pas) par les tiens.

> 💡 **Le plus simple** : copie le contenu de `profil.yaml` dans ton IA avec ce message : « Voici ma grille de notation d'offres d'emploi. Je cherche [ta cible en une phrase]. Réécris-la pour moi en gardant exactement le même format. » Puis colle le résultat à la place.

### 3. Lancer un premier essai

1. Dans ton dépôt, onglet **Actions**. Si GitHub demande d'activer les workflows, accepte.
2. À gauche, clique **Collecte quotidienne**, puis à droite **Run workflow** → **Run workflow**.
3. Attends 10 à 20 minutes, jusqu'à la coche verte. Le dossier `data/` contient alors les offres trouvées.

Ensuite, le robot tourne seul chaque matin vers 6 h. Si une source ne marche pas, ouvre `data/run_report.json` : il dit laquelle et pourquoi.

---

## Parcours A : avec Claude (tout automatique)

### A1. Ton projet Claude

1. Sur claude.ai, crée un **projet**, puis ajoute-lui ton dépôt GitHub.
2. Dans les fichiers du projet, crée un dossier `candidature/` et dépose dedans :
   - ton CV à jour, renommé `CV_maitre.docx` ;
   - la fiche `ia/mon-profil.md`, remplie (disponibilité, expériences en réserve, ce que tu aimes ou pas dans une lettre).

### A2. L'app

Dans le projet, envoie le fichier `app/index.html` à Claude avec ce message :

> Publie ce fichier comme artifact, tel quel, avec les capacités db, assets, downloads et desktop. Donne-moi ensuite son slug.

Recopie le slug dans ta fiche `mon-profil.md`. L'app peut s'installer comme une application sur ton ordinateur, avec son bouton **Installer**.

### A3. Le skill CV + lettre

Compresse le dossier `ia/claude/candidature-offre/` en fichier .zip (clic droit → Compresser). Sur claude.ai, va dans **Paramètres**, puis **Capacités**, puis **Skills**, et importe le .zip. Le nom exact du menu peut varier un peu.

### A4. Les deux tâches automatiques

Ouvre `ia/claude/taches-planifiees.md`. Remplace ce qui est entre crochets, puis colle chaque texte dans ton projet Claude en demandant : « Crée une tâche planifiée avec ce texte, tous les jours à 7 h 45 » pour la première, et « à 22 h » pour la seconde.

**Au quotidien :** ouvre l'app le matin et trie les offres. **G** garde l'offre et demande le CV et la lettre, **P** la met de côté, **E** l'écarte. Le lendemain, le CV et la lettre t'attendent dans l'onglet **Documents** de l'offre.

---

## Parcours B : avec une autre IA, ou ton propre assistant CV / lettre

### B1. Ton assistant CV + lettre

**Tu as déjà un GPT, un Gem ou un skill pour tes CV et lettres ?** Garde-le, passe à B2.

**Sinon**, crée-en un en 5 minutes :

1. Dans ton IA, crée un assistant personnalisé : un **GPT** dans ChatGPT (Explorer les GPT → Créer), un **Gem** dans Gemini, un **agent** dans Mistral Le Chat, ou un **projet** dans Claude ou Perplexity.
2. Dans ses **instructions**, colle tout le contenu de `ia/autre-ia/consignes-cv-ldm.md`.
3. En **fichiers**, ajoute ton CV et la fiche `ia/mon-profil.md` une fois remplie. Si tu as une lettre dont tu es content, ajoute-la aussi : elle servira de modèle de ton.

### B2. L'app sur ton ordinateur

1. Dans ton dépôt GitHub, ouvre `app/index.html`, puis clique l'icône **Download raw file** (la flèche vers le bas, en haut à droite).
2. Double-clique sur le fichier téléchargé : l'app s'ouvre dans ton navigateur. Ajoute-la à tes favoris.
3. Si tes métiers ne sont pas ceux de l'exemple, rien à faire : l'app reprend les familles de ton `profil.yaml` dès le premier import.

### B3. Chaque matin

1. Dans ton dépôt, ouvre `data/a_importer.json` et télécharge-le (même icône **Download raw file**).
2. Dans l'app, clique **Importer** en haut et choisis ce fichier. Les nouvelles offres arrivent, les anciennes ne sont pas touchées.
3. Trie avec **G**, **P** et **E**.
4. Sur une offre gardée, ouvre la fiche, onglet **Documents**, et clique **Copier la demande pour mon IA**. Colle-la dans ton assistant : il a l'offre, ta consigne et ton CV.
5. Range le CV et la lettre obtenus où tu veux (Google Drive, OneDrive…), puis colle leurs liens dans la fiche. L'offre passe en « Prête à envoyer ».

Tu peux changer le texte de la demande copiée : il est tout en haut du fichier `app/index.html` (`DEMANDE_IA`). Tu peux l'ouvrir avec n'importe quel éditeur de texte.

> ⚠️ Tes données vivent dans ce navigateur, sur cet ordinateur. Clique **Sauvegarder** une fois par semaine. Pour les retrouver, ou pour changer d'ordinateur, clique **Importer** et choisis la sauvegarde.

---

## Parcours C : sans IA

Comme le parcours B, sans l'étape B1. Les boutons de l'app suffisent pour trier, suivre tes candidatures, noter tes entretiens et voir le tableau de bord.

---

## Options

- **JobTeaser et Welcome to the Jungle.** Ces deux sites bloquent le robot. Pour les ajouter quand même :
  1. Crée un compte gratuit sur apify.com et copie ton jeton (Settings → API & Integrations).
  2. Dans ton dépôt, va dans Settings → Secrets and variables → Actions → **New repository secret**. Nom : `APIFY_TOKEN`. Valeur : ton jeton.
  3. Dans `config.yaml`, passe `apify_jobteaser` et `apify_wttj` à `true`.

  Le robot s'arrête de lui-même avant de dépasser le crédit gratuit du mois.
- **L'heure de la collecte** se règle dans `.github/workflows/collecte.yml`, à la ligne `cron`. L'heure y est en UTC, soit une heure de moins que Paris en hiver.
- **La note apprend de tes tris (parcours A).** Toutes les deux semaines, demande à Claude : « exporte mes tris de l'app, lance `python retours.py export` sur l'export et enregistre `data/retours.json` dans le dépôt ». Les offres qui ressemblent à celles que tu gardes montent, celles qui ressemblent à celles que tu écartes descendent.

## Bon à savoir

- Beaucoup d'offres LinkedIn arrivent sans description, parce que LinkedIn limite le robot. Leur note se fait alors sur l'intitulé.
- Le robot lit des pages publiques, sans compte, avec un volume modeste. Respecte les conditions d'utilisation des sites et n'augmente pas trop les volumes.
- Relis toujours ton CV et ta lettre avant de les envoyer : c'est ta signature.

## Ce qu'il y a dans le dossier

| Fichier | Rôle | À modifier ? |
|---|---|---|
| `config.yaml` | Tes recherches | **Oui** |
| `profil.yaml` | Ta grille de notation | **Oui** |
| `ia/mon-profil.md` | Ta fiche pour l'IA : disponibilité, expériences, style | **Oui** |
| `app/index.html` | L'app Candidatures | Non |
| `ia/autre-ia/consignes-cv-ldm.md` | Les consignes à coller dans ton GPT, Gem ou agent | Non |
| `ia/claude/` | Le skill et les tâches planifiées pour Claude | Crochets à remplir |
| `collect.py`, `scoring.py`, `retours.py`, `prepare_import.py` | Le robot | Non |
| `data/` | Ce que le robot trouve, chaque jour | Non |
