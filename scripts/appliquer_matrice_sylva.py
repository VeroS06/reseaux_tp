#!/usr/bin/env python3
"""Applique spec/matrice-droits.yaml sur srv : groupes, utilisateurs,
comptes Samba, dossiers et ACL. Relançable sans erreur ni doublon.
À lancer avec sudo."""
import getpass
import grp
import os
import pwd
import subprocess
import sys

import yaml

SUFFIXE = "_sylva"
_mdp = None


def run(cmd, entree=None, muet=False):
    subprocess.run(cmd, check=True, text=True, input=entree,
                   stdout=subprocess.DEVNULL if muet else None)


def groupe_existe(nom):
    try:
        grp.getgrnam(nom)
        return True
    except KeyError:
        return False


def utilisateur_existe(nom):
    try:
        pwd.getpwnam(nom)
        return True
    except KeyError:
        return False


def creer_groupe(nom):
    if groupe_existe(nom):
        print(f"[=] groupe {nom} déjà présent")
    else:
        run(["groupadd", nom])
        print(f"[+] groupe {nom} créé")


def fixer_membres(groupe, membres):
    """Remplace la liste des membres : ajoute et retire au besoin."""
    run(["gpasswd", "-M", ",".join(sorted(membres)), groupe], muet=True)
    print(f"[=] {groupe} : {', '.join(sorted(membres)) or '(vide)'}")


def mot_de_passe():
    global _mdp
    if _mdp is None:
        _mdp = os.environ.get("SMB_PASSWORD") or getpass.getpass(
            "Mot de passe des nouveaux comptes Samba : ")
    return _mdp


def comptes_samba():
    sortie = subprocess.run(["pdbedit", "-L"], capture_output=True,
                            text=True).stdout
    return {ligne.split(":")[0] for ligne in sortie.splitlines() if ligne}


def niveaux(spec):
    """Pour chaque partage : utilisateurs en rw et en ro (le plus fort gagne)."""
    res = {}
    for nom, p in spec["partages"].items():
        if p.get("type") == "personnel":
            continue
        rw, ro = set(), set()
        for u, d in spec["utilisateurs"].items():
            droits = [p["acces"][g] for g in d["groupes"] if g in p["acces"]]
            if "rw" in droits:
                rw.add(u)
            elif "ro" in droits:
                ro.add(u)
        res[nom] = {"rw": rw, "ro": ro}
    return res


def main(chemin_yaml):
    if os.geteuid() != 0:
        sys.exit("Lance ce script avec sudo.")
    with open(chemin_yaml) as f:
        spec = yaml.safe_load(f)

    utilisateurs = spec["utilisateurs"]
    partages = spec["partages"]
    droits = niveaux(spec)
    racine_homes = partages["homes"]["racine"]

    # 1. Groupes (ceux de l'énoncé + un rw et un ro par partage)
    for g in spec["groupes"]:
        creer_groupe(g)
    for nom in droits:
        for n in ("rw", "ro"):
            creer_groupe(f"{nom}_{n}{SUFFIXE}")

    # 2. Utilisateurs, dossiers personnels, comptes Samba
    os.makedirs(racine_homes, exist_ok=True)
    existants = comptes_samba()
    for u in utilisateurs:
        home = os.path.join(racine_homes, u)
        if utilisateur_existe(u):
            print(f"[=] utilisateur {u} déjà présent")
        else:
            run(["useradd", "-M", "-d", home, "-s", "/usr/sbin/nologin", u])
            print(f"[+] utilisateur {u} créé")
        os.makedirs(home, exist_ok=True)
        run(["chown", f"{u}:{u}", home])
        os.chmod(home, 0o700)
        if u in existants:
            print(f"[=] compte Samba {u} déjà présent")
        else:
            mdp = mot_de_passe()
            run(["smbpasswd", "-a", "-s", u], entree=f"{mdp}\n{mdp}\n",
                muet=True)
            print(f"[+] compte Samba {u} créé")
        run(["smbpasswd", "-e", u], muet=True)

    # 3. Appartenance aux groupes (synchronisée avec le YAML)
    for g in spec["groupes"]:
        fixer_membres(g, {u for u, d in utilisateurs.items()
                          if g in d["groupes"]})
    for nom, niv in droits.items():
        for n in ("rw", "ro"):
            fixer_membres(f"{nom}_{n}{SUFFIXE}", niv[n])

    # 4. Dossiers des partages et ACL
    for nom in droits:
        chemin = partages[nom]["chemin"]
        rw, ro = f"{nom}_rw{SUFFIXE}", f"{nom}_ro{SUFFIXE}"
        os.makedirs(chemin, exist_ok=True)
        run(["chown", f"root:{rw}", chemin])
        os.chmod(chemin, 0o2770)
        regles = f"g:{rw}:rwx,g:{ro}:rx"
        run(["setfacl", "-m", regles, chemin])
        run(["setfacl", "-d", "-m", regles, chemin])
        print(f"[=] dossier {chemin} : rw={rw}, ro={ro}")

    # 5. Samba
    run(["systemctl", "enable", "--now", "smbd"], muet=True)
    run(["systemctl", "restart", "smbd"], muet=True)
    print("[ok] matrice appliquée")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : sudo python3 appliquer_matrice_sylva.py matrice.yaml")
    main(sys.argv[1])
