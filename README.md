# Kit recherche d'emploi

Un système pour chercher un stage, une alternance, un premier CDI ou un poste confirmé sans y passer ses soirées. Aucune ligne de code à écrire : tout se règle en modifiant deux fichiers texte dans ton navigateur.

**Ce que ça fait :**

1. **Chaque matin**, un robot (GitHub Actions) va chercher les nouvelles offres sur LinkedIn et Indeed, en option aussi sur HelloWork, Welcome to the Jungle et JobTeaser. Il donne à chacune une note sur 100 d'après **ce que toi tu cherches**.
2. **Dans l'app Candidatures**, tu tries les offres en trois touches : garder, plus tard, écarter. L'app suit ensuite chaque candidature (postulé, relance à J+10, entretiens, tests, interlocuteurs, échanges) et affiche un tableau de bord.
3. **Ton IA prépare le CV et la lettre** pour les offres que tu gardes. Tu peux utiliser Claude, ChatGPT, Gemini, Mistral, ou ton propre assistant CV / lettre si tu en as déjà un.

C'est gratuit côté robot. Pour l'IA, c'est ton abonnement habituel.

---

## Installer l'app sur ton PC et la connecter à ton dépôt

> **Quelqu'un t'a déjà préparé ce dépôt ?** Tes recherches et ta notation sont réglées : cette partie suffit, environ 10 minutes. **Tu pars de zéro ?** Fais d'abord les [étapes communes](#étapes-communes-environ-20-minutes), puis reviens ici. **Tu utilises Claude avec des tâches planifiées ?** Va directement au [parcours A](#parcours-a--avec-claude-tout-automatique).

### 1. Installer l'app

