# lancer_atlas.ps1 — Démarre Atlas en un clic (utilisé par l'icône du bureau)
#
# 1. Si Atlas tourne déjà : on rouvre juste sa fenêtre
# 2. Sinon : on démarre Ollama (s'il ne tourne pas), en arrière-plan et sans fenêtre
# 3. On lance Atlas (pythonw = sans fenêtre noire), on attend qu'il soit prêt,
#    puis on l'ouvre dans sa propre fenêtre (mode "application" d'Edge : sans onglets
#    ni barre d'adresse, avec sa propre icône dans la barre des tâches)

Set-Location $PSScriptRoot
$adresse = "http://127.0.0.1:7860"

function Repond($url) {
    try { Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 2 | Out-Null; return $true }
    catch { return $false }
}

# Atlas a son propre profil Edge (séparé de ta navigation, et du mode Invité,
# qui ignore le mode "application") : dossier donnees_assistant\fenetre
$profil = Join-Path $PSScriptRoot "donnees_assistant\fenetre"

function OuvrirFenetre {
    # Pas d'extensions ni de synchronisation dans la fenêtre d'Atlas : elle n'en a pas besoin
    $options = @("--app=$adresse", "--user-data-dir=`"$profil`"", "--window-size=1350,900",
                 "--no-first-run", "--no-default-browser-check",
                 "--disable-extensions", "--disable-sync")
    try {
        Start-Process "msedge" -ArgumentList $options -ErrorAction Stop
    } catch {
        Start-Process $adresse          # Edge introuvable : navigateur habituel
    }
}

# --- 1. Atlas tourne déjà ? ---
if (Repond $adresse) { OuvrirFenetre; exit }

# --- 2. Ollama ---
if (-not (Repond "http://127.0.0.1:11434/api/version")) {
    $ollama = Join-Path $env:LOCALAPPDATA "Programs\Ollama\ollama.exe"
    if (-not (Test-Path $ollama)) { $ollama = "ollama" }
    Start-Process $ollama -ArgumentList "serve" -WindowStyle Hidden
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        if (Repond "http://127.0.0.1:11434/api/version") { break }
    }
}

# --- 3. Atlas, puis sa fenêtre ---
$python = Join-Path $PSScriptRoot "..\venv\Scripts\pythonw.exe"      # le venv est à côté du dossier atlas
Start-Process $python -ArgumentList "assistant.py", "--fenetre" -WorkingDirectory $PSScriptRoot
for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 1
    if (Repond $adresse) { break }
}
OuvrirFenetre
