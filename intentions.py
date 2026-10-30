"""
intentions.py — Ce que Atlas DÉTECTE dans ton message, avant de répondre (étape 3, 29/10).

Pourquoi ? Pour un petit modèle, une détection automatique (regex) + un rappel ciblé marche
mieux qu'une longue consigne générale. Mais ces détecteurs étaient éparpillés dans
assistant.py et outils.py, sans tests : c'est comme ça que le bug de PARLE_DE_MOI
(« ma » qui attrapait « mais ») est passé inaperçu.
Maintenant : TOUS les détecteurs sont ici, et analyser(message) les applique d'un coup.
Chaque détecteur est vérifié sur un tableau de phrases dans tests_atlas.py (TestIntentions).

Règle : on n'ajoute pas un détecteur sans ajouter ses phrases de test.
Test rapide :  python atlas/intentions.py "ta phrase"
"""

import re
from dataclasses import dataclass

# ---------------------------------------------------------------
# 1. Date / heure ACTUELLE : on donne directement l'heure exacte au modèle
# ---------------------------------------------------------------
DEMANDE_DATE = re.compile(r"quel jour (sommes|on est|est-on|aujourd|c'est)|quelle date (sommes|on est|aujourd)|"
                          r"quelle est la date|on est le combien|on est quel jour|quelle heure|heure est|l'heure qu|"
                          r"date d'aujourd", re.IGNORECASE)

# ---------------------------------------------------------------
# 2. Actualité (match, bourse, météo…) : rappel « tu n'as pas accès à Internet »
# ---------------------------------------------------------------
ACTUALITE = re.compile(
    r"\b(hier|ce soir|cette semaine|en ce moment|actuellement|derni[eè]re?s? (nouvelles|news|infos?)|"
    r"m[ée]t[ée]o|bourse|cours de l'action|cours (exact|actuel)|action \w+ (à|a) la cl[oô]ture|"
    r"bitcoin|r[ée]sultat du match|actualit[ée]|news)\b",          # (pas « qui a gagné » seul :
                                                                     #  « la coupe du monde 98 » c'est de l'histoire)
    re.IGNORECASE)

# ---------------------------------------------------------------
# 3. Question sur ATLAS lui-même (« et toi ? ») : pas de documents + rappel des rôles
# ---------------------------------------------------------------
SUR_ATLAS = re.compile(r"\btoi\b|qui es[- ]tu|tu es qui|t'es qui|\bes[- ]tu\b", re.IGNORECASE)

# ---------------------------------------------------------------
# 4. Mémoire : commandes (retiens / oublie) et « le message parle de l'utilisateur »
# ---------------------------------------------------------------
# Étape 1 (29/10) : \b après chaque verbe (sinon « Notes de cours » donnait le souvenir
# « S de cours »), et « note » seulement avec « que » ou « : » (« Note bien ce cours » = pas une commande)
RETENIR = re.compile(r"^\s*(?:(?:retiens|souviens[- ]toi|rappelle[- ]toi|n['’]oublie pas)\b\s*(?:que\b|:)?"
                     r"|note\b\s*(?:que\b|:))\s*(?P<fait>.+)", re.IGNORECASE | re.DOTALL)
