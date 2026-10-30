"""
Étape 10 (30/10) : la mémoire PERTINENTE.

Avant : dès que le message parlait de l'utilisateur, TOUS les souvenirs partaient au modèle.
Résultat : « Explique-moi ma formation » -> le modèle citait aussi un souvenir sans rapport (son plat préféré).
Maintenant : on ne garde que les souvenirs liés au message, comme pour les documents :
    - par le SENS  : embeddings (qwen3-embedding), similarité cosinus >= SEUIL_SENS
    - par les MOTS : un mot important en commun (« formation », « Python »…)
Les vecteurs des souvenirs sont gardés en RAM (calculés une seule fois par souvenir) :
aucun fichier n'est écrit.

Diagnostic (avec Ollama allumé), pour régler le seuil :
    python atlas/souvenirs.py "Parle-moi de ma formation"
"""
import numpy as np

from documents import MODELE_EMBEDDING, mots_cles

# Le modèle d'embedding range mieux quand on lui dit ce qu'on cherche (comme pour les documents)
CONSIGNE_SOUVENIR = ("Instruct: Étant donné un message de l'utilisateur, retrouve les informations "
                     "sur lui qui aident à y répondre\nQuery: ")


# Mots trop vagues pour relier un message à un souvenir (« j'adore le Python » ne doit pas
# ramener « j'adore les lasagnes ») : verbes courants et petits mots que mots_cles() garde
MOTS_VAGUES = {"adore", "aime", "aimes", "parle", "dire", "dis", "aider", "aide", "chez", "encore",
               "mis", "peux", "fais", "fait", "veux", "explique", "sais", "souviens", "rappelle",
               "rappelles", "connais", "faire", "avoir", "etre", "vraiment", "beaucoup", "trop"}


def mots_forts(texte):
    return {m for m in mots_cles(texte) if len(m) >= 3 and m not in MOTS_VAGUES}


class Souvenirs:
    SEUIL_SENS = 0.48      # mesuré le 30/10 : liés 0,50-0,51 ; hors sujet jusqu'à 0,45 (embedding vs formation IA)
    MAX = 5                # jamais plus de 5 souvenirs dans le prompt

    def __init__(self, client):
        self.client = client
        self.vecteurs = {}             # texte du souvenir -> vecteur normalisé (cache en RAM)

    def _vectoriser(self, textes):
        reponse = self.client.embed(model=MODELE_EMBEDDING, input=list(textes), keep_alive="5m")
        v = np.array(reponse.embeddings, dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True).clip(min=1e-9)

    def scores(self, message, faits):
        """[(score de sens, mots en commun, fait)] pour chaque souvenir, du plus proche au moins proche."""
        manquants = [f for f in faits if f not in self.vecteurs]
        if manquants:                                    # 1 seul appel pour tous les nouveaux
            for fait, v in zip(manquants, self._vectoriser(manquants)):
                self.vecteurs[fait] = v
        q = self._vectoriser([CONSIGNE_SOUVENIR + message])[0]
        mots = mots_forts(message)
        resultats = [(float(self.vecteurs[f] @ q), len(mots & mots_forts(f)), f) for f in faits]
        return sorted(resultats, key=lambda r: (-r[0], -r[1]))

    def choisir(self, message, faits, tout=False):
        """Les souvenirs à envoyer au modèle pour ce message.
        tout=True (« qu'est-ce que tu sais sur moi ? ») : on envoie tout, c'est la question."""
        faits = list(faits)
        if tout or not faits:
            return faits
        try:
            gardes = [f for sens, communs, f in self.scores(message, faits)
                      if sens >= self.SEUIL_SENS or communs > 0]
        except Exception as e:           # Ollama éteint, modèle absent… : comme avant, on envoie tout
            print(f"[souvenirs] erreur : {e} -> tous les souvenirs")
            return faits
        # On garde l'ordre de la mémoire (le plus ancien d'abord) : le prompt ne dépend que du contenu
        gardes = set(gardes[:self.MAX])
        return [f for f in faits if f in gardes]


if __name__ == "__main__":
    # Diagnostic : LIT memoire.json (sans rien modifier) et affiche le score de chaque souvenir
    import json
    import os
    import sys

    import ollama

    message = " ".join(sys.argv[1:]) or "Parle-moi de ma formation"
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees_assistant", "memoire.json")
    with open(chemin, encoding="utf-8") as f:
        faits = json.load(f)
    s = Souvenirs(ollama.Client())
    print(f"Message : {message}\n")
    for sens, communs, fait in s.scores(message, faits):
        garde = "GARDÉ " if sens >= s.SEUIL_SENS or communs else "      "
        print(f"{garde} sens {sens:.2f}  mots communs {communs}  {fait}")
    print(f"\n(seuil de sens : {s.SEUIL_SENS} ; un mot en commun suffit aussi)")