1. Ouvre [le fichier de l'app](app/index.html), puis clique l'icône **Download raw file** (la flèche vers le bas, en haut à droite). Ne copie-colle pas son contenu : l'app ne s'ouvrirait pas.
2. Range le fichier téléchargé à un endroit où il restera, par exemple `Documents/Candidatures`.
3. Mets un raccourci sur le bureau. Sous Windows : clic droit sur le fichier → **Envoyer vers** → **Bureau (créer un raccourci)** (sous Windows 11, passe d'abord par **Afficher d'autres options**).
4. Double-clique sur le raccourci : l'app s'ouvre dans ton navigateur. Utilise toujours le même navigateur, car c'est lui qui garde tes données.

### 2. La connecter à ton dépôt (une seule fois)

1. Connecté à GitHub avec le compte qui possède le dépôt, ouvre [cette page déjà préremplie](https://github.com/settings/personal-access-tokens/new?name=Candidatures&expires_in=366&contents=read). Elle crée un jeton, c'est-à-dire une clé qui permet à l'app de lire ton dépôt pendant un an.
2. Sous **Repository access**, choisis **Only select repositories**, puis ton dépôt.
3. Vérifie que la seule permission ajoutée est **Contents**, en **Read-only**.
4. Clique **Generate token** et copie le jeton : GitHub ne le montre qu'une fois.
5. Dans l'app, clique **Connecter GitHub**, écris ton dépôt (`ton-compte/ton-depot`), colle le jeton et valide.

Le jeton reste dans ton navigateur et ne permet que de lire ce dépôt. Ne l'envoie à personne. Pour le changer, garde la touche Maj enfoncée et clique sur **Actualiser**.

Si l'app répond que le robot n'a pas encore tourné : dans ton dépôt, onglet **Actions** → **Collecte quotidienne** → **Run workflow**, attends la coche verte, puis recommence.

### 3. Chaque matin

Ouvre l'app : les nouvelles offres arrivent seules. Trie-les avec **G** (garder), **P** (plus tard) et **E** (écarter). Pour préparer tes CV et tes lettres avec une IA, suis le [parcours B](#parcours-b--avec-une-autre-ia-ou-ton-propre-assistant-cv--lettre).

---

## Choisis ton parcours

| | **A. Avec Claude** | **B. Avec une autre IA** (ou ton propre assistant) | **C. Sans IA** |
|---|---|---|---|
| Collecte et note des offres | Automatique | Automatique | Automatique |
| Arrivée des offres dans l'app | Automatique | Automatique à l'ouverture de l'app | Automatique à l'ouverture de l'app |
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

**Pars de l'exemple le plus proche de ta recherche.** Le contrat et le niveau y sont déjà réglés, il te reste à mettre ton métier et ta ville.

| Tu cherches | Pars de | Ce qui est réglé |
|---|---|---|
| **Un stage** | `config.yaml` et `profil.yaml`, tels quels | Les stages en tête, les postes à plus de 2 ans d'expérience pénalisés |
| **Un premier CDI** | les deux fichiers de `exemples/cdi-junior/` | CDI junior et graduate programmes en tête, stages et alternances exclus, 2 ans d'expérience au plus |
| **Un poste confirmé** | les deux fichiers de `exemples/confirme/` | CDI de 3 à 12 ans d'expérience en tête, « manager » et « responsable » acceptés, postes juniors et stages pénalisés |
| **Une alternance** | `config.yaml` et `profil.yaml` | À changer : voir « Alternance » dans les options, plus bas |

Pour utiliser un exemple, ouvre son `config.yaml`, copie tout, et colle-le à la place du contenu du `config.yaml` de la page d'accueil du dépôt. Fais pareil avec `profil.yaml`.

Il y a donc deux fichiers à modifier. Sur GitHub, clique sur le fichier, puis sur le crayon ✏️ en haut à droite. Quand tu as fini, clique **Commit changes**.

- **`config.yaml`** contient **tes recherches**. Remplace les lignes sous `queries:` par tes mots-clés (un par ligne, entre guillemets, courts), et la ville sous `locations:`.
- **`profil.yaml`** contient **ta grille de notation**. Chaque partie est expliquée dans le fichier. Remplace les mots d'exemple (métiers, employeurs, villes, ce que tu ne veux pas) par les tiens.

> 💡 **Le plus simple** : copie le contenu de `profil.yaml` dans ton IA avec ce message : « Voici ma grille de notation d'offres d'emploi. Je cherche [contrat, métier, niveau d'expérience, ville]. Réécris-la pour moi en gardant exactement le même format. » Puis colle le résultat à la place. Fais la même chose avec `config.yaml`. Tous les métiers conviennent : l'exemple parle de stratégie, mais rien dans le robot n'y est lié.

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

### B2. L'app

Installe-la et connecte-la à ton dépôt : tout est expliqué [en haut de cette page](#installer-lapp-sur-ton-pc-et-la-connecter-à-ton-dépôt). Si tes métiers ne sont pas ceux de l'exemple, rien à faire : l'app reprend les familles de ton `profil.yaml` dès le premier import.

### B3. Chaque matin

1. Ouvre l'app : les nouvelles offres arrivent seules, les anciennes ne sont pas touchées. Le bouton **Actualiser** relance la recherche.
2. Pas de connexion à GitHub ? Télécharge `data/a_importer.json` dans ton dépôt, puis clique **Importer** dans l'app.
3. Trie avec **G**, **P** et **E**.
4. Sur une offre gardée, ouvre la fiche, onglet **Documents**, et clique **Copier la demande pour mon IA**. Colle-la dans ton assistant : il a l'offre, ta consigne et ton CV.
5. Range le CV et la lettre obtenus où tu veux (Google Drive, OneDrive…), puis colle leurs liens dans la fiche. L'offre passe en « Prête à envoyer ».

Tu peux changer le texte de la demande copiée : il est tout en haut du fichier `app/index.html` (`DEMANDE_IA`). Tu peux l'ouvrir avec n'importe quel éditeur de texte.

> ⚠️ Tes données vivent dans ce navigateur, sur cet ordinateur. Clique **Sauvegarder** une fois par semaine. Pour les retrouver, ou pour changer d'ordinateur, clique **Importer** et choisis la sauvegarde.

---

## Parcours C : sans IA

Comme le parcours B, sans l'étape B1. L'app se connecte à ton dépôt de la même façon. Les boutons de l'app suffisent pour trier, suivre tes candidatures, noter tes entretiens et voir le tableau de bord.

---

## Options

- **HelloWork, Welcome to the Jungle et JobTeaser.** Ces trois sites bloquent le robot. JobTeaser vise surtout les étudiants et les jeunes diplômés. Pour les ajouter quand même :
  1. Crée un compte gratuit sur apify.com et copie ton jeton (Settings → API & Integrations).
  2. Dans ton dépôt, va dans Settings → Secrets and variables → Actions → **New repository secret**. Nom : `APIFY_TOKEN`. Valeur : ton jeton.
  3. Dans `config.yaml`, passe `apify_hellowork`, `apify_wttj` et `apify_jobteaser` à `true` (ou seulement ceux qui t'intéressent), et remplace les mots-clés et la ville dans leurs sections, plus bas dans le fichier.

  Le robot s'arrête de lui-même avant de dépasser le crédit gratuit du mois.
- **Alternance.** Dans `config.yaml`, remplace « stage » par « alternance » dans les recherches, retire `alternance` et `apprenti` de `exclude_title_words`, et ajoute `stage` et `stagiaire`. Dans `profil.yaml`, mets `alternance: 15` et `stage: 2` sous `contrat`, remplace `Alternance` par `Stage` dans `types_ecartes`, et retire `alternance` et `apprenti` de `hors_cible`. Si tu actives les sources Apify, change aussi leurs types de contrat (`contracts`, et `types_exclus` pour JobTeaser).
- **Deux recherches à la fois** (par exemple un stage ou un CDI). Mets les deux dans `queries`, donne des points aux deux contrats dans `contrat`, et retire-les de `types_ecartes`.
- **L'heure de la collecte** se règle dans `.github/workflows/collecte.yml`, à la ligne `cron`. L'heure y est en UTC, soit une heure de moins que Paris en hiver.
- **La note apprend de tes tris (parcours A).** La tâche du matin s'en sert toute seule. Pour que la collecte en tienne compte aussi, demande à Claude de temps en temps : « exporte mes offres de l'app, lance `python retours.py export` sur l'export et enregistre `data/retours.json` dans le dépôt ». Les offres qui ressemblent à celles que tu gardes montent, celles qui ressemblent à celles que tu écartes descendent.

## Bon à savoir

- Le kit est pensé pour la France : sites, mots-clés et types de contrat sont français.
- Le robot reconnaît le contrat et les années d'expérience d'après le texte de l'annonce. Quand rien n'est écrit, le type affiché est « Autre » : vérifie-le en triant.
- L'IA n'écrit rien sans avoir lu l'annonce en entier. Si le site l'en empêche, copie le texte de l'annonce dans la consigne de la fiche.
- Beaucoup d'offres LinkedIn arrivent sans description, parce que LinkedIn limite le robot. Leur note se fait alors sur l'intitulé.
- Le robot lit des pages publiques, sans compte, avec un volume modeste. Respecte les conditions d'utilisation des sites et n'augmente pas trop les volumes.
- Relis toujours ton CV et ta lettre avant de les envoyer : c'est ta signature.

## Ce qu'il y a dans le dossier

| Fichier | Rôle | À modifier ? |
|---|---|---|
| `exemples/` | Réglages prêts pour un premier CDI ou un poste confirmé | À copier |
| `config.yaml` | Tes recherches | **Oui** |
| `profil.yaml` | Ta grille de notation | **Oui** |
| `ia/mon-profil.md` | Ta fiche pour l'IA : disponibilité, expériences, style | **Oui** |
| `app/index.html` | L'app Candidatures | Non |
| `ia/autre-ia/consignes-cv-ldm.md` | Les consignes à coller dans ton GPT, Gem ou agent | Non |
| `ia/claude/` | Le skill et les tâches planifiées pour Claude | Crochets à remplir |
| `collect.py`, `scoring.py`, `retours.py`, `doublons.py`, `prepare_import.py` | Le robot | Non |
| `data/` | Ce que le robot trouve, chaque jour | Non |
