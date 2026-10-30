"""
design.py — L'apparence d'Atlas.

Historique :
- étape 6 (29/10) : sorti d'assistant.py, sans rien changer ;
- refonte du 30/10 (choisie sur une page de maquettes) :
    · logo M2 : anneau d'or, croissant et étoile dorés sur fond vert ;
    · mise en page « B » : rail d'icônes à gauche, liste des conversations, discussion ;
    · couleurs « dosage 1 » : vert et or dominants, BLANC pour tes messages,
      ROUGE en petites touches (onglet actif, boutons « supprimer ») ;
    · fond animé Oasis gardé à l'identique (zellige qui tourne, reflet doré, ondes) ;
    · thème « Dunes vivantes » supprimé.

Pièges connus : Gradio retire « background » des règles sur body (-> fond peint sur
#atlas-decor) ; ne pas fixer max-width sur .gradio-container.
Aucune ressource Internet : polices installées sur le PC, CSS et JS locaux.
"""

import gradio as gr

# --- Les 4 couleurs (dosage 1) ---
VERT_NUIT = "#082621"     # fond
VERT = "#0C3B33"          # panneaux
OR = "#E2B95B"            # accent principal (boutons, titres, logo)
VERT_EAU = "#7FD1B9"      # accent secondaire (nom arabe, détails)
BLANC = "#F7F4EC"         # tes messages, textes forts
ROUGE = "#D9363E"         # petites touches : onglet actif, supprimer

# Le logo M2 (même dessin que atlas_m2.png / atlas_m2.ico). L'id du masque est unique sur la page.
LOGO_SVG = """<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs><mask id="atlas-m2-masque"><rect width="120" height="120" fill="white"/>
    <circle cx="66" cy="54" r="21" fill="black"/></mask></defs>
  <rect width="120" height="120" rx="28" fill="#082621"/>
  <circle cx="60" cy="60" r="44" fill="none" stroke="#E2B95B" stroke-width="5"/>
  <circle cx="60" cy="60" r="37" fill="none" stroke="#E2B95B" stroke-width="1.5" stroke-dasharray="3 4"/>
  <circle cx="54" cy="62" r="25" fill="#E2B95B" mask="url(#atlas-m2-masque)"/>
  <path d="M78 46 L80.5 53 L88 53 L82 57.5 L84 65 L78 60.5 L72 65 L74 57.5 L68 53 L75.5 53 Z" fill="#E2B95B"/>
</svg>"""

# Un seul thème depuis le 30/10 (« Dunes vivantes » retiré).
# Le dictionnaire est gardé : on pourra rajouter un thème plus tard (B, C…).
THEMES = {
    "oasis": "Oasis zellige",
}

# Base Gradio (polices, arrondis). Les vraies couleurs viennent du CSS ci-dessous.
VERT_GRADIO = gr.themes.Color(
    name="vert_atlas",
    c50="#E8F4F0", c100="#CFE3DB", c200="#A9C7BD", c300="#7FA397", c400="#4F7D70",
    c500="#2A6457", c600="#1E5A4E", c700="#16443B", c800="#0C3B33", c900="#082621", c950="#051A16",
)
OR_GRADIO = gr.themes.Color(
    name="or_atlas",
    c50="#FBF4E2", c100="#F6E6BD", c200="#F0D593", c300="#E9C673", c400="#E2B95B",
    c500="#D1A645", c600="#B48C34", c700="#8E6E28", c800="#6A521E", c900="#463614", c950="#2A200C",
)

theme = gr.themes.Soft(
    primary_hue=OR_GRADIO,
    secondary_hue=OR_GRADIO,
    neutral_hue=VERT_GRADIO,
    font=["Segoe UI", "system-ui", "sans-serif"],
    font_mono=["Consolas", "monospace"],
    radius_size="lg",
)

