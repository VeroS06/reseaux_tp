#!/usr/bin/env python3
"""Tests de l'infrastructure SMARTTECH, à lancer depuis cli-linux.
Les tests de la matrice des droits sont générés depuis spec/matrice-droits.yaml.
Usage : SMB_PASSWORD=... python3 tests/lancer_tests_sylva.py [matrice.yaml]"""
import getpass
import os
import socket
import subprocess
import sys
import tempfile

import yaml

SRV = "srv.glsi.lan"
SRV_IP = "192.168.56.10"
CLI_IP = "192.168.56.50"
SSH_USER = "v06sylva"
resultats = []


def run(cmd, env=None, timeout=30):
    e = os.environ.copy()
    if env:
        e.update(env)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, env=e,
                           timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def check(nom, ok, detail=""):
    resultats.append(ok)
    suite = f"  -> {detail.strip()[:110]}" if (not ok and detail) else ""
    print(f"[{'PASS' if ok else 'FAIL'}] {nom}{suite}")


def smb(partage, user, commande, mdp, extra=None):
    cmd = ["smbclient", f"//{SRV}/{partage}", "-U", user, "-c", commande]
    if extra:
        cmd += extra
    return run(cmd, env={"PASSWD": mdp})


def acces_ok(rc, out):
    return rc == 0 and "NT_STATUS" not in out


def titre(texte):
    print(f"\n=== {texte} ===")


def niveau(spec, user, partage):
    p = spec["partages"][partage]
    droits = [p["acces"][g] for g in spec["utilisateurs"][user]["groupes"]
              if g in p["acces"]]
    if "rw" in droits:
        return "rw"
    if "ro" in droits:
        return "ro"
    return "aucun"


def port_ouvert(ip, port):
    try:
        socket.create_connection((ip, port), timeout=3).close()
        return True
    except OSError:
        return False


def tests_dhcp():
    titre("DHCP (Kea)")
    _, out = run(["ip", "-4", "-o", "addr", "show"])
    ligne = [l for l in out.splitlines() if CLI_IP in l]
    check(f"adresse {CLI_IP} reçue", bool(ligne), out)
    check("adresse obtenue par DHCP (dynamic)",
          bool(ligne) and "dynamic" in ligne[0], out)
    _, out = run(["resolvectl", "dns"])
    check(f"serveur DNS {SRV_IP} distribué", SRV_IP in out, out)
    _, out = run(["resolvectl", "domain"])
    check("domaine glsi.lan distribué", "glsi.lan" in out, out)


def tests_dns():
    titre("DNS (BIND9)")
    directs = {"srv.glsi.lan": "192.168.56.10",
               "pc-win.glsi.lan": "192.168.56.1",
               "cli-linux.glsi.lan": "192.168.56.50"}
    for nom, ip in directs.items():
        _, out = run(["dig", "+short", nom])
        check(f"résolution directe {nom} = {ip}", ip in out.split(), out)
    for alias in ("fichiers.glsi.lan", "bureau.glsi.lan"):
        _, out = run(["dig", "+short", alias])
        check(f"alias {alias} -> srv", SRV_IP in out.split(), out)
    for nom, ip in directs.items():
        _, out = run(["dig", "+short", "-x", ip])
        check(f"résolution inverse {ip} = {nom}", nom + "." in out.split(), out)


def tests_ssh():
    titre("SSH")
    base = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new"]
    rc, out = run(base + ["-o", "PasswordAuthentication=no",
                          f"{SSH_USER}@{SRV}", "echo ok"])
    check("connexion SSH par clé vers srv", rc == 0 and "ok" in out, out)
    rc, out = run(base + ["-o", "PubkeyAuthentication=no",
                          "-o", "PreferredAuthentications=password",
                          f"{SSH_USER}@{SRV}", "true"])
    check("connexion SSH par mot de passe refusée",
          rc != 0 and "denied" in out.lower(), out)


def tests_ports():
    titre("Ports")
    for port, attendu in ((22, True), (53, True), (445, True),
                          (139, False), (3142, False)):
        etat = "ouvert" if attendu else "fermé"
        check(f"port {port}/tcp {etat} sur srv", port_ouvert(SRV_IP, port) == attendu)


def tests_matrice(spec, mdp, fichier):
    titre("Matrice des droits (générée depuis le YAML)")
    nom = f"test_sylva_{os.getpid()}.txt"
    for u in spec["utilisateurs"]:
        for part, p in spec["partages"].items():
            if p.get("type") == "personnel":
                continue
            attendu = niveau(spec, u, part)
            rc, out = smb(part, u, "ls", mdp)
            lecture = acces_ok(rc, out)
            if attendu == "aucun":
                check(f"{u} -> {part} : aucun accès", not lecture, out)
                continue
            check(f"{u} -> {part} : lecture autorisée", lecture, out)
            rc, out = smb(part, u, f"put {fichier} {nom}", mdp)
            ecriture = acces_ok(rc, out)
            etat = "autorisée" if attendu == "rw" else "refusée"
            check(f"{u} -> {part} : écriture {etat}",
                  ecriture == (attendu == "rw"), out)
            if ecriture:
                smb(part, u, f"rm {nom}", mdp)


