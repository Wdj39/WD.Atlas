"""
documents.py — La bibliothèque d'Atlas (RAG : Retrieval-Augmented Generation).

Le principe, en 3 temps :
1. DÉCOUPER  : chaque document (PDF, Word, texte) est coupé en petits morceaux.
2. VECTORISER: un modèle d'"embedding" transforme chaque morceau en un vecteur
               de nombres qui représente son SENS (des textes proches = vecteurs proches).
               C'est la même idée que les embeddings de ton mini-GPT !
3. CHERCHER  : quand tu poses une question, on la vectorise aussi, et on donne au
               modèle les morceaux dont le vecteur est le plus proche.

Tout est stocké en local dans donnees_assistant/documents/.
"""

import json
import math
import os
import re
import shutil

import numpy as np

MODELE_EMBEDDING = "qwen3-embedding:0.6b"   # multilingue (français inclus), ~640 Mo
TAILLE_MORCEAU = 900                        # caractères par morceau
CHEVAUCHEMENT = 150                         # on répète un peu de texte entre 2 morceaux
                                            # pour ne pas couper une idée en deux

# Qwen3-Embedding recommande une consigne devant les QUESTIONS (pas devant les documents)
CONSIGNE_QUESTION = ("Instruct: Étant donné une question, retrouve les passages "
                     "de documents qui y répondent\nQuery: ")


