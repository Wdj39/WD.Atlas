"""
outils.py — Les outils d'Atlas (le modèle peut les "appeler" au lieu de deviner).

Pourquoi ? Un petit modèle de langage calcule "de tête" en prédisant des chiffres
un par un : il se trompe souvent. Il ne connaît pas non plus l'heure qu'il est.
Avec le "tool calling" (appel d'outils), il écrit à la place une demande du genre
    calculer(expression="2340 * 17.5 / 100")
On exécute VRAIMENT le calcul en Python, puis on lui renvoie le résultat exact.

Sécurité : la calculatrice ne fait QUE des maths (pas de exec/eval de code Python),
donc le modèle ne peut rien abîmer sur le PC.
"""

import ast
import datetime
import math
import operator
import re

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


def date_en_francais(d):
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year}"


# ---------------------------------------------------------------
# 1. La calculatrice (sans danger)
#    On lit l'expression avec le module "ast" (l'arbre de syntaxe de Python),
#    et on n'accepte que des nombres, + - * / ** %, des parenthèses et quelques fonctions.
# ---------------------------------------------------------------
_OPERATIONS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_FONCTIONS = {
    "sqrt": math.sqrt, "racine": math.sqrt, "abs": abs, "round": round, "arrondi": round,
    "min": min, "max": max, "log": math.log, "ln": math.log, "log10": math.log10,
    "exp": math.exp, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "floor": math.floor, "ceil": math.ceil, "factorielle": math.factorial,
    "factorial": math.factorial,
}
_CONSTANTES = {"pi": math.pi, "e": math.e}


def _evaluer(noeud):
    if isinstance(noeud, ast.Expression):
        return _evaluer(noeud.body)
    if isinstance(noeud, ast.Constant) and isinstance(noeud.value, (int, float)):
        return noeud.value
    if isinstance(noeud, ast.Name) and noeud.id in _CONSTANTES:
        return _CONSTANTES[noeud.id]
    if isinstance(noeud, ast.UnaryOp) and type(noeud.op) in _OPERATIONS:
        return _OPERATIONS[type(noeud.op)](_evaluer(noeud.operand))
    if isinstance(noeud, ast.BinOp) and type(noeud.op) in _OPERATIONS:
        gauche, droite = _evaluer(noeud.left), _evaluer(noeud.right)
        if isinstance(noeud.op, ast.Pow) and (abs(droite) > 1000 or abs(gauche) > 1e100):
            raise ValueError("puissance trop grande")      # évite de bloquer le PC
        return _OPERATIONS[type(noeud.op)](gauche, droite)
    if (isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Name)
            and noeud.func.id in _FONCTIONS and not noeud.keywords):
        args = [_evaluer(a) for a in noeud.args]
        if noeud.func.id in ("factorielle", "factorial") and args and args[0] > 1000:
            raise ValueError("factorielle trop grande")
        return _FONCTIONS[noeud.func.id](*args)
    raise ValueError("expression non autorisée")


def _nettoyer(expression):
    """Accepte les écritures "humaines" : 2 340, 17,5 %, 3 × 4, 2^10, 10 ÷ 4."""
    e = expression.strip().replace("×", "*").replace("÷", "/").replace("^", "**")
    e = e.replace(" ", " ").replace(" ", " ").replace("−", "-")
    e = re.sub(r"(?<=\d) (?=\d{3}\b)", "", e)              # 2 340 -> 2340
    if not re.search(r"[a-z]\s*\(", e, re.IGNORECASE):      # pas de fonction -> la virgule est décimale
        e = re.sub(r"(?<=\d),(?=\d)", ".", e)               # 17,5 -> 17.5
    e = re.sub(r"(\d+(?:\.\d+)?)\s*%\s*(de|d'|of)\s*", r"(\1/100)*", e)   # 17.5 % de 2340 -> (17.5/100)*2340
    e = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", e)      # 17.5 % -> (17.5/100)
    e = re.sub(r"\s*(€|\beuros?\b|\beur\b)", "", e, flags=re.IGNORECASE)  # 89 € -> 89
    return e


AIDE = ("Écris uniquement un calcul avec des NOMBRES et + - * / ** ( ), "
        "par exemple « 2340 * 17.5 / 100 ».")