def tests_homes(spec, mdp, fichier):
    titre("Dossiers personnels (homes)")
    nom = f"test_sylva_{os.getpid()}.txt"
    users = list(spec["utilisateurs"])
    for u in users:
        rc, out = smb("homes", u, f"put {fichier} {nom}", mdp)
        check(f"{u} -> son dossier personnel : écriture", acces_ok(rc, out), out)
        smb("homes", u, f"rm {nom}", mdp)
        for autre in users:
            if autre != u:
                rc, out = smb(autre, u, "ls", mdp)
                check(f"{u} -> dossier de {autre} : refusé",
                      not acces_ok(rc, out), out)


def tests_invite(spec):
    titre("Accès invité")
    rc, out = run(["smbclient", "-L", f"//{SRV}", "-N"])
    check("liste des partages sans compte refusée", rc != 0, out)
    for part, p in spec["partages"].items():
        cible = "homes" if p.get("type") == "personnel" else part
        rc, out = run(["smbclient", f"//{SRV}/{cible}", "-N", "-c", "ls"])
        check(f"partage {cible} sans compte refusé", rc != 0, out)


def tests_securite(spec, mdp):
    titre("Sécurité SMB (SMB3, signature, chiffrement)")
    user = next(iter(spec["utilisateurs"]))
    rc, out = smb("projets", user, "ls", mdp,
                  extra=["--option=client max protocol=SMB2_10"])
    check("SMB1 et SMB2 refusés (SMB3 minimum)", rc != 0, out)
    ssh = ["ssh", "-o", "BatchMode=yes", f"{SSH_USER}@{SRV}"]
    _, out = run(ssh + ["testparm -s --parameter-name='server signing' 2>/dev/null"])
    check("signature obligatoire (server signing = mandatory)",
          ("mandatory" in out.lower() or "required" in out.lower()), out)
    _, out = run(ssh + ["testparm -s --section-name=direction "
                        "--parameter-name='server smb encrypt' 2>/dev/null"])
    check("chiffrement exigé sur direction (required)",
          "required" in out.lower(), out)
    membres_direction = [u for u in spec["utilisateurs"]
                         if niveau(spec, u, "direction") != "aucun"]
    if membres_direction:
        u = membres_direction[0]
        rc, out = smb("direction", u, "ls", mdp, extra=["--option=client smb encrypt=required"])
        check(f"direction accessible en session chiffrée ({u})",
              acces_ok(rc, out), out)


def tests_montage_windows():
    titre("Partage Windows monte sur cli-linux")
    pt = "/mnt/direction_win_sylva"
    rc, out = run(["findmnt", "-n", "-o", "FSTYPE,SOURCE", pt])
    check("partage Windows monte en cifs sur " + pt, rc == 0 and "cifs" in out, out)
    fstab = open("/etc/fstab").read()
    check("montage permanent (ligne dans /etc/fstab)", pt in fstab and "cifs" in fstab)
    check("aucun mot de passe dans /etc/fstab", "password=" not in fstab)
    rc, out = run(["stat", "-c", "%a %U", "/etc/smb-credentials-pcwin"])
    check("fichier d'identifiants protege (600, root)", out.strip() == "600 root", out)
    check("port 445 ouvert sur pc-win (192.168.56.1)", port_ouvert("192.168.56.1", 445))
    fichier = os.path.join(pt, f"test_sylva_{os.getpid()}.txt")
    try:
        with open(fichier, "w") as f:
            f.write("ecriture depuis cli-linux\n")
        ok = os.path.exists(fichier)
        os.remove(fichier)
    except OSError as e:
        ok, _ = False, e
    check("ecriture dans le partage Windows", ok)


def main():
    defaut = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", "spec", "matrice-droits.yaml")
    chemin = sys.argv[1] if len(sys.argv) > 1 else defaut
    with open(chemin) as f:
        spec = yaml.safe_load(f)
    mdp = os.environ.get("SMB_PASSWORD") or getpass.getpass(
        "Mot de passe des comptes Samba : ")
    tmp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
    tmp.write("fichier de test SMARTTECH\n")
    tmp.close()
    try:
        tests_dhcp()
        tests_dns()
        tests_ssh()
        tests_ports()
        tests_matrice(spec, mdp, tmp.name)
        tests_homes(spec, mdp, tmp.name)
        tests_invite(spec)
        tests_securite(spec, mdp)
        tests_montage_windows()
    finally:
        os.unlink(tmp.name)
    ok = sum(resultats)
    print(f"\nRésultat : {ok}/{len(resultats)} tests réussis")
    sys.exit(0 if ok == len(resultats) else 1)


if __name__ == "__main__":
    main()
