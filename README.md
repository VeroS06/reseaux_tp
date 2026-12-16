# TP de synthèse : infrastructure automatisée et partage de fichiers SMARTTECH

**Université Cheikh Anta Diop de Dakar**
École Supérieure Polytechnique (ESP), Département Génie Informatique
Génie Logiciel et Système d'Information, Services réseaux avancés

- **Année universitaire :** 2026/2027
- **Étudiant :** Véronique SYLVA
- **Professeur :** Dr Kéba Gueye
- **Domaine :** `glsi.lan`
- **Environnement :** Windows 11, Ubuntu Server 26.04 et VirtualBox

## 1. Présentation du projet

Ce dépôt contient les configurations, scripts et tests réalisés dans le cadre du TP de synthèse consacré à l'intégration et à l'automatisation des services réseau de l'entreprise fictive SMARTTECH.

L'objectif est de faire communiquer un poste Windows, un serveur Ubuntu et un client Linux sur un réseau privé. Le travail porte principalement sur la gestion des adresses IP, la résolution des noms, l'accès distant et le partage de fichiers entre Windows et Linux.

J'ai organisé les configurations et les scripts pour pouvoir retrouver facilement les éléments du projet, appliquer les droits d'accès et vérifier le fonctionnement des services sans devoir refaire manuellement chaque opération.

## 2. Architecture de l'infrastructure

L'environnement repose sur trois équipements :

- **PC-WIN** : mon ordinateur Windows 11. Il représente le poste Windows de l'entreprise.
- **srv** : une machine virtuelle Ubuntu Server qui héberge les services réseau et Samba.
- **cli-linux** : une machine virtuelle Ubuntu Server utilisée pour les tests et l'accès aux partages.

Le serveur possède deux interfaces réseau :

- une interface en mode pont pour accéder à Internet ;
- une interface Host-only pour communiquer avec les autres équipements du TP.

Le client Linux utilise uniquement le réseau Host-only.

### Schéma logique

```mermaid
flowchart TD
    internet((INTERNET)) --> wifi{{Réseau Wi-Fi}}
    wifi --> pc["PC-WIN<br/>Windows 11<br/>192.168.56.1"]
    pc --> hostonly["Réseau Host-only<br/>192.168.56.0/24"]
    hostonly --> srv["srv<br/>Ubuntu Server<br/>192.168.56.10"]
    hostonly --> cli["cli-linux<br/>Ubuntu Server<br/>192.168.56.50"]
    srv --> services["Services réseau<br/>Kea DHCP<br/>BIND9 DNS<br/>SSH<br/>Samba"]
```

> **Point de sécurité :** Kea est configuré pour écouter uniquement sur l'interface Host-only `enp0s8`. Il ne doit jamais écouter sur l'interface en pont.

## 3. Plan d'adressage

| Équipement | Adresse IP    | Fonction       |
|------------|---------------|----------------|
| PC-WIN     | 192.168.56.1  | Poste Windows  |
| srv        | 192.168.56.10 | Serveur réseau |
| cli-linux  | 192.168.56.50 | Client Linux   |

Le réseau privé utilisé est `192.168.56.0/24`.

Le serveur DHCP Kea attribue au client Linux une adresse réservée à partir de son adresse MAC. Il distribue également l'adresse du serveur DNS (`192.168.56.10`) et le domaine de recherche `glsi.lan`.

Le DHCP intégré à VirtualBox est désactivé sur le réseau Host-only afin d'éviter les conflits avec Kea.

## 4. Services réseau configurés

### 4.1. DHCP avec Kea

Kea assure l'attribution automatique des paramètres réseau au client Linux. La réservation associe l'adresse MAC du client à l'adresse `192.168.56.50`.

Les paramètres distribués sont :

- Adresse IP réservée : `192.168.56.50`
- Serveur DNS : `192.168.56.10`
- Domaine : `glsi.lan`

La configuration est limitée à l'interface Host-only.

### 4.2. DNS avec BIND9

Le serveur BIND9 permet d'utiliser des noms de machines plutôt que de saisir directement leurs adresses IP.

Les noms configurés comprennent :

| Nom DNS              | Adresse ou destination |
|----------------------|------------------------|
| `srv.glsi.lan`       | 192.168.56.10          |
| `pc-win.glsi.lan`    | 192.168.56.1           |
| `cli-linux.glsi.lan` | 192.168.56.50          |
| `fichiers.glsi.lan`  | Alias vers `srv`       |
| `bureau.glsi.lan`    | Alias vers `srv`       |

Les zones directe et inverse ont été configurées et les résolutions ont été vérifiées depuis les machines du réseau.

Sur Windows, une règle NRPT (`Add-DnsClientNrptRule`) permet de diriger les requêtes concernant `glsi.lan` vers le serveur DNS du TP.

### 4.3. Accès distant avec SSH

L'accès SSH au serveur est configuré par authentification avec clé publique.

Une clé dédiée au projet a été utilisée sur Windows. Le client Linux possède également une clé lui permettant de se connecter au serveur.

L'authentification par mot de passe SSH a été désactivée dans la configuration dédiée au projet.

## 5. Partage de fichiers

Deux sens de partage ont été mis en place.

### 5.1. De Linux vers Windows : Samba

Le serveur `srv` héberge les partages Samba suivants :

- `projets` : espace de travail des utilisateurs autorisés ;
- `direction` : espace réservé aux utilisateurs disposant des droits correspondants ;
- `homes` : dossiers personnels des utilisateurs.

