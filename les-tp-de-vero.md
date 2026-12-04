<img src="les-tp-de-vero_media/image1.png" style="width:1.70471in;height:1.53403in" alt="Université Cheikh Anta Diop de Dakar | Dakar" />

> *Université Cheikh Anta Diop de Dakar*
>
> *Ecole Supérieure Polytechnique (ESP)*

Département Génie Informatique

(Génie Logiciel et Système d’Information)

<u>Administration des services réseaux</u>

> Année universitaire : 2026/2027

**<u>  
</u>**

> **Mise en place du protocole SSH**

**1. Objectif**

Comprendre comment utiliser SSH pour sécuriser l'accès à une machine distante : installation du serveur, connexion par mot de passe, authentification par clés, puis tunnel SSH.

**2. Environnement**

**Serveur** : Ubuntu =\> 192.168.1.150

**Client** : Windows =\> 192.168.1.16

Le compte utilisé sur le serveur est : v06sylva

**3. Installation du serveur SSH**

Sur le serveur Ubuntu, les commandes suivantes ont été exécutées :

sudo apt update

sudo apt install openssh-server

sudo systemctl enable ssh

sudo systemctl start ssh

apt policy openssh-server

<img src="les-tp-de-vero_media/image2.png" style="width:5.81839in;height:1.738in" />

sudo systemctl status ssh

<img src="les-tp-de-vero_media/image3.png" style="width:5.95864in;height:0.64587in" />

sudo ss -tlnp \| grep :22

<img src="les-tp-de-vero_media/image4.png" style="width:5.98506in;height:0.53244in" />

Le service SSH est actif et écoute sur le port 22 en IPv4 et IPv6.

**4. Connexion SSH depuis le client**

L'adresse IP du serveur a d'abord été relevée avec ip a.

<img src="les-tp-de-vero_media/image5.png" style="width:6.22819in;height:0.47369in" />

Depuis le client Windows, la connexion s'établit avec : ssh v06sylva@192.168.1.150

Lors de la première connexion depuis Windows on a la question sur l'empreinte (yes), le mot de passe et le message de bienvenue d'Ubuntu.

À la première connexion, le client demande de valider l'empreinte du serveur, puis le mot de passe du compte. La session s'ouvre ensuite sur le serveur.

Ma clé était déjà installée avant que je ne rédige mon rapport c’est pourquoi on ne me demande pas de mot de passe.

<img src="les-tp-de-vero_media/image6.png" style="width:6.31803in;height:2.71677in" />

**5. Configuration des clés SSH**

**5.1 Génération de la paire de clés**

<img src="les-tp-de-vero_media/image7.png" style="width:6.42167in;height:3.07739in" />

**5.2 Vérification des fichiers**

Contenu de la clé publique :

<img src="les-tp-de-vero_media/image8.png" style="width:6.31079in;height:2.10505in" />

<img src="les-tp-de-vero_media/image9.png" style="width:6.3in;height:0.31042in" />

**5.3 Envoi de la clé publique au serveur**

<img src="les-tp-de-vero_media/image10.jpeg" style="width:6.3in;height:0.62917in" />

**5.4 Vérification et activation de la clé (sur le serveur)**

ls /home/v06sylva

mkdir -p ~/.ssh && chmod 700 ~/.ssh

cat ~/id_ed25519.pub \>\> ~/.ssh/authorized_keys

chmod 600 ~/.ssh/authorized_keys

<img src="les-tp-de-vero_media/image11.png" style="width:6.26293in;height:1.29925in" />

**5.5 Test de connexion sans mot de passe (depuis Windows)**

ssh v06sylva@192.168.1.150

La clé publique est reconnue par le serveur : l'authentification par clé fonctionne.

<img src="les-tp-de-vero_media/image12.png" style="width:6.3in;height:0.62014in" />

**6. Tunnel SSH en ligne de commande**

Le tunnel SSH permet de faire transiter un autre protocole (HTTP, MySQL, FTP...) à travers la connexion SSH chiffrée. Le trafic passe ainsi par un seul port autorisé, le port 22.

**6.1 Préparation du serveur**

sudo apt install apache2 mariadb-server

sudo systemctl start apache2 mariadb

sudo systemctl status apache2 mariadb

<img src="les-tp-de-vero_media/image13.png" style="width:6.11145in;height:0.45192in" />

<img src="les-tp-de-vero_media/image14.png" style="width:6.09227in;height:0.51379in" />

