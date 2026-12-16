#Requires -RunAsAdministrator
<#
 Remet le PC Windows en etat apres le TP de synthese.
 A lancer en tout dernier : il supprime aussi la regle NRPT, donc les noms glsi.lan ne seront plus resolus.
#>
param(
  [string]$Groupe = "direction_sylva",
  [string]$Utilisateur = "dirwin_sylva",
  [string]$Dossier = "C:\SMARTTECH_sylva\Direction",
  [string]$Partage = "Direction"
)
$ErrorActionPreference = "Continue"
$etatDir = Join-Path $env:ProgramData "smarttech_sylva"
$etatFic = Join-Path $etatDir "etat-initial.json"

if (Get-SmbShare -Name $Partage -ErrorAction SilentlyContinue) { Remove-SmbShare -Name $Partage -Force; Write-Host "[-] partage $Partage supprime" }
Get-NetFirewallRule -DisplayName "TP SMARTTECH SMB 445 (sylva)" -ErrorAction SilentlyContinue | Remove-NetFirewallRule
if (Get-LocalUser -Name $Utilisateur -ErrorAction SilentlyContinue) { Remove-LocalUser -Name $Utilisateur; Write-Host "[-] utilisateur $Utilisateur supprime" }
if (Get-LocalGroup -Name $Groupe -ErrorAction SilentlyContinue) { Remove-LocalGroup -Name $Groupe; Write-Host "[-] groupe $Groupe supprime" }
if (Test-Path $Dossier) { Remove-Item -Recurse -Force $Dossier; Write-Host "[-] dossier $Dossier supprime" }
$parent = Split-Path $Dossier -Parent
if ((Test-Path $parent) -and -not (Get-ChildItem $parent -Force)) { Remove-Item $parent -Force }

# Regle NRPT du TP
Get-DnsClientNrptRule | Where-Object { $_.Namespace -contains ".glsi.lan" } | Remove-DnsClientNrptRule -Force
Write-Host "[-] regle NRPT .glsi.lan supprimee"

# SMBv1 : retour a l'etat initial
if (Test-Path $etatFic) {
  $etat = Get-Content $etatFic | ConvertFrom-Json
  Set-SmbServerConfiguration -EnableSMB1Protocol ([bool]$etat.Smb1) -Force
  Write-Host "[=] SMBv1 remis a son etat initial : $($etat.Smb1)"
  Remove-Item -Recurse -Force $etatDir
}
ipconfig /flushdns | Out-Null
Write-Host "[ok] PC remis en etat"
