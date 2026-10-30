# creer_raccourci.ps1 — Crée l'icône "Atlas" sur le bureau (à relancer si tu changes d'icône ou si tu déplaces le dossier)
#
# Lancement (dans un terminal, depuis le dossier qui contient atlas) :
#   powershell -ExecutionPolicy Bypass -File atlas\creer_raccourci.ps1

$dossier = $PSScriptRoot
$bureau = [Environment]::GetFolderPath("Desktop")      # marche aussi avec OneDrive
$raccourci = Join-Path $bureau "Atlas.lnk"

$shell = New-Object -ComObject WScript.Shell
$lien = $shell.CreateShortcut($raccourci)
$lien.TargetPath = "powershell.exe"
$lien.Arguments = "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$dossier\lancer_atlas.ps1`""
$lien.WorkingDirectory = $dossier
$lien.IconLocation = "$dossier\atlas_m2.ico"
$lien.Description = "Atlas - mon assistant IA personnel"
$lien.WindowStyle = 7          # fenêtre réduite (on ne la voit pas)
$lien.Save()

Write-Host "✅ Icône créée : $raccourci"
Write-Host "   Double-clique dessus pour lancer Atlas. (Tu peux aussi l'épingler à la barre des tâches.)"