**6.2 Tunnel vers le serveur web**

Depuis Windows :

<img src="les-tp-de-vero_media/image15.png" style="width:6.3in;height:0.41597in" />

Dans le navigateur du client : <http://localhost:1024>, le port local 1024 est redirigé vers le port 80 du serveur à travers SSH. La page web du serveur s'affiche donc depuis le client.

<img src="les-tp-de-vero_media/image16.jpeg" style="width:6.29976in;height:4.18116in" />

**6.3 Tunnel vers la base de données MariaDB**

Création d'un utilisateur de test sur le serveur :

sudo mariadb

sql

CREATE USER 'tp'@'localhost' IDENTIFIED BY 'tp1234';

GRANT ALL ON \*.\* TO 'tp'@'localhost';

FLUSH PRIVILEGES;

EXIT;

<img src="les-tp-de-vero_media/image17.png" style="width:6.02349in;height:0.89376in" />

Ouverture du tunnel depuis Windows :

ssh -L 3307:127.0.0.1:3306 v06sylva@192.168.1.150

<img src="les-tp-de-vero_media/image18.png" style="width:6.32532in;height:0.46563in" />

Connexion à la base depuis une seconde fenêtre PowerShell :

mysql -h 127.0.0.1 -P 3307 -u tp -p

sql

SHOW DATABASES;

<img src="les-tp-de-vero_media/image19.png" style="width:6.33306in;height:1.08546in" />Le client se connecte à 127.0.0.1:3307 sur sa propre machine. SSH achemine la connexion jusqu'au serveur, qui la transmet à MariaDB sur le port 3306. Le trafic est chiffré de bout en bout par SSH.

**7. Conclusion**

Ce TP a permis de :

- installer et vérifier un serveur SSH sur Ubuntu ;

- se connecter à distance depuis un client Windows ;

- mettre en place l'authentification par clés qui supprime le mot de passe à la connexion;

- créer des tunnels SSH pour accéder de façon sécurisée à un serveur web et à une base de données.

SSH remplace avantageusement les protocoles non chiffrés comme Telnet, et ses tunnels permettent de sécuriser d'autres services.

> **Configuration et utilisation de Remote Desktop Protocol (RDP)**

**1. Objectif**

Configurer et utiliser RDP pour accéder à distance à un ordinateur de manière sécurisée : activer le serveur RDP sur Windows, s'y connecter depuis un client Linux (Remmina), puis exposer une machine virtuelle via le serveur RDP intégré de VirtualBox et s'y connecter depuis un client Windows.

**2. Environnement de travail**

Le TP prévoit deux machines. Je l'ai réalisé seule, avec un PC Windows et une machine virtuelle Ubuntu qui tourne dessus : chaque machine joue successivement le rôle de serveur et de client.

| Élément                                                 | Détail                                                                         |
|---------------------------------------------------------|--------------------------------------------------------------------------------|
| Machine Windows (serveur RDP, client mstsc)             | Windows 11 Pro, nom d'ordinateur : kiproko, IPv4 : 192.168.1.55 (Wi-Fi)        |
| Machine virtuelle Ubuntu (client Remmina, serveur VRDE) | VirtualBox 7.1, réseau en accès par pont, IPv4 : 192.168.1.101 et 192.168.1.99 |
| Compte de test créé pour le TP                          | tprdp (membre du groupe Utilisateurs du Bureau à distance)                     |
| Extension VirtualBox                                    | Oracle VirtualBox Extension Pack 7.1.6                                         |

| **Partie du TP** | **Serveur**                       | **Client**          |
|------------------|-----------------------------------|---------------------|
| Parties 1 et 3   | Windows (RDP activé)              | VM Ubuntu (Remmina) |
| Parties 4 et 2   | VM Ubuntu (VirtualBox, port 3390) | Windows (mstsc)     |

**3. Partie 1 : Activer le Bureau à distance sur le serveur Windows**

**3.1 Vérification de la version de Windows**

Paramètres \> Système \> Informations système. L'édition est Windows 11 Pro, qui supporte RDP en tant que serveur (la version Home ne le supporte pas).

<img src="les-tp-de-vero_media/image20.jpeg" style="width:6.3in;height:1.22464in" /> **3.2 Activation du Bureau à distance**

Paramètres \> Système \> Bureau à distance, puis activer l'option Bureau à distance. Le nom du PC (kiproko) et l'adresse IP (192.168.1.55) sont notés pour la connexion.