class Bibliotheque:
    def __init__(self, dossier, client):
        self.dossier = dossier
        self.dossier_fichiers = os.path.join(dossier, "fichiers")
        self.fichier_index = os.path.join(dossier, "index.json")
        self.client = client
        os.makedirs(self.dossier_fichiers, exist_ok=True)
        self.morceaux = []      # [{"source": "cours.pdf", "page": 3, "texte": "..."}]
        self.vecteurs = None    # tableau numpy (nb_morceaux, dimension)
        self._charger_index()

    # -----------------------------------------------------------
    # Sauvegarde / chargement de l'index
    # -----------------------------------------------------------
    def _charger_index(self):
        try:
            with open(self.fichier_index, "r", encoding="utf-8") as f:
                donnees = json.load(f)
            self.morceaux = donnees["morceaux"]
            self.vecteurs = np.array(donnees["vecteurs"], dtype=np.float32) if donnees["vecteurs"] else None
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            self.morceaux, self.vecteurs = [], None

    def _sauver_index(self, morceaux=None, vecteurs=None):
        """Sauvegarde ATOMIQUE : on écrit d'abord un fichier temporaire, puis os.replace()
        le met à la place de l'ancien d'un seul coup. Si le PC plante en pleine écriture,
        l'ancien index reste intact (au pire, il reste un .tmp inutile)."""
        if morceaux is None:
            morceaux, vecteurs = self.morceaux, self.vecteurs
        ecrire_atomique(self.fichier_index,
                        lambda f: json.dump({"modele": MODELE_EMBEDDING, "morceaux": morceaux,
                                             "vecteurs": [] if vecteurs is None else
                                             np.round(vecteurs, 5).tolist()}, f, ensure_ascii=False))

    # -----------------------------------------------------------
    # Le modèle d'embedding est-il installé dans Ollama ?
    # On vérifie le nom EXACT (qwen3-embedding:0.6b) : avant, n'importe quel qwen3-embedding
    # (4b, 8b…) était accepté, alors que _vectoriser demande précisément le 0.6b.
    # -----------------------------------------------------------
    def disponible(self):
        try:
            noms = [m.model for m in self.client.list().models]
        except Exception:
            return False
        return any(nom_complet(n) == nom_complet(MODELE_EMBEDDING) for n in noms)

    def _vectoriser(self, textes):
        """Textes -> vecteurs normalisés (longueur 1), par paquets de 16."""
        resultat = []
        for i in range(0, len(textes), 16):
            reponse = self.client.embed(model=MODELE_EMBEDDING, input=textes[i:i + 16],
                                        keep_alive="5m")
            resultat.extend(reponse.embeddings)
        v = np.array(resultat, dtype=np.float32)
        return v / np.linalg.norm(v, axis=1, keepdims=True).clip(min=1e-9)

    # -----------------------------------------------------------
    # 1. Lire un fichier -> liste de (page, texte)
    # -----------------------------------------------------------
    @staticmethod
    def _lire(chemin):
        ext = os.path.splitext(chemin)[1].lower()
        if ext == ".pdf":
            from pypdf import PdfReader
            return [(i + 1, page.extract_text() or "") for i, page in enumerate(PdfReader(chemin).pages)]
        if ext == ".docx":
            import docx
            texte = "\n".join(p.text for p in docx.Document(chemin).paragraphs)
            return [(None, texte)]
        with open(chemin, "r", encoding="utf-8", errors="ignore") as f:   # .txt, .md, .py ...
            return [(None, f.read())]

    # -----------------------------------------------------------
    # 2. Découper en morceaux qui se chevauchent
    # -----------------------------------------------------------
    @staticmethod
    def _decouper(texte):
        texte = re.sub(r"[ \t]+", " ", texte)
        texte = re.sub(r"\n{3,}", "\n\n", texte).strip()
        morceaux, debut = [], 0
        while debut < len(texte):
            fin = min(debut + TAILLE_MORCEAU, len(texte))
            if fin < len(texte):                       # on coupe plutôt à la fin d'une phrase
                coupe = max(texte.rfind(". ", debut, fin), texte.rfind("\n", debut, fin))
                if coupe > debut + TAILLE_MORCEAU // 2:
                    fin = coupe + 1
            morceau = texte[debut:fin].strip()
            if len(morceau) > 40:
                morceaux.append(morceau)
            if fin >= len(texte):
                break
            debut = fin - CHEVAUCHEMENT
        return morceaux

    # -----------------------------------------------------------
    # Ajouter / supprimer des documents
    # -----------------------------------------------------------
    def ajouter(self, chemin_source):
        """Copie le fichier dans la bibliothèque, le découpe et le vectorise.
        Renvoie le nombre de morceaux créés.
        Ordre « sans perte » : on fait d'abord tout ce qui peut échouer (lire, vectoriser)
        SANS toucher à la bibliothèque. Si ça rate (PDF illisible, Ollama arrêté…), l'ancien
        fichier et l'ancien index restent intacts. On ne remplace qu'à la toute fin."""
        nom = os.path.basename(chemin_source)
        destination = os.path.join(self.dossier_fichiers, nom)

        # 1. Lire et vectoriser le NOUVEAU fichier (depuis sa place d'origine)
        nouveaux = []
        for page, texte in self._lire(chemin_source):
            for morceau in self._decouper(texte):
                nouveaux.append({"source": nom, "page": page, "texte": morceau})
        if not nouveaux:
            return 0                                    # rien de lisible : on ne touche à rien
        # Le nom du fichier aide la recherche : on le met devant chaque morceau
        vecteurs = self._vectoriser([f"[{m['source']}] {m['texte']}" for m in nouveaux])

        # 2. Préparer le nouvel index EN MÉMOIRE (sans modifier self) : les anciens morceaux
        #    de ce fichier (s'il est ré-ajouté) sont remplacés par les nouveaux
        garder = [i for i, m in enumerate(self.morceaux) if m["source"] != nom]
        morceaux = [self.morceaux[i] for i in garder] + nouveaux
        if garder and self.vecteurs is not None:
            vecteurs = np.vstack([self.vecteurs[garder], vecteurs])

        # 3. Copier le fichier sous un nom temporaire, sauver l'index, puis mettre le fichier
        #    à sa place. Si quelque chose échoue avant la fin, on efface le temporaire.
        copie = os.path.abspath(chemin_source) != os.path.abspath(destination)
        temporaire = destination + ".tmp"
        try:
            if copie:
                shutil.copy(chemin_source, temporaire)
            self._sauver_index(morceaux, vecteurs)
            if copie:
                os.replace(temporaire, destination)
        except BaseException:
            if copie and os.path.exists(temporaire):
                os.remove(temporaire)
            raise
        # 4. Tout a réussi : on met à jour la bibliothèque en mémoire
        self.morceaux, self.vecteurs = morceaux, vecteurs
        return len(nouveaux)

    def supprimer(self, nom, effacer_fichier=True):
        garder = [i for i, m in enumerate(self.morceaux) if m["source"] != nom]
        if len(garder) != len(self.morceaux):
            self.morceaux = [self.morceaux[i] for i in garder]
            self.vecteurs = self.vecteurs[garder] if garder else None
            self._sauver_index()
        if effacer_fichier:
            try:
                os.remove(os.path.join(self.dossier_fichiers, nom))
            except FileNotFoundError:
                pass

    def liste(self):
        """{nom_du_document: nombre_de_morceaux}"""
        compte = {}
        for m in self.morceaux:
            compte[m["source"]] = compte.get(m["source"], 0) + 1
        return compte

    # -----------------------------------------------------------
    # 3. Chercher les morceaux qui répondent à une question : recherche HYBRIDE
    #    a) par le SENS   (embeddings)  : trouve "inscrit jusqu'à quand" même si le texte dit
    #                                     "date de fin estimée"
    #    b) par MOTS-CLÉS (BM25)        : trouve les noms, numéros, codes exacts ("12345",
    #                                     "Dupont"), que les embeddings ratent souvent
    #    c) on FUSIONNE les deux classements (RRF : Reciprocal Rank Fusion)
    # -----------------------------------------------------------
    # Seuils réglés sur les mesures du 29/10 (python atlas/banc_essai.py --documents) :
    # questions sur les documents : sens 0,56 à 0,75 ; toutes les autres : 0,42 au maximum.
    # (Mesuré avec une petite bibliothèque : à revérifier quand tu auras ajouté d'autres documents.)
    SEUIL_SENS = 0.50          # trouvé par le sens seul
    SEUIL_AVEC_MOTS = 0.43     # trouvé par les mots-clés : il faut quand même un sens minimum

    def chercher(self, question, k=4, seuil=SEUIL_SENS):
        if self.vecteurs is None or not self.morceaux:
            return []
        # a) Par le sens
        q = self._vectoriser([CONSIGNE_QUESTION + question])[0]
        sens = self.vecteurs @ q                       # similarité cosinus (vecteurs normalisés)
        rang_sens = [int(i) for i in np.argsort(-sens)[:10] if sens[i] >= self.SEUIL_AVEC_MOTS]

        # b) Par mots-clés
        mots = bm25(question, self.morceaux)
        rang_mots = [i for i in sorted(range(len(mots)), key=lambda i: -mots[i][0])[:10]
                     if mots[i][0] > 0]
        if rang_mots:
            meilleur = mots[rang_mots[0]][0]
            nb_termes = len(set(mots_cles(question)))
            # On ne garde un résultat "mots-clés" que s'il est vraiment bon :
            # proche du meilleur score ET (au moins 2 mots de la question, ou un mot rare)
            rang_mots = [i for i in rang_mots if mots[i][0] >= 0.5 * meilleur and
                         (mots[i][1] >= min(2, nb_termes) or mots[i][2])]

        # c) Fusion : chaque classement donne 1/(60 + rang) points
        points = {}
        for classement in (rang_sens, rang_mots):
            for rang, i in enumerate(classement):
                points[i] = points.get(i, 0) + 1 / (60 + rang)
        # Trouvé par le sens seul : il doit dépasser le seuil ; trouvé aussi par les mots-clés :
        # un seuil plus bas suffit (les deux méthodes sont d'accord)
        gardes = [i for i in points if sens[i] >= seuil or
                  (i in rang_mots and sens[i] >= self.SEUIL_AVEC_MOTS)]
        gardes.sort(key=lambda i: -points[i])
        return [dict(self.morceaux[i], score=float(sens[i]), mots_cles=i in rang_mots)
                for i in gardes[:k]]


