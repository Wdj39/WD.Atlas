"""
ton.py — Garde-fous automatiques sur la FORME des réponses d'Atlas.

Pourquoi ? Le modèle 🧠 Intelligent répond juste, mais il en fait trop : 3 à 5 emojis
et 2 ou 3 « Ya rabi / sahbi » par réponse, alors que la consigne dit 1 ou 2 emojis et
une expression de temps en temps. Une consigne, un petit modèle la suit « à peu près » ;
un garde-fou en Python, lui, est GARANTI.

- limiter_emojis : garde les 2 premiers emojis, retire les suivants
- limiter_darija : garde la 1re interjection (« Sahbi ! », « Ya rabi, », « …, khouya. »),
                   retire les suivantes. On ne touche qu'aux interjections (en début ou en fin
                   de phrase), jamais à un mot au milieu d'une phrase, pour ne pas casser le sens.
- retirer_deformees (v5.4) : retire TOUS les mots darija inventés par le modèle (« Saah ! »,
                   « Sahto, », « afia ! »), même règle de position (interjection seulement).
- retirer_drapeaux (étape 8) : Windows n'affiche PAS les drapeaux en emoji : 🇦🇺 devient les
                   lettres « AU » (« C'est Canberra AU »). On les retire tous.
Test : python atlas/ton.py
"""

import re

MAX_EMOJIS = 2
MAX_DARIJA = 1

# Emojis : les grands blocs Unicode d'emojis + symboles divers (☀ ✨ ⭐ …) ;
# un drapeau (🇩🇿) = 2 caractères « indicateurs régionaux » qui comptent pour 1
_BASE = "[\U0001F000-\U0001FAFF☀-➿⭐⭕⌚-⏿]"
EMOJI = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2}|" + _BASE + ")"      # drapeau, ou emoji simple
    "[️\U0001F3FB-\U0001F3FF]*"                      # variante, couleur de peau
    "(?:‍" + _BASE + "[️]?)*"                   # emoji composé avec liaison (🧑‍💻)
)

EXPRESSIONS = (r"(?:ya rabi|ya rab|sa+h+bi|khouya|sa+ ?h+a|sa+h+e|in[cs]?h+'?all?ah?|wallah|yallah|"
               r"hamdou?llah)")
# Interjection en DÉBUT de phrase : « Sahbi ! », « Ya rabi, », « Inchallah… »
DEBUT = re.compile(r"((?:^|[.!?…\U0001F000-\U0001FAFF☀-➿]\s+|\n\s*)[*_]*)" + EXPRESSIONS +
                   r"\b\s*[!,.…]*\s*", re.IGNORECASE)
# Interjection en FIN de phrase : « …, sahbi ! », « … khouya. »
FIN = re.compile(r"[ ,—–-]+(?:mon\s+)?" + EXPRESSIONS + r"\b(?=\s*[!.?…)]|\s*$)", re.IGNORECASE)


# Mots darija DÉFORMÉS par le modèle (vus au banc d'essai : « Saah ! », « Sahto, », « Sahtouf »,
# « afia ! », « Sa houba ») : ils ne veulent rien dire, on les retire TOUS (pas seulement au-delà
# d'un). Les mots autorisés (sahbi, saha, sahe…) ne sont pas touchés : « sa++h++ » est possessif
# (Python 3.11+) pour que « Saahbi » ou « sahha » ne soient jamais vus comme déformés.
DEFORMEE = (r"(?:sa++h++(?!(?:a|e|bi)\b)(?!ara|el\b|raoui)[a-zà-ÿ]*"      # pas Sahara, Sahel
            r"|sa\s+houba|(?:l')?a+fia)")
_FIN_DE_PHRASE = r"(?=\s*(?:[!,.…]|$|[\U0001F000-\U0001FAFF☀-➿]))"   # suivi de ! , . … emoji ou fin
DEBUT_DEFORMEE = re.compile(r"((?:^|[.!?…\U0001F000-\U0001FAFF☀-➿]\s+|\n\s*)[*_]*)" + DEFORMEE +
                            r"\b" + _FIN_DE_PHRASE + r"\s*[!,.…]*\s*", re.IGNORECASE)
FIN_DEFORMEE = re.compile(r"[ ,—–-]+" + DEFORMEE + r"\b(?=\s*[!.?…]|\s*$)", re.IGNORECASE)