<img src="les-tp-de-vero_media/image21.jpeg" style="width:6.3in;height:1.34058in" /> **3.3 Configuration de l'accès des utilisateurs**

Par défaut, seuls les administrateurs peuvent se connecter en RDP. Mon compte principal n'ayant pas de mot de passe utilisable, j'ai créé un compte dédié au TP et je l'ai autorisé, dans PowerShell exécuté en administrateur :

<img src="les-tp-de-vero_media/image22.jpeg" style="width:6.3in;height:2.00725in" /> **3.4 Vérification du pare-feu**

Les règles Bureau à distance (TCP-In) et Bureau à distance (UDP-In) doivent être activées, et l'application Bureau à distance autorisée sur le profil réseau privé :

Get-NetFirewallRule -DisplayGroup "Bureau à distance" \| Select DisplayName, Enabled, Direction, Profile

netstat -an \| findstr 3389

Le port 3389 apparaît à l'état LISTENING.

<img src="les-tp-de-vero_media/image23.jpeg" style="width:6.3in;height:0.91304in" />

<img src="les-tp-de-vero_media/image24.jpeg" style="width:6.3in;height:0.73188in" /> **4. Partie 3 : Connexion au serveur RDP depuis un client Linux**

Le client est la VM Ubuntu.

**4.1 Test de la connexion réseau et installation de Remmina**

nc -zv 192.168.1.55 3389

sudo apt update

sudo apt install remmina remmina-plugin-rdp

<img src="les-tp-de-vero_media/image25.jpeg" style="width:6.3in;height:2.58696in" />

<img src="les-tp-de-vero_media/image26.jpeg" style="width:6.3in;height:0.16944in" />

**4.2 Configuration de la connexion dans Remmina**

Nouvelle connexion avec les paramètres suivants : protocole RDP, serveur 192.168.1.55, nom d'utilisateur tprdp, mot de passe du compte. Clic sur Enregistrer et se connecter, puis acceptation du certificat du serveur.

<img src="les-tp-de-vero_media/image27.jpeg" style="width:6.3in;height:2.65942in" />

<img src="les-tp-de-vero_media/image28.jpeg" style="width:6.3in;height:1.67391in" /> **4.3 Résultat**

Windows affiche le message « Un autre utilisateur est actuellement connecté. Si vous continuez, il sera déconnecté. » Comme dans le TP, la connexion est donc bien établie et authentifiée. Comme le client est une VM qui tourne dans la session Windows qui vient d'être verrouillée, le bureau distant n'est pas affiché dans Remmina. J'ai donc validé l'authentification avec FreeRDP :

sudo apt install freerdp2-x11

xfreerdp /v:192.168.1.55 /u:tprdp /p:'\<mot_de_passe\>' /cert:ignore /auth-only

Le résultat « Authentication only, exit status 0 » confirme que Windows accepte les identifiants.

<img src="les-tp-de-vero_media/image29.jpeg" style="width:6.3in;height:3.52899in" />

<img src="les-tp-de-vero_media/image30.jpeg" style="width:6.29711in;height:0.91304in" />

<img src="les-tp-de-vero_media/image31.jpeg" style="width:6.29894in;height:2.27536in" /> **5. Partie 4 : Activation du service RDP sous VirtualBox**

VirtualBox peut fournir un accès distant à une machine virtuelle via son serveur VRDE, qui utilise le protocole RDP. Cette fonction nécessite l'Extension Pack.

**5.1 Installation de l'Extension Pack**

La version de l'Extension Pack doit correspondre exactement à celle de VirtualBox. L'installation de la version 7.2 a échoué avec l'erreur VERR_VERSION_MISMATCH (attendu 7.2, trouvé 7.1). J'ai installé la version 7.1.6, adaptée à ma version de VirtualBox.

<img src="les-tp-de-vero_media/image32.jpeg" style="width:6.3in;height:3.2971in" /> **5.2 Paramétrage de la machine virtuelle**

VM éteinte : Configuration \> Affichage \> Affichage distant.

| Paramètre                  | Valeur |
|----------------------------|--------|
| Activer le serveur         | coché  |
| Port du serveur            | 3390   |
| Méthode d'authentification | Null   |

Le TP utilise le port 3389, mais ce port est déjà occupé par le service RDP de Windows sur la même machine. J'ai donc choisi 3390 pour éviter un conflit.

**6. Partie 2 : Connexion depuis un client Windows**

La VM étant démarrée, j'ai lancé l'outil Connexion Bureau à distance avec la commande :