Les utilisateurs et groupes sont gérés en fonction de la matrice des droits.

Les paramètres de sécurité appliqués comprennent :

- SMB3 comme version minimale ;
- signature SMB obligatoire ;
- chiffrement obligatoire pour le partage `direction` ;
- accès invité désactivé ;
- écoute limitée à l'interface du réseau privé et à l'interface locale.

### 5.2. De Windows vers Linux : partage Direction

Sur PC-WIN, j'ai créé le partage Windows `Direction`.

Les éléments personnalisés du partage sont :

- **Groupe :** `direction_sylva`
- **Utilisateur :** `dirwin_sylva`
- **Dossier :** `C:\SMARTTECH_sylva\Direction`

Depuis `cli-linux`, le partage est monté dans `/mnt/direction_win_sylva`.

Le montage utilise le nom DNS `pc-win.glsi.lan` et un fichier d'identifiants protégé, plutôt qu'un mot de passe écrit directement dans `/etc/fstab`.

## 6. Matrice des droits d'accès

La matrice permet de définir les accès sans devoir modifier séparément chaque configuration de partage.

| Utilisateur       | Projets            | Direction          | Homes             |
|-------------------|--------------------|--------------------|-------------------|
| `bouki`           | Lecture / Écriture | Aucun accès        | Dossier personnel |
| `toto`            | Lecture / Écriture | Aucun accès        | Dossier personnel |
| `dg`              | Lecture / Écriture | Lecture / Écriture | Dossier personnel |
| `stagiaire_sylva` | Lecture / Écriture | Aucun accès        | Dossier personnel |

Chaque utilisateur dispose de son propre espace personnel dans `homes`.

Les noms des groupes, comptes et dossiers créés pour ce projet comportent le suffixe `_sylva` lorsque cela est applicable. Ce choix permet d'identifier mes créations et de les distinguer des éléments préexistants du système.

## 7. Automatisation

Une partie importante du travail consiste à éviter de répéter manuellement les mêmes opérations.

La matrice des droits sert de référence à un script Python qui crée ou met à jour les utilisateurs, les groupes, les comptes Samba et les dossiers nécessaires. Le script a été conçu pour pouvoir être relancé sans créer inutilement des doublons.

Deux scripts PowerShell sont également prévus dans le projet :

- un pour configurer le partage Windows Direction ;
- un autre pour restaurer l'état initial du poste Windows à la fin du TP.

## 8. Tests et vérifications

Les vérifications sont regroupées dans un script Python exécuté depuis `cli-linux` :

```bash
python3 tests/lancer_tests_sylva.py
```

Le script contrôle notamment :

- l'adresse IP et les paramètres DNS reçus par DHCP ;
- les résolutions DNS directes et inverses ;
- l'accès SSH par clé et le refus de l'authentification par mot de passe ;
- l'état des ports réseau attendus ;
- les autorisations de lecture et d'écriture définies dans la matrice YAML ;
- l'accès aux dossiers personnels ;
- les restrictions d'accès invité et les paramètres de sécurité Samba ;
- le montage du partage Windows et la possibilité d'y écrire.

Le résultat des tests est conservé dans un rapport distinct afin de garder une trace des vérifications effectuées.

> **Important :** le nombre de tests réussis doit correspondre au dernier rapport réellement obtenu sur les machines. Il ne faut pas reprendre un ancien résultat après une modification du script ou de la configuration.

## 9. Organisation du dépôt

Le dépôt est organisé ainsi :

```text
reseaux_tp/
├── README.md
├── Rapport_TP_Synthese.pdf
├── config/
│   ├── dns/
│   ├── kea/
│   └── ssh/
├── scripts/
│   ├── appliquer_matrice_sylva.py
│   └── windows/
│       ├── configurer_partage_direction_sylva.ps1
│       └── retablir_etat_sylva.ps1
├── spec/
│   └── matrice-droits.yaml
├── tests/
│   └── lancer_tests_sylva.py
├── les-tp-de-vero.md
├── les-tp-de-vero_media/
└── .gitignore
```

Les configurations versionnées concernent les services du projet. Les fichiers contenant des mots de passe ou des identifiants ne doivent pas être ajoutés au dépôt.

## 10. Sécurité et précautions

Quelques règles ont été retenues pendant la réalisation :

- ne pas laisser Kea écouter sur l'interface en pont ;
- ne pas enregistrer de mots de passe en clair dans les fichiers versionnés ;
- protéger le fichier d'identifiants utilisé pour le montage CIFS ;
- désactiver l'accès invité aux partages Samba ;
- imposer SMB3 et la signature obligatoire ;
- exiger le chiffrement sur le partage `direction` ;
- ne pas conserver dans le dépôt les fichiers de capture réseau contenant des données sensibles.

## 11. Conclusion

Ce TP m'a permis de reconstruire un environnement réseau composé de plusieurs machines, puis de faire fonctionner ensemble des services d'adressage, de résolution de noms, d'accès distant et de partage de fichiers.

J'ai également travaillé sur l'automatisation de la gestion des droits et sur la mise en place de tests reproductibles. L'utilisation d'une matrice centralisée facilite les modifications et permet de vérifier les autorisations accordées aux différents utilisateurs.

Le dépôt rassemble les éléments nécessaires pour retrouver les configurations et les scripts utilisés dans le projet. Le rapport technique PDF complète cette documentation avec les preuves visuelles, les résultats détaillés et les explications des manipulations.