OUBLIER = re.compile(r"^\s*oublie\b\s*(?:que\b|:)?\s*(?P<quoi>.+)", re.IGNORECASE | re.DOTALL)
# On ne lance la mémoire automatique que si le message parle de toi (économise le processeur).
# Étape 1 : \b à la FIN aussi. Avant, « ma » attrapait « mais », « maths » ; « mon » -> « monde » ;
# « mes » -> « message » ; « moi » -> « mois » : la mémoire partait avec presque tous les messages.
# « -moi » après un verbe (« explique-moi », « dis-moi », « donne-moi ») est une demande, pas une
# info sur l'utilisateur : sinon « Explique-moi les embeddings » envoyait sa mémoire (souvenir cité
# en exemple d'embedding, 29/10). (?<!-) = « pas précédé d'un tiret ».
PARLE_DE_MOI = re.compile(r"\b(?:je|mon|ma|mes)\b|(?<!-)\bmoi\b|\b[jm]['’]", re.IGNORECASE)
SOUVENIR = re.compile(r"souvien|rappelle|sais (sur|de) moi|connais[- ]tu|qui suis", re.IGNORECASE)
# Étape 10 : une question sur TOUT ce qu'Atlas sait de l'utilisateur -> on envoie toute la mémoire
# (sinon, seulement les souvenirs liés au message : voir souvenirs.py)
TOUT_SUR_MOI = re.compile(r"sais[- ](?:tu )?(?:sur|de) moi|qui suis[- ]je|tout ce que tu sais|"
                          r"connais[- ]tu de moi|te souviens de moi|quoi sur moi", re.IGNORECASE)

# ---------------------------------------------------------------
# 5. Outils : proposés seulement si le message ressemble à un calcul ou une date
# ---------------------------------------------------------------
BESOIN_OUTIL = re.compile(
    r"\d|calcul|combien|pourcent|racine|moyenne|total|prix|co[uû]t|heure|date|jour|semaine|"
    r"mois|ann[ée]e|anniversaire|no[ëe]l|ramadan|a[iï]d|[+*/=×÷^%]", re.IGNORECASE)
# … sauf pour une question de CODE : les chiffres y sont du code (len([4, 8])), pas un calcul
QUESTION_CODE = re.compile(r"`|\bpython\b|\bcode\b|\bfonction\b|\bscript\b|\bdef \w|\w+\(\[",
                           re.IGNORECASE)

# Moins de 4 mots (« ça va ? ») : pas besoin de chercher dans tes documents
MOTS_MIN_DOCUMENTS = 4


@dataclass(frozen=True)
class Intentions:
    """Le résultat de analyser() : une case vraie/fausse par détecteur."""
    outils: bool          # proposer les outils (calcul, date…)
    date: bool            # demande la date ou l'heure actuelle
    actualite: bool       # question d'actualité
    sur_atlas: bool       # question sur Atlas lui-même
    parle_de_moi: bool    # le message parle de l'utilisateur (mémoire automatique)
    souvenir: bool        # il demande ce dont Atlas se souvient
    documents: bool       # assez long pour chercher dans les documents (et pas sur Atlas)
    tout_sur_moi: bool = False   # « qu'est-ce que tu sais sur moi ? » : toute la mémoire

    @property
    def avec_memoire(self):
        """Envoyer la mémoire au modèle ? Seulement si le message parle de l'utilisateur
        (sinon le petit modèle récite « Tu es en formation… » partout)."""
        return self.parle_de_moi or self.souvenir


def besoin_outil(message):
    return bool(BESOIN_OUTIL.search(message)) and not QUESTION_CODE.search(message)


def analyser(message):
    """Applique tous les détecteurs au message, d'un coup."""
    sur_atlas = bool(SUR_ATLAS.search(message))
    return Intentions(
        outils=besoin_outil(message),
        date=bool(DEMANDE_DATE.search(message)),
        actualite=bool(ACTUALITE.search(message)),
        sur_atlas=sur_atlas,
        parle_de_moi=bool(PARLE_DE_MOI.search(message)),
        souvenir=bool(SOUVENIR.search(message)),
        documents=len(message.split()) >= MOTS_MIN_DOCUMENTS and not sur_atlas,
        tout_sur_moi=bool(TOUT_SUR_MOI.search(message)),
    )


if __name__ == "__main__":
    import sys
    phrase = " ".join(sys.argv[1:]) or "Quelle heure est-il ? Je suis pressé"
    print(phrase)
    for nom, valeur in vars(analyser(phrase)).items():
        print(f"  {nom:13} {'✅' if valeur else '·'}")