Mstsc. Dans le champ Ordinateur : 192.168.1.55:3390 (adresse du PC hôte et port du VRDE). Après la confirmation de l'avertissement d'identité de l'ordinateur distant, le bureau Ubuntu de la VM s'affiche. J'ai vérifié la prise de contrôle en ouvrant un terminal dans la session distante et en lançant : ip a

Les options (Affichage, Ressources locales, Expérience) permettent de régler la résolution, la profondeur de couleur, le partage du presse-papiers et des lecteurs, et la qualité selon la bande passante.<img src="les-tp-de-vero_media/image33.jpeg" style="width:6.29861in;height:1.56522in" />

<img src="les-tp-de-vero_media/image34.jpeg" style="width:6.07338in;height:3.42754in" />

<img src="les-tp-de-vero_media/image35.jpeg" style="width:6.29788in;height:3.28986in" /> **7. Difficultés rencontrées**

| Problème                                                              | Cause                                                                              | Solution                                                                            |
|-----------------------------------------------------------------------|------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------|
| Mot de passe du compte principal oublié, RDP refusé sans mot de passe | RDP exige un compte avec mot de passe                                              | Création du compte dédié tprdp et ajout au groupe Utilisateurs du Bureau à distance |
| Erreur de résolution de nom avec nc                                   | Utilisation du texte IP_WINDOWS à la place de l'adresse                            | Remplacement par l'adresse réelle 192.168.1.55                                      |
| Bureau Windows invisible dans Remmina                                 | Le client est une VM dans la session Windows verrouillée par la connexion distante | Validation avec xfreerdp /auth-only                                                 |
| VERR_VERSION_MISMATCH                                                 | Extension Pack 7.2 pour VirtualBox 7.1                                             | Installation de l'Extension Pack 7.1.6                                              |
| Conflit possible sur le port 3389                                     | Windows et VirtualBox sur la même machine                                          | Port 3390 pour le VRDE                                                              |

**8. Remarques de sécurité**

- RDP écoute sur le port TCP 3389 : il ne doit pas être exposé directement sur Internet. On le protège par un VPN ou un pare-feu qui limite les sources autorisées.

- Utiliser des comptes avec un mot de passe robuste et limiter les utilisateurs autorisés au strict nécessaire.

- L'authentification Null du VRDE de VirtualBox n'exige aucun mot de passe : elle convient pour un test en réseau local mais pas en production. On peut utiliser l'authentification Externe ou Guest.

- Le certificat présenté par le serveur doit être vérifié avant d'être accepté, pour éviter une attaque de type homme du milieu.

- Supprimer les comptes de test à la fin du TP : net user tprdp /delete.

**9. Conclusion**