# --- Les jetons de couleur du thème Oasis (dosage 1) ---
CSS_THEMES = """
:root[data-theme="oasis"], :root[data-theme="oasis"] .dark {
    --a-fond: radial-gradient(ellipse at 50% 110%, #145C4E 0%, #0C3B33 45%, #082621 100%);
    --a-texte: #EAF3EE;          --a-texte-doux: #A9C9BE;      --a-titre: #E2B95B;
    --a-accent: #E2B95B;         --a-accent-hover: #F0CB72;    --a-sur-accent: #082621;
    --a-accent-doux: rgba(226, 185, 91, 0.16);
    --a-rouge: #D9363E;          --a-rouge-doux: rgba(217, 54, 62, 0.16);   --a-rouge-texte: #F08A8F;
    --a-blanc: #F7F4EC;
    --a-verre: rgba(8, 38, 33, 0.80);       --a-verre-bord: rgba(226, 185, 91, 0.20);
    --a-rail: rgba(5, 26, 22, 0.90);        --a-panneau: rgba(10, 44, 37, 0.84);
    --a-carte: rgba(8, 38, 33, 0.92);
    --a-champ: rgba(8, 38, 33, 0.92);       --a-opaque: #0C3B33;
    --a-bulle-moi: #F7F4EC;      --a-bulle-moi-texte: #082621;
    --a-bulle-ia: rgba(12, 59, 51, 0.94);   --a-bulle-ia-bord: rgba(226, 185, 91, 0.28);
    --a-ombre: 0 10px 30px rgba(0, 0, 0, 0.28);
    --a-code: rgba(127, 209, 185, 0.12);
    --a-nom-arabe: #7FD1B9;
    --a-saisie-bord: rgba(226, 185, 91, 0.40);
}
"""

