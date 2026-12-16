#Requires -RunAsAdministrator
<#
 Configure le partage Windows "Direction" (TP de synthese SMARTTECH).
 Relancable sans erreur. Aucun mot de passe dans ce fichier : il est demande a l'execution.
#>
param(
  [string]$Groupe = "direction_sylva",
  [string]$Utilisateur = "dirwin_sylva",
  [string]$Dossier = "C:\SMARTTECH_sylva\Direction",
  [string]$Partage = "Direction",
  [string]$Reseau = "192.168.56.0/24"
)
$ErrorActionPreference = "Stop"

# Etat initial (sauvegarde une seule fois, pour la remise en etat)
$etatDir = Join-Path $env:ProgramData "smarttech_sylva"
$etatFic = Join-Path $etatDir "etat-initial.json"
New-Item -ItemType Directory -Force -Path $etatDir | Out-Null
if (-not (Test-Path $etatFic)) {
  [pscustomobject]@{
    Smb1 = [bool](Get-SmbServerConfiguration).EnableSMB1Protocol
  } | ConvertTo-Json | Set-Content -Path $etatFic
}

# Noms independants de la langue de Windows (SID connus)
$admins = (New-Object Security.Principal.SecurityIdentifier "S-1-5-32-544").Translate([Security.Principal.NTAccount]).Value
$compte = "$env:COMPUTERNAME\$Groupe"

# 1. Groupe
if (-not (Get-LocalGroup -Name $Groupe -ErrorAction SilentlyContinue)) {
  New-LocalGroup -Name $Groupe -Description "TP SMARTTECH - direction" | Out-Null
  Write-Host "[+] groupe $Groupe cree"
} else { Write-Host "[=] groupe $Groupe deja present" }

# 2. Utilisateur (mot de passe demande, jamais ecrit)
if (-not (Get-LocalUser -Name $Utilisateur -ErrorAction SilentlyContinue)) {
  $mdp = Read-Host "Mot de passe du compte $Utilisateur" -AsSecureString
  New-LocalUser -Name $Utilisateur -Password $mdp -PasswordNeverExpires -UserMayNotChangePassword -Description "TP SMARTTECH" | Out-Null
  Write-Host "[+] utilisateur $Utilisateur cree"
} else { Write-Host "[=] utilisateur $Utilisateur deja present" }
if (-not (Get-LocalGroupMember -Group $Groupe -Member $Utilisateur -ErrorAction SilentlyContinue)) {
  Add-LocalGroupMember -Group $Groupe -Member $Utilisateur
  Write-Host "[+] $Utilisateur ajoute au groupe $Groupe"
} else { Write-Host "[=] $Utilisateur deja dans $Groupe" }

# 3. Dossier et droits NTFS (heritage coupe, seul le groupe a Modifier)
New-Item -ItemType Directory -Force -Path $Dossier | Out-Null
icacls $Dossier /inheritance:r | Out-Null
icacls $Dossier /grant:r "*S-1-5-18:(OI)(CI)F" "*S-1-5-32-544:(OI)(CI)F" "${compte}:(OI)(CI)M" | Out-Null
Write-Host "[=] droits NTFS appliques sur $Dossier"

# 4. Partage SMB (droits de partage : Modifier pour le groupe, Controle total pour les admins)
if (Get-SmbShare -Name $Partage -ErrorAction SilentlyContinue) { Remove-SmbShare -Name $Partage -Force }
New-SmbShare -Name $Partage -Path $Dossier -ChangeAccess $compte -FullAccess $admins | Out-Null
Write-Host "[=] partage $Partage publie"

# 5. SMBv1 desactive
Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force
Write-Host "[=] SMBv1 desactive"

# 6. Pare-feu : port 445 uniquement depuis le reseau hote uniquement
$regle = "TP SMARTTECH SMB 445 (sylva)"
if (-not (Get-NetFirewallRule -DisplayName $regle -ErrorAction SilentlyContinue)) {
  New-NetFirewallRule -DisplayName $regle -Direction Inbound -Action Allow -Protocol TCP -LocalPort 445 -RemoteAddress $Reseau -Profile Any | Out-Null
  Write-Host "[+] regle pare-feu creee"
} else { Write-Host "[=] regle pare-feu deja presente" }

Write-Host ""
Write-Host "--- Verification ---"
Get-SmbShare -Name $Partage | Format-Table Name, Path -AutoSize
Get-SmbShareAccess -Name $Partage | Format-Table AccountName, AccessRight -AutoSize
icacls $Dossier
Write-Host "SMBv1 active : $((Get-SmbServerConfiguration).EnableSMB1Protocol)"
Write-Host "Nom du PC (a mettre dans domain= du fichier d'identifiants Linux) : $env:COMPUTERNAME"