Ce TP m'a permis d'activer et de sécuriser le service RDP sur Windows, de m'y connecter depuis un client Linux (Remmina, FreeRDP), de rendre une machine virtuelle accessible via le VRDE de VirtualBox et de m'y connecter depuis le client Windows mstsc. J'ai aussi vu l'importance des prérequis (édition de Windows, compte avec mot de passe, version de l'Extension Pack, ports) et du comportement des sessions Windows lors d'une connexion distante.

> **Configuration et utilisation de VNC et noVNC**

**1. Objectif**

Configurer un serveur VNC sur une machine Linux pour prendre le contrôle d'un bureau à distance, sécuriser la connexion avec un tunnel SSH, puis donner accès à ce bureau depuis un navigateur web grâce à noVNC et Websockify.

**2. Environnement de travail**

J'ai réalisé le TP seule, avec un PC Windows 11 Pro (adresse 192.168.1.55) et une machine virtuelle Ubuntu sous VirtualBox (adresses 192.168.1.101 et 192.168.1.99, réseau en accès par pont). La VM joue le rôle de serveur VNC et de serveur SSH. Le PC Windows joue le rôle de client : TigerVNC Viewer, PowerShell et navigateur web.

Le TP utilise l'affichage :1 et le port 5901. Sur ma VM, l'affichage :1 est déjà occupé par le bureau graphique d'Ubuntu. J'ai donc utilisé l'affichage :2, qui correspond au port 5902 (5900 + 2). Partout où l'énoncé écrit 5901, j'ai écrit 5902.

**3. VNC, Partie 1 : installation et configuration du serveur**

**3.1 Préparation du réseau de la VM**

La commande apt update échouait avec des erreurs « Le réseau n'est pas accessible », alors que la VM avait bien accès à Internet (ping 8.8.8.8 et ping google.com répondaient). La cause était l'IPv6, qu'apt essaie en premier. J'ai forcé l'IPv4 :

sudo apt -o Acquire::ForceIPv4=true update

echo 'Acquire::ForceIPv4 "true";' \| sudo tee /etc/apt/apt.conf.d/99force-ipv4

<img src="les-tp-de-vero_media/image36.jpeg" style="width:6.3in;height:2.81884in" /> **3.2 Mise à jour, TigerVNC et XFCE**

sudo apt update && sudo apt upgrade -y

sudo apt install tigervnc-standalone-server -y

sudo apt install xfce4 xfce4-goodies -y

<img src="les-tp-de-vero_media/image37.jpeg" style="width:6.3in;height:3.33264in" />

<img src="les-tp-de-vero_media/image38.jpeg" style="width:6.3in;height:2.77431in" /> <img src="les-tp-de-vero_media/image39.jpeg" style="width:6.3in;height:0.24514in" /> **3.3 Initialisation du serveur VNC**

vncserver :2

Le serveur demande un mot de passe VNC, puis affiche qu'il écoute sur le port 5902 pour l'affichage :2. La session s'est arrêtée aussitôt avec le message « cleanly exited too early », ce qui est normal à ce stade, puisque aucun bureau n'était encore défini.

<img src="les-tp-de-vero_media/image40.jpeg" style="width:6.3in;height:0.92361in" /> **3.4 Fichier de démarrage xstartup**

Le fichier proposé par le TP (startxfce4 lancé avec &) ne fonctionnait pas sur ma VM. Le script se terminait aussitôt, TigerVNC pensait la session finie et arrêtait le serveur. J'ai d'abord validé le serveur avec une session minimale :

\#!/bin/bash

exec xterm

Puis j'ai testé XFCE en gardant le bureau au premier plan, avec un bus de session indépendant de celui du bureau Ubuntu :

\#!/bin/bash

unset SESSION_MANAGER

unset DBUS_SESSION_BUS_ADDRESS

exec dbus-run-session -- startxfce4 \> ~/.vnc/xfce.log 2\>&1

chmod +x ~/.vnc/xstartup

<img src="les-tp-de-vero_media/image41.jpeg" style="width:6.3in;height:0.36667in" />

vncserver -localhost no :2

ss -tlnp \| grep 5902

Par défaut, TigerVNC n'écoute que sur 127.0.0.1. L'option -localhost no l'ouvre au réseau, ce qui est nécessaire pour la connexion directe de la Partie 2 (la commande ss doit afficher 0.0.0.0:5902).

<img src="les-tp-de-vero_media/image42.jpeg" style="width:6.3in;height:0.73958in" /> <img src="les-tp-de-vero_media/image43.jpeg" style="width:6.3in;height:0.47083in" />

**4. VNC, Partie 2 : connexion depuis une machine cliente**

La version actuelle de RealVNC Viewer exige un compte ou un essai gratuit, ce qui n'est pas nécessaire pour ce TP. J'ai donc utilisé TigerVNC Viewer, également cité dans l'énoncé, qui est gratuit et se lance sans installation.

<img src="les-tp-de-vero_media/image44.jpeg" style="width:6.3in;height:2.44928in" /> Dans TigerVNC Viewer, j'ai saisi l'adresse de la VM suivie du numéro d'affichage :

192.168.1.101:2

Après le mot de passe VNC, le bureau de la VM s'affiche. Le test de connexion a réussi avec XFCE, et j'ai vérifié l'interaction en ouvrant un terminal et en lançant ip a.

<img src="les-tp-de-vero_media/image45.jpeg" style="width:6.3in;height:1.84783in" /> <img src="les-tp-de-vero_media/image46.jpeg" style="width:6.3in;height:3.47101in" /> <img src="les-tp-de-vero_media/image47.jpeg" style="width:6.3in;height:3.21739in" />

**5. VNC, Partie 3 : sécurisation avec un tunnel SSH**

La connexion de la Partie 2 n'est pas chiffrée (TigerVNC et RealVNC affichent un avertissement). Pour la sécuriser, j'ai remis le serveur VNC en écoute locale seulement :

vncserver -kill :2

vncserver :2

ss -tlnp \| grep 5902

La commande ss affiche alors 127.0.0.1:5902 : VNC n'est plus joignable directement depuis le réseau. J'ai ensuite vérifié que le serveur SSH est actif :

sudo apt install openssh-server -y

sudo systemctl enable --now ssh

ss -tlnp \| grep :22

Le tunnel doit être ouvert depuis le client, c'est-à-dire dans PowerShell sur Windows et pas dans la VM (j'ai d'abord tapé la commande dans la VM par erreur, ce qui n'ouvrait aucun port sur Windows) :