# --- Le socle : relie les jetons aux variables de Gradio + la mise en page « B » ---
CSS_SOCLE = """
:root[data-theme], :root[data-theme] .dark {
    --body-background-fill: transparent;
    --body-text-color: var(--a-texte);
    --body-text-color-subdued: var(--a-texte-doux);
    --block-background-fill: transparent;
    --block-border-color: transparent;
    --block-label-background-fill: transparent;
    --block-label-text-color: var(--a-texte-doux);
    --block-label-border-color: transparent;
    --block-title-background-fill: transparent;
    --block-title-text-color: var(--a-texte-doux);
    --block-info-text-color: var(--a-texte-doux);
    --block-shadow: none;
    --panel-background-fill: transparent;
    --panel-border-color: transparent;
    --background-fill-primary: var(--a-opaque);
    --background-fill-secondary: var(--a-champ);
    --border-color-primary: var(--a-verre-bord);
    --border-color-accent: var(--a-accent);
    --border-color-accent-subdued: var(--a-accent-doux);
    --color-accent: var(--a-accent);
    --color-accent-soft: var(--a-accent-doux);
    --input-background-fill: var(--a-champ);
    --input-background-fill-focus: var(--a-champ);
    --input-background-fill-hover: var(--a-champ);
    --input-border-color: var(--a-verre-bord);
    --input-border-color-hover: var(--a-verre-bord);
    --input-border-color-focus: var(--a-accent);
    --input-placeholder-color: var(--a-texte-doux);
    --input-shadow: none;
    --input-shadow-focus: 0 0 0 2px var(--a-accent-doux);
    --button-primary-background-fill: var(--a-accent);
    --button-primary-background-fill-hover: var(--a-accent-hover);
    --button-primary-text-color: var(--a-sur-accent);
    --button-primary-text-color-hover: var(--a-sur-accent);
    --button-primary-border-color: transparent;
    --button-primary-border-color-hover: transparent;
    --button-secondary-background-fill: var(--a-champ);
    --button-secondary-background-fill-hover: var(--a-opaque);
    --button-secondary-text-color: var(--a-texte);
    --button-secondary-text-color-hover: var(--a-texte);
    --button-secondary-border-color: var(--a-verre-bord);
    --button-secondary-border-color-hover: var(--a-accent);
    --checkbox-label-background-fill: var(--a-champ);
    --checkbox-label-background-fill-hover: var(--a-opaque);
    --checkbox-label-background-fill-selected: var(--a-accent);
    --checkbox-label-text-color: var(--a-texte);
    --checkbox-label-text-color-selected: var(--a-sur-accent);
    --checkbox-label-border-color: var(--a-verre-bord);
    --checkbox-label-border-color-hover: var(--a-accent);
    --checkbox-label-border-color-selected: var(--a-accent);
    --checkbox-background-color: var(--a-opaque);
    --checkbox-background-color-selected: var(--a-accent);
    --checkbox-border-color: var(--a-texte-doux);
    --checkbox-border-color-selected: var(--a-accent);
    --slider-color: var(--a-accent);
    --loader-color: var(--a-accent);
    --link-text-color: var(--a-accent);
    --link-text-color-hover: var(--a-accent-hover);
    --link-text-color-visited: var(--a-accent);
    --code-background-fill: var(--a-code);
    --table-even-background-fill: var(--a-champ);
    --table-odd-background-fill: var(--a-verre);
    --layout-gap: 12px;
}

/* --- Fond + couche décor (dessinée par le JS, derrière tout) --- */
html, body { height: 100%; }
body { background: var(--a-fond) !important; background-attachment: fixed !important; color: var(--a-texte); }
gradio-app { position: relative; z-index: 1; background: transparent !important; }
.gradio-container, .gradio-container .main { background: transparent !important; }
.gradio-container { padding: 0 !important; max-width: none !important; }
.gradio-container .main, .gradio-container .main > .wrap, .gradio-container .contain { padding: 0 !important; }
#atlas-decor { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; background: var(--a-fond); }
#atlas-decor * { will-change: transform, opacity; }
footer { display: none !important; }
.block, .form { background: transparent !important; border: none !important; box-shadow: none !important; }

/* =============== Mise en page « B » =============== */
#atlas-app { height: 100vh; gap: 0 !important; flex-wrap: nowrap !important; align-items: stretch !important; }

/* --- Le rail d'icônes --- */
#rail { flex: 0 0 88px !important; min-width: 88px !important; max-width: 88px; background: var(--a-rail);
        padding: 16px 8px !important; gap: 8px !important; align-items: center; height: 100vh; box-sizing: border-box;
        backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
#rail-logo { padding: 0 !important; display: flex; justify-content: center; margin-bottom: 10px; }
#rail-logo .entete .logo svg { width: 48px; height: 48px; display: block; }
#rail-espace { flex-grow: 1 !important; }
.rail-btn { width: 70px !important; min-width: 70px !important; max-width: 70px; height: 64px; padding: 8px 0 6px !important;
            flex-direction: column !important; gap: 5px; border-radius: 14px !important; border: none !important;
            background-color: transparent !important; color: var(--a-texte-doux) !important; font-size: 12px !important;
            font-weight: 500; box-shadow: none !important; position: relative; transition: background .2s ease; }
.rail-btn img, .rail-btn .button-icon { width: 22px !important; height: 22px !important; margin: 0 !important; }
/* Icônes du rail DANS le CSS (30/10) : sous Windows, Gradio ne servait pas les fichiers .svg (image cassée) */
.rail-btn { background-repeat: no-repeat !important; background-position: center 10px !important;
            background-size: 22px 22px !important; padding-top: 34px !important; }
.rail-btn img, .rail-btn .button-icon { display: none !important; }
#rail-discussion { background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%2224%22%20height%3D%2224%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22%23CFE3DB%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M4%205h16v11H9l-5%204z%22/%3E%3C/svg%3E") !important; }
#rail-documents { background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%2224%22%20height%3D%2224%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22%23CFE3DB%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Cpath%20d%3D%22M6%203h8l4%204v14H6z%22/%3E%3Cpath%20d%3D%22M14%203v4h4%22/%3E%3C/svg%3E") !important; }
#rail-memoire { background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%2224%22%20height%3D%2224%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22%23CFE3DB%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Ccircle%20cx%3D%2212%22%20cy%3D%2212%22%20r%3D%228%22/%3E%3Cpath%20d%3D%22M12%208v4l3%202%22/%3E%3C/svg%3E") !important; }
#rail-reglages { background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%2224%22%20height%3D%2224%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20stroke%3D%22%23CFE3DB%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%3E%3Ccircle%20cx%3D%2212%22%20cy%3D%2212%22%20r%3D%223%22/%3E%3Cpath%20d%3D%22M12%202v3M12%2019v3M2%2012h3M19%2012h3M4.9%204.9l2.1%202.1M17%2017l2.1%202.1M4.9%2019.1L7%2017M17%207l2.1-2.1%22/%3E%3C/svg%3E") !important; }
.rail-btn:hover { background-color: rgba(21, 70, 60, 0.6) !important; color: var(--a-texte) !important; }
.rail-btn.actif { background-color: rgba(21, 70, 60, 0.95) !important; color: #FFFFFF !important; }
.rail-btn.actif::before { content: ""; position: absolute; left: -9px; top: 16px; width: 4px; height: 30px;
                          border-radius: 2px; background: var(--a-rouge); }

/* --- Le contenu à droite du rail : les onglets, sans leurs titres (c'est le rail qui navigue) --- */
#contenu { flex: 1 1 auto !important; min-width: 0 !important; height: 100vh; }
#onglets { height: 100%; }
#onglets > .tab-wrapper, #onglets > div > .tab-wrapper, #onglets .tab-wrapper { display: none !important; }
#onglets .tabitem { padding: 0 !important; border: none !important; background: transparent !important; height: 100%; }
#onglets .tabitem > .column { animation: atlas-apparait .3s ease-out both; }

/* --- Discussion : liste des conversations + zone de discussion --- */
#vue-discussion { height: 100vh; gap: 0 !important; flex-wrap: nowrap !important; }
#panneau-conv { flex: 0 0 300px !important; min-width: 300px !important; max-width: 300px; background: var(--a-panneau);
                border-right: 1px solid var(--a-verre-bord); padding: 20px 14px !important; gap: 12px !important;
                height: 100vh; box-sizing: border-box; backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
#conv-tete { align-items: center !important; flex-wrap: nowrap !important; gap: 8px; }
#conv-titre { padding: 0 !important; }
#conv-titre h2, #conv-titre p { margin: 0; font-size: 20px; font-weight: 700; color: var(--a-texte); }
#nouvelle { flex: 0 0 44px !important; width: 44px !important; min-width: 44px !important; max-width: 44px; height: 44px;
            padding: 0 !important; border-radius: 12px !important; font-size: 22px !important; font-weight: 600; }
#recherche textarea, #recherche input { height: 40px; border-radius: 10px !important; font-size: 14px; }
#liste-conv { padding: 0 !important; overflow-y: auto; max-height: calc(100vh - 170px); }
#liste-conv .wrap { flex-direction: column; gap: 4px; }
#liste-conv label { width: 100%; box-sizing: border-box; background: transparent !important; border: 1px solid transparent !important;
                    box-shadow: none !important; padding: 10px 12px !important; border-radius: 12px !important;
                    color: var(--a-texte) !important; transition: background .2s ease; }
#liste-conv label span { white-space: pre-line; font-size: 12px; color: var(--a-texte-doux); line-height: 1.45; }
#liste-conv label span::first-line { font-size: 14px; color: var(--a-texte); font-weight: 500; }
#liste-conv label:hover { background: rgba(21, 70, 60, 0.6) !important; }
#liste-conv label.selected { background: rgba(21, 70, 60, 0.95) !important; border-color: #2A6457 !important; }
#liste-conv label.selected span::first-line { color: #FFFFFF; font-weight: 600; }
#liste-conv input { position: absolute; opacity: 0; width: 1px; height: 1px; pointer-events: none; }

#zone-chat { flex: 1 1 auto !important; min-width: 0 !important; padding: 20px 36px 18px !important; gap: 12px !important;
             height: 100vh; box-sizing: border-box; }
#chat-tete { align-items: center !important; flex-wrap: nowrap !important; }
#chat-titre { padding: 0 !important; }
#chat-titre p { margin: 0; }
#chat-titre .t { font-size: 20px; font-weight: 700; color: var(--a-texte); }
#chat-titre .st { font-size: 13px; color: var(--a-texte-doux); }
#chat-titre .st .ar { color: var(--a-nom-arabe); font-family: 'Arabic Typesetting', 'Traditional Arabic', 'Noto Naskh Arabic', serif; font-size: 16px; }
#supprimer { flex: 0 0 auto !important; min-width: 0 !important; height: 40px; padding: 0 14px !important;
             border-radius: 12px !important; background: rgba(6, 31, 27, 0.7) !important;
             border: 1px solid rgba(217, 54, 62, 0.45) !important; color: var(--a-rouge-texte) !important; font-size: 13px !important; }
#supprimer:hover { background: var(--a-rouge-doux) !important; }

#chat { background: transparent !important; border: none !important; box-shadow: none !important; flex-grow: 1; }
#chat .bubble-wrap { background: transparent !important; }
#chat .message-row { animation: atlas-monte .45s ease-out both; }
#chat .message { font-size: 15.5px; line-height: 1.6; border-radius: 20px !important; }
#chat .message.user { background: var(--a-bulle-moi) !important; border: none !important; border-bottom-right-radius: 6px !important; }
#chat .message.user, #chat .message.user * { color: var(--a-bulle-moi-texte) !important; }
#chat .message.bot { background: var(--a-bulle-ia) !important; border: 1px solid var(--a-bulle-ia-bord) !important;
                     box-shadow: var(--a-ombre); border-bottom-left-radius: 6px !important; }
#chat .message.bot strong { color: var(--a-titre); }
#chat .placeholder-content, #chat .placeholder { color: var(--a-texte) !important; }

/* La barre de saisie : texte + mode + envoyer + stop, d'un seul bloc */
#barre-saisie { background: var(--a-champ); border: 1px solid var(--a-saisie-bord); border-radius: 18px;
                box-shadow: var(--a-ombre); padding: 6px 6px 6px 12px !important; gap: 8px !important; align-items: center !important;
                flex-wrap: nowrap !important; flex-grow: 0 !important; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); }
#saisie textarea { background: transparent !important; border: none !important; box-shadow: none !important; font-size: 15.5px; }
#mode { flex: 0 0 auto !important; min-width: 0 !important; width: auto !important; }
#mode .wrap { flex-wrap: nowrap; gap: 4px; background: rgba(5, 26, 22, 0.8); border-radius: 999px; padding: 3px; }
#mode label { padding: 6px 12px !important; border-radius: 999px !important; font-size: 13px; box-shadow: none !important;
              border: none !important; background: transparent !important; color: var(--a-texte-doux) !important; }
#mode label.selected { background: var(--a-accent) !important; color: var(--a-sur-accent) !important; font-weight: 600; }
#mode input { position: absolute; opacity: 0; width: 1px; height: 1px; pointer-events: none; }
#envoyer, #stop { width: 46px !important; min-width: 46px !important; max-width: 46px; height: 46px; padding: 0 !important;
                  border-radius: 14px !important; flex: 0 0 46px !important; font-size: 18px; transition: transform .15s ease; }
#stop { background: rgba(5, 26, 22, 0.8) !important; border: 1px solid var(--a-verre-bord) !important; color: var(--a-texte-doux) !important; }
#envoyer:hover, #stop:hover { transform: translateY(-2px); }
#envoyer:active, #stop:active { transform: scale(.94); }
#envoyer { animation: oasis-etincelle 2.6s ease-in-out infinite; }
.wrap.generating, #barre-saisie .generating, #infos .wrap.generating { border-color: transparent !important; box-shadow: none !important; }
#infos { font-size: 12.5px; color: var(--a-texte-doux); padding: 0 14px !important; min-height: 20px; }
#infos p { margin: 0; }

/* =============== Les autres onglets : des cartes =============== */
.page { justify-content: flex-start !important; gap: 18px !important; height: 100vh; overflow-y: auto; box-sizing: border-box;
        /* Contenu CENTRÉ, 1 100 px max (30/10 : en plein écran, tout était collé à gauche).
           Le centrage passe par les marges intérieures : la barre de défilement reste au bord de la fenêtre. */
        padding: 28px max(40px, calc((100% - 1100px) / 2)) !important; width: 100% !important; max-width: none !important; }

/* Barres de défilement fines, aux couleurs d'Atlas, sans flèches (30/10 : celles de Windows juraient) */
* { scrollbar-width: thin; scrollbar-color: rgba(127, 209, 185, 0.35) transparent; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(127, 209, 185, 0.30); border-radius: 8px; }
::-webkit-scrollbar-thumb:hover { background: rgba(226, 185, 91, 0.6); }
::-webkit-scrollbar-button { display: none; width: 0; height: 0; }
::-webkit-scrollbar-corner { background: transparent; }
.page-titre h2 { margin: 0 0 2px; font-size: 26px; font-weight: 700; color: var(--a-texte); }
.page-titre p { margin: 0; color: var(--a-texte-doux); font-size: 14.5px; }
.carte { flex: 0 0 auto !important; height: auto !important; min-height: 0 !important; background: var(--a-carte) !important; border: 1px solid var(--a-verre-bord) !important; border-radius: 18px !important;
         padding: 18px 20px !important; gap: 12px !important; box-shadow: var(--a-ombre); }
.carte-titre p { margin: 0; font-size: 12.5px; font-weight: 700; letter-spacing: .6px; color: var(--a-titre); text-transform: uppercase; }
.interrupteur label { background: transparent !important; border: none !important; padding: 0 !important; font-size: 15px; }
.interrupteur input[type=checkbox] { appearance: none; -webkit-appearance: none; width: 44px !important; height: 24px !important;
                                     border-radius: 999px !important; background: #2A3F3A !important; position: relative;
                                     cursor: pointer; border: none !important; transition: background .2s ease; flex-shrink: 0; }
.interrupteur input[type=checkbox]::after { content: ""; position: absolute; left: 3px; top: 3px; width: 18px; height: 18px;
                                            border-radius: 50%; background: #CFE3DB; transition: transform .2s ease; }
.interrupteur input[type=checkbox]:checked { background: var(--a-vert-eau, #7FD1B9) !important; }
.interrupteur input[type=checkbox]:checked::after { transform: translateX(20px); background: #082621; }
#depot { border: 2px dashed #2A6457 !important; border-radius: 16px !important; background: rgba(5, 26, 22, 0.5) !important; }
.ligne { background: rgba(5, 26, 22, 0.7) !important; border-radius: 12px !important; padding: 8px 8px 8px 14px !important;
         align-items: center !important; flex-wrap: nowrap !important; gap: 10px !important; }
.ligne-texte { padding: 0 !important; min-width: 0 !important; }
.ligne-texte p { margin: 0; font-size: 14.5px; overflow-wrap: anywhere; }
.ligne-texte .doux { font-size: 12px; color: var(--a-texte-doux); }
.btn-retirer { flex: 0 0 auto !important; min-width: 0 !important; height: 40px; padding: 0 12px !important; border-radius: 10px !important;
               background: transparent !important; border: 1px solid rgba(217, 54, 62, 0.45) !important; color: var(--a-rouge-texte) !important;
               font-size: 13px !important; }
.btn-retirer:hover { background: var(--a-rouge-doux) !important; }
.vide p { margin: 0; color: var(--a-texte-doux); font-size: 14px; }
#ajout-souvenir { align-items: center !important; flex-wrap: nowrap !important; gap: 8px !important; }
#ajout-souvenir button { flex: 0 0 auto !important; min-width: 0 !important; height: 42px; padding: 0 18px !important; }
.btn-quitter { border: 1px solid rgba(217, 54, 62, 0.55) !important; color: var(--a-rouge-texte) !important; background: transparent !important; }
.btn-quitter:hover { background: var(--a-rouge-doux) !important; }
.etat p { margin: 0; font-size: 13px; color: var(--a-texte-doux); }
.accordeon { background: transparent !important; border: 1px solid var(--a-verre-bord) !important; border-radius: 12px !important; }
button.lg, button.md, button.sm { transition: transform .15s ease; }

/* --- Les animations communes --- */
@keyframes atlas-monte { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes atlas-apparait { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
"""