def formater_nombre(x):
    """409.5 -> "409,5" ; 7006652 -> "7 006 652" (format français)."""
    if isinstance(x, float) and x.is_integer() and abs(x) < 1e15:
        x = int(x)
    if isinstance(x, int):
        return f"{x:,}".replace(",", " ")
    if abs(x) < 1e-4 or abs(x) >= 1e15:                    # tout petit ou énorme : notation 1e-05
        return f"{x:.6g}"
    entier, _, decimales = f"{x:.10f}".rstrip("0").partition(".")
    entier = f"{int(entier):,}".replace(",", " ") if entier not in ("", "-") else entier
    if x < 0 and not entier.startswith("-"):
        entier = "-" + entier
    return entier + ("," + decimales if decimales else "")


def calculer(expression: str) -> str:
    """Calcule exactement une expression mathématique. À utiliser pour TOUT calcul (même simple) :
    additions, pourcentages, prix, moyennes, conversions, racines, puissances.

    Args:
        expression: le calcul écrit avec des nombres et + - * / ** % ( ), par exemple "2340 * 17.5 / 100" ou "sqrt(2025)"

    Returns:
        Le résultat exact du calcul.
    """
    # Une équation avec une inconnue (x + (x+1) = 1.10) : la calculatrice ne sait pas faire,
    # on le dit clairement au modèle pour qu'il ne réessaie pas en boucle
    expression = re.sub(r"(?<=\d)\s*[xX]\s*(?=\d)", " * ", expression)   # « 3 x 4 » = fois, pas une inconnue
    if "=" in expression or re.search(r"\b[xyzn]\b", expression):
        return ("Erreur : la calculatrice ne résout pas les équations (pas de x ni de =). "
                "Résous le problème toi-même en raisonnant, puis utilise calculer seulement "
                "pour un calcul avec des nombres connus. " + AIDE)
    try:
        resultat = _evaluer(ast.parse(_nettoyer(expression), mode="eval"))
    except ZeroDivisionError:
        return "Erreur : division par zéro."
    except (ValueError, SyntaxError, TypeError, OverflowError):
        return f"Erreur : je n'ai pas pu calculer « {expression} ». " + AIDE
    # Un résultat infini (1e308 * 10 = inf) ou indéfini (inf - inf = nan), ou un nombre complexe
    # ((-8) ** 0.5) n'est pas une vraie réponse : on le refuse clairement
    if isinstance(resultat, complex) or (isinstance(resultat, float) and not math.isfinite(resultat)):
        return (f"Erreur : le résultat de « {expression} » n'est pas un nombre fini "
                "(infini, indéfini ou complexe). Vérifie le calcul.")
    return f"{expression} = {formater_nombre(resultat)}"


# ---------------------------------------------------------------
# 2. La date et l'heure
#    (la date du jour est déjà dans les instructions d'Atlas ; l'heure, non :
#     si on la mettait dans les instructions, elles changeraient à chaque minute
#     et Ollama ne pourrait plus réutiliser son cache -> réponses plus lentes)
# ---------------------------------------------------------------
def date_et_heure() -> str:
    """Donne la date et l'heure actuelles sur le PC de l'utilisateur (heure de France).

    Returns:
        La date et l'heure actuelles.
    """
    maintenant = datetime.datetime.now()
    return f"Nous sommes le {date_en_francais(maintenant)}, il est {maintenant:%H} h {maintenant:%M}."


def jours_entre(date: str) -> str:
    """Compte le nombre de jours entre aujourd'hui et une date (dans le futur ou le passé).
    Exemple : "dans combien de jours est Noël ?" -> date = "2026-12-25".

    Args:
        date: la date au format AAAA-MM-JJ, par exemple "2026-12-25"

    Returns:
        Le nombre de jours entre aujourd'hui et cette date.
    """
    if not isinstance(date, str):          # le modèle peut envoyer un nombre ou une liste
        return f"Erreur : la date doit être un texte au format AAAA-MM-JJ (reçu : {date!r})."
    try:
        cible = datetime.date.fromisoformat(date.strip()[:10])
    except ValueError:
        return f"Erreur : « {date} » n'est pas une date au format AAAA-MM-JJ."
    aujourd_hui = datetime.date.today()
    ecart = (cible - aujourd_hui).days
    jour = date_en_francais(cible)
    if ecart > 0:
        return f"Le {jour} est dans {ecart} jour(s) (aujourd'hui : {date_en_francais(aujourd_hui)})."
    if ecart < 0:
        return f"Le {jour} était il y a {-ecart} jour(s) (aujourd'hui : {date_en_francais(aujourd_hui)})."
    return f"Le {jour}, c'est aujourd'hui."