# ---------------------------------------------------------------
# Petits outils
# ---------------------------------------------------------------
def nom_complet(modele):
    """Ollama : un nom sans étiquette veut dire « :latest » (« mistral » = « mistral:latest »)."""
    return modele if ":" in modele else modele + ":latest"


def ecrire_atomique(chemin, ecrire):
    """Écrit un fichier sans risque de le laisser à moitié écrit.
    ecrire(f) écrit le contenu dans le fichier ouvert f. On écrit dans un fichier temporaire
    (dans le même dossier), on force l'écriture sur le disque, puis os.replace() remplace
    l'ancien fichier d'un seul coup (opération atomique, même sous Windows)."""
    import tempfile
    dossier = os.path.dirname(os.path.abspath(chemin))
    descripteur, temporaire = tempfile.mkstemp(dir=dossier, prefix=os.path.basename(chemin) + ".",
                                               suffix=".tmp")
    try:
        with os.fdopen(descripteur, "w", encoding="utf-8") as f:
            ecrire(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporaire, chemin)
    except BaseException:
        try:
            os.remove(temporaire)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------
# BM25 : le classique de la recherche par mots-clés (utilisé par les moteurs de recherche)
# Score élevé si le morceau contient les mots de la question, surtout les mots RARES
# (un mot présent partout, comme "formation" dans un cours, compte peu).
# ---------------------------------------------------------------
MOTS_VIDES = set("""le la les l un une des de du d et ou en au aux a à ce ces cet cette c ca ça
est sont suis es être etre ai as avoir il elle ils elles je j tu te t me m moi toi on nous vous
qui que qu quoi quel quelle quels quelles dont où ou pour par sur dans avec sans pas ne n plus
mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs y se s si comme mais donc
est-ce quand comment combien pourquoi dit dis fait faire peux peut veux veut""".split())


def sans_accents(texte):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")


def mots_cles(texte):
    """'Quel est mon numéro RNCP ?' -> ['numero', 'rncp'] (minuscules, sans accents, sans mots vides)"""
    mots = re.findall(r"[a-z0-9]+", sans_accents(texte.lower()))
    return [m for m in mots if m not in MOTS_VIDES and (len(m) > 1 or m.isdigit())]


def bm25(question, morceaux, k1=1.5, b=0.75):
    """Pour chaque morceau : (score, nb de mots de la question trouvés, contient un mot rare ?)"""
    docs = [mots_cles(f"{m['source']} {m['texte']}") for m in morceaux]
    termes = set(mots_cles(question))
    n = len(docs)
    longueur_moy = sum(map(len, docs)) / max(n, 1)
    presence = {t: sum(1 for d in docs if t in d) for t in termes}
    idf = {t: math.log(1 + (n - presence[t] + 0.5) / (presence[t] + 0.5)) for t in termes}
    resultats = []
    for d in docs:
        compte = {}
        for mot in d:
            if mot in termes:
                compte[mot] = compte.get(mot, 0) + 1
        score = sum(idf[t] * c * (k1 + 1) / (c + k1 * (1 - b + b * len(d) / longueur_moy))
                    for t, c in compte.items())
        # "Mot rare" = un nombre ou un mot long présent dans peu de morceaux (nom propre, code…)
        rare = any((t.isdigit() and len(t) >= 2 or len(t) >= 6) and presence[t] <= max(1, n // 10)
                   for t in compte)
        resultats.append((score, len(compte), rare))
    return resultats