def retirer_deformees(texte):
    """Retire les interjections darija déformées, seulement en position d'interjection
    (début de phrase suivi de ! , . ou fin de phrase) : jamais un mot au milieu d'une phrase."""
    m = DEBUT_DEFORMEE.search(texte)
    while m:
        garde = m.group(1)
        texte = texte[:m.start()] + garde + texte[m.end():]
        texte = _majuscule_apres(texte, m.start() + len(garde))
        m = DEBUT_DEFORMEE.search(texte, m.start() + len(garde))
    return FIN_DEFORMEE.sub("", texte)


# Un drapeau = 2 « indicateurs régionaux » (🇦 + 🇺 = 🇦🇺). Un indicateur seul (réponse coupée) aussi.
DRAPEAU = re.compile("[\U0001F1E6-\U0001F1FF]{1,2}")
# Un drapeau suivi d'une nouvelle phrase (« 1962 🇩🇿 Sa fête… ») servait de fin de phrase :
# on le remplace par un point (sinon « 1962 Sa houba » n'est plus vu comme un début de phrase)
DRAPEAU_ENTRE_PHRASES = re.compile("[ \t]*[\U0001F1E6-\U0001F1FF]{1,2}(?=[ \t]+[A-ZÀ-ÖØ-Ý])")


def retirer_drapeaux(texte):
    return DRAPEAU.sub("", DRAPEAU_ENTRE_PHRASES.sub(".", texte))


def limiter_emojis(texte, maximum=MAX_EMOJIS):
    compte = 0

    def garder(m):
        nonlocal compte
        compte += 1
        return m.group(0) if compte <= maximum else ""

    return EMOJI.sub(garder, texte)


def espaces_propres(texte):
    """Après des retraits : pas de double espace, pas d'espace en fin de ligne."""
    texte = re.sub(r"[ \t]{2,}", " ", texte)
    texte = re.sub(r"[ \t]+(\n|$)", r"\1", texte)
    # (on ne touche pas à l'espace avant ! ? : ; qui est correcte en français)
    return re.sub(r" +([,.…])(?=\s|$)", r"\1", texte).strip() if texte.strip() else texte


def _majuscule_apres(texte, position):
    """Met une majuscule à la 1re lettre qui suit position (début de phrase après un retrait)."""
    for i in range(position, len(texte)):
        if texte[i].isalpha():
            return texte[:i] + texte[i].upper() + texte[i + 1:]
        if not texte[i].isspace() and texte[i] not in "*_":
            return texte
    return texte


def limiter_darija(texte, maximum=MAX_DARIJA):
    """Garde les `maximum` premières interjections darija, retire les suivantes."""
    debuts = list(DEBUT.finditer(texte))
    # Une interjection seule (« 📊 saha ! ») est À LA FOIS en début et en fin de phrase :
    # on ne la compte qu'une fois (sinon la 2e « copie » était retirée et laissait « 📊 ! »)
    fins = [m for m in FIN.finditer(texte)
            if not any(m.start() < d.end() and d.start() < m.end() for d in debuts)]
    occurrences = sorted([("debut", m) for m in debuts] + [("fin", m) for m in fins],
                         key=lambda x: x[1].start())
    a_retirer = occurrences[maximum:]
    for genre, m in reversed(a_retirer):                    # de la fin vers le début
        if genre == "debut":
            garde = m.group(1)                                 # la ponctuation d'avant reste
            texte = texte[:m.start()] + garde + texte[m.end():]
            texte = _majuscule_apres(texte, m.start() + len(garde))
        else:
            texte = texte[:m.start()] + texte[m.end():]
    return texte


def nettoyer_ton(texte):
    # Les drapeaux d'abord : retirés, ils ne comptent pas dans les 2 emojis autorisés
    return espaces_propres(limiter_darija(retirer_deformees(limiter_emojis(retirer_drapeaux(texte)))))


if __name__ == "__main__":
    exemples = [
        "9 moutons 🐑 Sahto, il ne les voit pas tous, mais c'est bien ça !",
        "H₂O 🌊 Saah ! 💧",
        "Non, moi je suis une IA : c'est toi qui es en formation ! 🚀 Sahtouf, on avance dans quoi ?",
        "L'Algérie est devenue indépendante en 1962 🇩🇿 Sa houba, Sami !",
        "Le Sahara est immense ! Sa voiture est rouge. Saha, bien joué !",
        "Sahbi ! 😄 La capitale de l'Australie, c'est **Canberra** 😄 Ya rabi, c'est fou 🇦🇺🎉",
        "Ya rabi ! 🙌 Le résultat est **7 006 652**. Saahbi, c'est un gros calcul, khouya ! 💪",
        "C'est Victor Hugo 📚",
        "Un ami, c'est un sahbi en darija.",
    ]
    for e in exemples:
        print(e, "\n  ->", nettoyer_ton(e), "\n")