ssh -L 5902:localhost:5902 v06sylva@192.168.1.101

La fenêtre reste ouverte pendant toute la session. Dans TigerVNC Viewer, je me connecte ensuite à localhost:2 : le trafic VNC est transporté dans le tunnel SSH chiffré.

<img src="les-tp-de-vero_media/image48.jpeg" style="width:6.3in;height:0.55797in" />

Pour vérifier le chiffrement, j'ai consulté les journaux SSH de la VM et testé l'accès direct depuis Windows :

sudo journalctl -u ssh -n 15 --no-pager

Test-NetConnection 192.168.1.101 -Port 5902

Le journal contient la ligne « Accepted password for v06sylva from 192.168.1.55 », et le test direct renvoie TcpTestSucceeded : False. Le seul accès à VNC passe donc par le tunnel SSH.

<img src="les-tp-de-vero_media/image49.jpeg" style="width:6.3in;height:1.74638in" /> <img src="les-tp-de-vero_media/image50.jpeg" style="width:6.3in;height:1.84058in" /> **6. noVNC**

**6.1 Installation de noVNC et de Websockify**

sudo apt install git -y

cd /opt

sudo git clone https://github.com/novnc/noVNC.git

cd /opt/noVNC

ls

Pour Websockify, la commande du TP (sudo pip3 install websockify) est souvent refusée sur Ubuntu 24.04, avec l'erreur « externally-managed-environment ». J'ai installé le paquet de la distribution :

sudo apt install websockify -y

<img src="les-tp-de-vero_media/image51.jpeg" style="width:6.3in;height:1.85507in" /> <img src="les-tp-de-vero_media/image52.jpeg" style="width:6.3in;height:0.17431in" /> **6.2 Lancement de noVNC**

Le serveur VNC tourne sur le port 5902 : la commande du TP est adaptée en conséquence.

cd /opt/noVNC

./utils/novnc_proxy --vnc localhost:5902

Le terminal affiche que le proxy écoute sur le port 6080 et donne l'adresse à ouvrir. Cette commande reste active dans le terminal : il faut la relancer après chaque redémarrage de la VM, tout comme vncserver :2.

<img src="les-tp-de-vero_media/image53.jpeg" style="width:6.3in;height:2.55797in" /> **6.3 Accès par le navigateur**

http://192.168.1.101:6080/vnc.html

La page noVNC s'affiche avec le bouton Connecter. Après le clic et la saisie du mot de passe VNC, l'authentification est acceptée : la barre d'outils noVNC apparaît à gauche et l'icône de déconnexion est active, ce qui prouve que la connexion est établie.

<img src="les-tp-de-vero_media/image54.jpeg" style="width:6.3in;height:3.24638in" />

**7. Problème rencontré : écran noir dans noVNC**

**Ce que j'ai observé**

Dans le navigateur, après l'authentification, la zone d'affichage reste entièrement noire. La barre d'outils noVNC est bien présente et la connexion est active, mais le bureau de la VM n'apparaît pas. Le résultat est le même avec Chrome et Edge, ce qui exclut un problème propre à un navigateur.

<img src="les-tp-de-vero_media/image55.jpeg" style="width:6.29958in;height:3.62319in" />

**Ce qui fonctionne, et ce que cela prouve**

La même session VNC (affichage :2, port 5902) s'affiche correctement dans TigerVNC Viewer, aussi bien en connexion directe que dans le tunnel SSH. Le serveur VNC, le bureau et le mot de passe sont donc corrects. De même, la page noVNC se charge, le proxy Websockify répond sur le port 6080 et le mot de passe est accepté. Chaque maillon fonctionne séparément. Le problème se situe donc à la jonction entre noVNC (le client web) et la session affichée, c'est-à-dire dans la manière dont l'image du bureau est transmise ou dessinée dans le navigateur.

**Ce que j'ai essayé**

J'ai vérifié que le serveur VNC et noVNC tournaient (vncserver -list, ss), relancé la session VNC et le proxy, rafraîchi la page, changé de navigateur (Chrome puis Edge), et comparé avec TigerVNC Viewer sur la même session.