# --- Le décor animé Oasis (inchangé) ---
CSS_DECORS = """
/* Oasis zellige : motif zellige qui tourne très lentement, reflet doré qui balaie, ondes d'eau */
.oasis-motif { position: absolute; left: 50%; top: 50%; width: 2400px; height: 2400px; opacity: .13;
               animation: oasis-tourne 240s linear infinite; }
.oasis-reflet { position: absolute; top: -30%; left: 0; width: 280px; height: 160%;
                background: linear-gradient(90deg, rgba(226,185,91,0), rgba(226,185,91,.12), rgba(226,185,91,0));
                animation: oasis-balaye 9s ease-in-out infinite; }
.oasis-onde { position: absolute; bottom: 26px; left: 50%; width: 560px; height: 18px; margin-left: -280px;
              border-radius: 50%; border: 2px solid #7FD1B9; animation: oasis-eau 5s ease-in-out infinite; }
.oasis-onde.o2 { bottom: 10px; width: 420px; margin-left: -210px; height: 14px; animation-delay: -1.6s; }
@keyframes oasis-tourne { from { transform: translate(-50%, -50%) rotate(0deg); } to { transform: translate(-50%, -50%) rotate(360deg); } }
@keyframes oasis-balaye { from { transform: translateX(-60vw) rotate(20deg); } to { transform: translateX(130vw) rotate(20deg); } }
@keyframes oasis-etincelle { 0%, 100% { box-shadow: 0 0 0 0 rgba(226,185,91,.5); }
                             50% { box-shadow: 0 0 18px 4px rgba(226,185,91,.35); } }
@keyframes oasis-eau { 0%, 100% { transform: scaleX(1); opacity: .35; } 50% { transform: scaleX(1.25); opacity: .6; } }
"""

