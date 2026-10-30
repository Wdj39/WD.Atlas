"""
verifier_avant_github.py — À lancer AVANT chaque publication sur GitHub.

Vérifie qu'aucun fichier publiable ne contient un mot privé (ton prénom, une ville, un numéro…).
La liste des mots privés est dans mots_prives.txt, à côté du dossier atlas (un mot par ligne,
les lignes qui commencent par # sont ignorées). Ce fichier n'est JAMAIS publié : il est dans
le .gitignore, et il est en dehors du dossier publié.

Commande (depuis le dossier qui contient atlas) :
    python atlas/verifier_avant_github.py
"""
import os
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
FICHIER_MOTS = os.path.join(ICI, "..", "mots_prives.txt")

# Les mêmes exclusions que le .gitignore : ces dossiers ne sont jamais publiés
EXCLUS = {"donnees_assistant", "banc_essai", "__pycache__", "venv", ".venv", ".git", ".vscode", ".idea"}
EXTENSIONS_TEXTE = {".py", ".md", ".txt", ".json", ".ps1", ".svg", ".gitignore", ""}


def simplifier(texte):
    """Minuscules, sans accents : « Évry » trouve aussi « evry »."""
    t = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def mots_prives(chemin=FICHIER_MOTS):
    try:
        with open(chemin, encoding="utf-8") as f:
            return [ligne.strip() for ligne in f if ligne.strip() and not ligne.startswith("#")]
    except FileNotFoundError:
        return []


def fichiers_publies(dossier=ICI):
    for racine, dossiers, fichiers in os.walk(dossier):
        dossiers[:] = [d for d in dossiers if d not in EXCLUS]
        for nom in fichiers:
            if nom == "mots_prives.txt" or nom.endswith(".log"):
                continue
            if os.path.splitext(nom)[1].lower() in EXTENSIONS_TEXTE or nom == ".gitignore":
                yield os.path.join(racine, nom)


def mots_trouves(mots, dossier=ICI):
    """[(fichier, numéro de ligne, mot)] pour chaque mot privé trouvé dans un fichier publiable."""
    cherches = [(m, simplifier(m)) for m in mots]
    trouves = []
    for chemin in fichiers_publies(dossier):
        try:
            with open(chemin, encoding="utf-8") as f:
                lignes = f.readlines()
        except (UnicodeDecodeError, OSError):
            continue
        for numero, ligne in enumerate(lignes, 1):
            simple = simplifier(ligne)
            for mot, mot_simple in cherches:
                if mot_simple in simple:
                    trouves.append((os.path.relpath(chemin, dossier), numero, mot))
    return trouves


if __name__ == "__main__":
    mots = mots_prives()
    if not mots:
        print(f"⚠️  Pas de liste de mots privés ({os.path.abspath(FICHIER_MOTS)}).\n"
              "   Crée ce fichier avec un mot par ligne (ton prénom, ta ville…) puis relance.")
        sys.exit(1)
    trouves = mots_trouves(mots)
    if trouves:
        print(f"❌ {len(trouves)} mot(s) privé(s) trouvé(s) — NE PUBLIE PAS avant de les retirer :")
        for fichier, numero, mot in trouves:
            print(f"   {fichier}:{numero}  « {mot} »")
        sys.exit(1)
    print(f"✅ Aucun des {len(mots)} mots privés dans les fichiers publiables. "
          "(Les dossiers donnees_assistant/ et banc_essai/ ne sont jamais publiés.)")
