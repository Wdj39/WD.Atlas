# Atlas — un assistant IA personnel, 100 % local

Atlas est un assistant IA qui tourne **entièrement sur ton PC**, sans carte graphique et sans
Internet : aucune donnée ne sort de ta machine. Il utilise des modèles open source
([Qwen3](https://ollama.com/library/qwen3) via [Ollama](https://ollama.com)) et une interface
[Gradio](https://www.gradio.app).

Projet d'apprentissage : tout ce qui entoure le modèle (mémoire, recherche dans les documents,
outils, tests, banc d'essai) est codé à la main en Python, pour comprendre comment fonctionne
un assistant IA.

## Ce qu'il sait faire

- **Deux cerveaux** : ⚡ Rapide (`qwen3:1.7b`) et 🧠 Intelligent (`qwen3:4b-instruct`), au choix
  en pleine conversation.
- **Mémoire** : « retiens que… », « oublie… », plus une mémoire automatique filtrée. Seuls les
  souvenirs **liés au message** sont envoyés au modèle (recherche par le sens + mots-clés).
- **Tes documents** (PDF, Word, .txt, .md) : recherche hybride (embeddings + BM25, fusion RRF),
  avec la source citée et la page.
- **Outils** : calculatrice sûre, date et heure, jours avant une date, jour de la semaine.
- **Conversations** sauvegardées, recherche, résumé automatique des longues conversations.
- **Rapide sur CPU** : le début du prompt ne change jamais, pour profiter du cache d'Ollama.
- **Personnalisable** dans Réglages : ton prénom, le nom de l'assistant, sa personnalité
  (« mentor » par défaut), les modèles, la température. Option « touche algérienne »
  (« Salam » et mots de darija expliqués).

## Installation (Windows)

1. Installer [Python 3.12+](https://www.python.org) et [Ollama](https://ollama.com).
2. Télécharger les modèles (environ 4,5 Go au total) :
   ```
   ollama pull qwen3:1.7b
   ollama pull qwen3:4b-instruct
   ollama pull qwen3-embedding:0.6b
   ```
3. Dans le dossier qui contient `atlas` :
   ```
   python -m venv venv
   venv\Scripts\activate
   python -m pip install -r atlas\requirements.txt
   ```
4. Lancer Atlas :
   ```
   python atlas\assistant.py
   ```
   La page s'ouvre sur http://127.0.0.1:7860 (accessible seulement depuis ce PC).

Option : une icône sur le bureau qui ouvre Atlas dans sa propre fenêtre :
`powershell -ExecutionPolicy Bypass -File atlas\creer_raccourci.ps1`

## Tests et banc d'essai

```
python atlas\tests_atlas.py                                        tests unitaires (sans Ollama)
python atlas\banc_essai.py --banc v2 --mode intelligent --seed 42  banc d'essai noté automatiquement
python atlas\banc_essai.py --comparer --banc v2                    tableau des résultats
```

Le banc d'essai v2 pose 37 questions vérifiables (calcul, énigmes, fausses prémisses, code,
respect des consignes, conversations à plusieurs messages, mémoire hors sujet) et note la justesse
et le style. Avec `--seed 42`, les réponses sont reproductibles : on peut comparer deux versions
du code sans le hasard. Tu peux ajouter tes propres questions (sur tes documents) dans
`banc_essai/questions_perso.json` : modèle dans `questions_perso.exemple.json`.

## Organisation

| Fichier | Rôle |
|---|---|
| `assistant.py` | le cerveau (préparation du prompt, génération, mémoire) + la page |
| `intentions.py` | les détecteurs (date, actualité, mémoire…), tous testés |
| `souvenirs.py` | choix des souvenirs liés au message (embeddings) |
| `documents.py` | la bibliothèque de documents (découpage, embeddings, BM25) |
| `outils.py` | les outils appelables par le modèle |
| `ton.py` | nettoyage du style (emojis, mots déformés) |
| `design.py` | logo, couleurs, CSS, décor animé |
| `banc_essai.py` | le banc d'essai |
| `tests_atlas.py` | les tests |
| `verifier_avant_github.py` | vérifie qu'aucun mot privé n'est publié |

## Confidentialité

- Tout reste en local : 127.0.0.1, statistiques Gradio désactivées, modèles cloud exclus.
- Tes données (conversations, mémoire, documents, profil) sont dans `donnees_assistant/`,
  qui n'est **jamais** publié (`.gitignore`).

## Limites honnêtes

Un modèle de 4 milliards de paramètres sur CPU ne rivalise pas avec les grands assistants en
ligne : il se trompe parfois en raisonnement à plusieurs étapes et invente encore de temps en
temps (voir les erreurs listées par le banc d'essai). Ses forces : la confidentialité, la gratuité
sans limite, et la personnalisation.

## Licence

[MIT](LICENSE)