# Windows « Effets d'animation » désactivés -> plus aucune animation.
CSS_CALME = """
html.calme *, html.calme *::before, html.calme *::after { animation: none !important; transition: none !important; }
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; scroll-behavior: auto !important; }
}
"""

CSS = CSS_THEMES + CSS_SOCLE + CSS_DECORS + CSS_CALME

# Le JS (exécuté une fois au chargement de la page) : dessine le décor animé.
JS_DECOR = """
() => {
  const DECORS = {
    oasis: `
      <svg class="oasis-motif" viewBox="0 0 2400 2400">
        <defs><pattern id="zellige" width="100" height="100" patternUnits="userSpaceOnUse">
          <path d="M50 8 L62 38 L92 50 L62 62 L50 92 L38 62 L8 50 L38 38 Z" fill="none" stroke="#E2B95B" stroke-width="2"/>
          <rect x="35" y="35" width="30" height="30" transform="rotate(45 50 50)" fill="none" stroke="#7FD1B9" stroke-width="1.5"/>
          <circle cx="0" cy="0" r="6" fill="#E2B95B"/><circle cx="100" cy="0" r="6" fill="#E2B95B"/>
          <circle cx="0" cy="100" r="6" fill="#E2B95B"/><circle cx="100" cy="100" r="6" fill="#E2B95B"/>
        </pattern></defs>
        <rect width="2400" height="2400" fill="url(#zellige)"/>
      </svg>
      <div class="oasis-reflet"></div>
      <div class="oasis-onde"></div><div class="oasis-onde o2"></div>`,
  };
  window.atlasTheme = (nom) => {
    if (!DECORS[nom]) nom = "oasis";
    document.documentElement.dataset.theme = nom;
    document.body.classList.add("dark");
    let decor = document.getElementById("atlas-decor");
    if (!decor) {
      decor = document.createElement("div");
      decor.id = "atlas-decor";
      decor.setAttribute("aria-hidden", "true");
      document.body.prepend(decor);
    }
    if (decor.dataset.nom !== nom) { decor.innerHTML = DECORS[nom]; decor.dataset.nom = nom; }
  };
  // Moins d'animations demandé par Windows -> classe "calme" (suit aussi les changements en direct)
  const calme = window.matchMedia("(prefers-reduced-motion: reduce)");
  const suivreCalme = () => document.documentElement.classList.toggle("calme", calme.matches);
  suivreCalme();
  if (calme.addEventListener) calme.addEventListener("change", suivreCalme);
  window.atlasTheme("__THEME__");
}
"""