**Pistes pour la résoudre**

Si je devais poursuivre, j'essaierais dans cet ordre : revenir à une version stable de noVNC avec les commandes git fetch --tags et git checkout v1.4.0 dans /opt/noVNC, puis relancer le proxy ; remettre temporairement le fichier xstartup en version minimale (exec xterm) pour vérifier qu'un contenu s'affiche ; enfin tester sans tunnel puis avec le tunnel SSH sur le port 6080 pour écarter un problème réseau.

**8. Sécurisation de noVNC avec un tunnel SSH (étape 5 du TP)**

Le principe est le même que pour VNC : faire écouter le proxy uniquement en local, puis atteindre le port 6080 par un tunnel SSH ouvert depuis Windows.

./utils/novnc_proxy --vnc localhost:5902 --listen 127.0.0.1:6080

ssh -L 6080:localhost:6080 v06sylva@192.168.1.101

Le navigateur ouvre ensuite http://localhost:6080/vnc.html. À cause du problème d'affichage décrit plus haut, je n'ai pas pu valider visuellement cette étape.

**9. Étape 6 : tests de stabilité et questions de réflexion**

**Démarrage automatique**

Le TP demande de redémarrer la machine pour voir si VNC et noVNC démarrent seuls. Dans ma configuration, ce n'est pas le cas : vncserver :2 et novnc_proxy sont lancés à la main. Après un redémarrage de la VM, il faut les relancer. Pour automatiser, il faudrait créer deux services systemd, l'un pour le serveur VNC et l'autre pour noVNC.

**Quelle est l'utilité de Websockify dans l'architecture de noVNC ?**

Le protocole VNC fonctionne avec des connexions TCP classiques, alors qu'un navigateur ne peut communiquer qu'en HTTP et en WebSocket. Websockify joue le rôle de traducteur : il reçoit les connexions WebSocket du navigateur et les transmet en TCP au serveur VNC, et inversement. Sans lui, le code JavaScript de noVNC ne pourrait pas parler au serveur VNC.

**Quelles sont les différences entre noVNC et les autres clients VNC ?**

Un client VNC standard (TigerVNC Viewer, RealVNC Viewer) est un programme installé sur la machine, qui parle directement le protocole VNC. noVNC est un client écrit en JavaScript qui s'exécute dans le navigateur, et qui a besoin d'un proxy (Websockify) entre lui et le serveur. Il n'y a rien à installer côté client, et il fonctionne sur tout système avec un navigateur moderne.

**Quels sont les avantages et inconvénients de noVNC ?**

Avantages : aucun logiciel à installer sur le client, fonctionne sur Windows, Linux, macOS et sur mobile, facile à partager par un simple lien, accès possible depuis un poste où l'on n'a pas les droits d'installation.

Inconvénients : performances généralement inférieures à un client natif, dépendance à un proxy supplémentaire (Websockify) qui complique l'architecture et peut tomber en panne, risque de sécurité si l'on expose le port 6080 sans chiffrement (le trafic est en HTTP clair par défaut) et sensibilité aux versions du navigateur et du serveur, comme je l'ai constaté avec l'écran noir.

**10. Remarques de sécurité**

- Le trafic VNC n'est pas chiffré par défaut. Le tunnel SSH est la manière recommandée de le protéger.

- Remettre le serveur VNC en écoute locale (127.0.0.1) quand on utilise un tunnel, pour qu'il ne soit plus joignable directement.

- Ne pas exposer les ports 5900 et suivants ni le port 6080 directement sur Internet.

- Utiliser un mot de passe VNC robuste et, avec noVNC, passer par un certificat HTTPS ou un tunnel SSH.

**11. Conclusion**

Ce TP m'a permis d'installer et de configurer un serveur VNC avec TigerVNC et XFCE, de m'y connecter depuis un client Windows, de sécuriser la connexion avec un tunnel SSH, et d'installer noVNC avec Websockify pour un accès par navigateur. Le serveur VNC et le tunnel SSH ont été validés, avec des preuves dans les journaux et par le blocage de l'accès direct. Pour noVNC, l'installation et l'authentification fonctionnent, mais l'affichage du bureau reste noir dans le navigateur ; j'ai décrit les tests effectués, les causes probables et les pistes pour corriger ce point. J'ai aussi appris à adapter les commandes d'un énoncé à mon environnement (affichage :2 et port 5902, IPv6, client RealVNC, Websockify via apt).

> Mise en place du serveur DHCP