def decaler_jour(jour: str, nombre_de_jours: int) -> str:
    """Donne le jour de la semaine qu'on sera dans N jours (ou il y a N jours si N est négatif),
    en partant d'un jour de la semaine. Exemple : mercredi + 10 jours -> samedi.

    Args:
        jour: le jour de départ, par exemple "mercredi"
        nombre_de_jours: le nombre de jours à ajouter (négatif pour revenir en arrière)

    Returns:
        Le jour de la semaine d'arrivée.
    """
    if not isinstance(jour, str):
        return f"Erreur : le jour doit être un texte (lundi, mardi, …), reçu : {jour!r}."
    nom = jour.strip().lower().replace("é", "e")
    noms = [j.replace("é", "e") for j in JOURS]
    if nom not in noms:
        return f"Erreur : « {jour} » n'est pas un jour de la semaine (lundi, mardi, …)."
    try:
        n = int(nombre_de_jours)
    except (TypeError, ValueError):
        return f"Erreur : « {nombre_de_jours} » n'est pas un nombre de jours."
    arrivee = JOURS[(noms.index(nom) + n) % 7]
    signe = f"+ {n}" if n >= 0 else f"- {-n}"
    return f"{JOURS[noms.index(nom)].capitalize()} {signe} jour(s) = {arrivee}."


OUTILS = [calculer, date_et_heure, jours_entre, decaler_jour]
PAR_NOM = {f.__name__: f for f in OUTILS}

# On ne propose les outils au modèle QUE si le message en a l'air d'avoir besoin :
# sinon les instructions des outils rallongent le message pour rien (un peu plus lent sur CPU).
# Quand proposer les outils au modèle : voir intentions.py (BESOIN_OUTIL, QUESTION_CODE)
from intentions import BESOIN_OUTIL, QUESTION_CODE, besoin_outil  # noqa: E402,F401


# Parfois le petit modèle écrit l'appel d'outil comme du TEXTE au lieu de le déclencher :
#   <tool> {"name": "calculer", "arguments": {"expression": "..."}} </tool>
# On le repère pour l'exécuter quand même, et on l'efface de la réponse affichée.
BALISE_OUTIL = re.compile(r"<(tool_call|tool)>\s*")


def appels_dans_le_texte(texte):
    """Renvoie (liste de (nom, arguments), texte sans les appels écrits en texte)."""
    import json
    appels, morceaux_a_effacer = [], []
    for m in BALISE_OUTIL.finditer(texte):
        try:   # raw_decode lit UN objet JSON complet (même avec des { } imbriqués) et dit où il finit
            donnees, fin = json.JSONDecoder().raw_decode(texte, m.end())
        except ValueError:
            continue
        if isinstance(donnees, dict) and donnees.get("name") in PAR_NOM:
            appels.append((donnees["name"], donnees.get("arguments") or {}))
            fermeture = re.match(r"\s*</(tool_call|tool)>", texte[fin:])
            morceaux_a_effacer.append((m.start(), fin + (fermeture.end() if fermeture else 0)))
    for debut, fin in reversed(morceaux_a_effacer):
        texte = texte[:debut] + texte[fin:]
    return appels, texte.strip()


def executer(nom, arguments):
    """Exécute l'outil demandé par le modèle et renvoie toujours un texte (jamais d'exception)."""
    fonction = PAR_NOM.get(nom)
    if fonction is None:
        return f"Erreur : l'outil « {nom} » n'existe pas."
    from collections.abc import Mapping
    arguments = arguments or {}
    if not isinstance(arguments, Mapping):  # ex. le modèle envoie une liste au lieu de {…}
        return f"Erreur : les paramètres de {nom} doivent être un objet {{nom: valeur}}."
    try:
        return fonction(**arguments)
    except TypeError as erreur:
        return f"Erreur : mauvais paramètres pour {nom} ({erreur})."
    except Exception as erreur:            # TOUTE autre erreur : Atlas ne doit jamais planter
        return f"Erreur : l'outil {nom} a échoué ({type(erreur).__name__} : {erreur})."


if __name__ == "__main__":
    # Petit test : python atlas/outils.py
    for exp in ["2340 * 17,5 %", "1234 × 5678", "sqrt(2025)", "(48 + 72) / 8 - 3",
                "89 * (1 - 30/100)", "2 340 + 0,5", "2^10", "1/3", "max(3, 7)", "10/0", "__import__('os')"]:
        print(calculer(exp))
    print(date_et_heure())
    print(jours_entre(f"{datetime.date.today().year}-12-25"))