L'infrastructure mise en place est composée de trois machines virtuelles :

**1. Machine serveur DHCP**

Cette machine joue le rôle de serveur. Elle est chargée de distribuer automatiquement les paramètres réseau aux machines clientes.

**2. Machine cliente 1**

Elle représente le premier poste client. Elle doit obtenir automatiquement une adresse IP auprès du serveur DHCP.

**3. Machine cliente 2**

Elle représente le deuxième poste client. Elle doit également recevoir sa configuration réseau automatiquement.

En complément, le serveur héberge une base de données MariaDB destinée à conserver les informations relatives aux baux DHCP.

**MISE EN PLACE DES MACHINES VIRTUELLES**

Nous avons utilisé VirtualBox pour créer les trois machines virtuelles.

Une machine a été configurée comme serveur et les deux autres comme clients.

Les interfaces réseau ont été configurées conformément à l'architecture demandée, en utilisant les modes Host-Only et réseau interne.

Cette configuration permet de mettre en place un environnement réseau virtuel dans lequel les machines peuvent communiquer entre elles.

<img src="les-tp-de-vero_media/image56.png" style="width:2.24187in;height:1.41668in" />

**Installation des composants**

Nous avons commencé par installer les différents composants nécessaires au projet à l'aide de la commande suivante :

sudo apt install kea-dhcp4-server mariadb-server kea-admin -y

Cette commande permet d'installer :

- Kea DHCPv4 pour l'attribution automatique des adresses IP.

- MariaDB pour la gestion de la base de données.

- Kea Admin pour l'administration du schéma de base de données.

**Mise en place de la base de données MariaDB**

Après l'installation, nous avons vérifié la version de MariaDB et l'état de son service.

Commandes utilisées :

mariadb --version

sudo systemctl status mariadb

Nous avons ensuite accédé à MariaDB avec la commande :

sudo mariadb

La commande suivante permet de consulter les bases de données disponibles :

SHOW DATABASES;

<img src="les-tp-de-vero_media/image57.png" style="width:6.3041in;height:1.10217in" />

Nous avons également consulté les tables de stockage des baux DHCP, notamment la table lease4, destinée aux baux IPv4.<img src="les-tp-de-vero_media/image58.png" style="width:6.30478in;height:3.94502in" /><img src="les-tp-de-vero_media/image59.png" style="width:6.30571in;height:3.56845in" /><img src="les-tp-de-vero_media/image60.png" style="width:6.31054in;height:0.6823in" />

**4. Configuration du serveur DHCP**

Le serveur DHCP utilisé dans ce projet est Kea DHCPv4.

Sa configuration s'effectue dans le fichier :

/etc/kea/kea-dhcp4.conf

Ce fichier permet de définir les paramètres de fonctionnement du serveur, notamment l'interface réseau, le sous-réseau, la plage d'adresses IP et les paramètres de connexion à la base de données.

<img src="les-tp-de-vero_media/image61.png" style="width:6.30931in;height:2.94641in" /><img src="les-tp-de-vero_media/image62.png" style="width:6.3121in;height:2.13452in" />

**Vérification du fonctionnement**

Nous avons effectué des vérifications afin de contrôler le fonctionnement des services installés.

La commande suivante permet de consulter l'état du serveur DHCP :

sudo systemctl status kea-dhcp4-server

La table lease4 a également été consultée afin de vérifier la présence des informations relatives aux baux IPv4.

<img src="les-tp-de-vero_media/image63.png" style="width:5.71306in;height:2.2845in" />

**Difficultés rencontrées**

Lors de la réalisation du TP, nous avons rencontré des difficultés avec le démarrage des deux machines clientes ainsi qu'avec le lancement du service Kea DHCPv4.

Une erreur de configuration a notamment été détectée lors de la vérification du fichier kea-dhcp4.conf. La table lease4 était également vide au moment de sa consultation.

Ces difficultés nécessitent des vérifications supplémentaires avant de pouvoir valider complètement le fonctionnement de l'infrastructure.

**7. Conclusion**

Ce travail pratique nous a permis d'installer Kea DHCPv4 et MariaDB sur Ubuntu 24.04 et de découvrir leur utilisation dans une infrastructure réseau.

Nous avons également étudié la configuration du serveur DHCP et la structure de la base de données destinée à conserver les informations relatives aux baux IPv4.

La finalisation des tests sur les machines clientes et la validation de l'enregistrement des baux permettront de confirmer le fonctionnement complet du système.
