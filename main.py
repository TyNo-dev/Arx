import argparse
import ipaddress
import os
import time
from scanner.ports import scanner_ports
from scanner.hotes import trouver_hotes
from scanner.banniere import lire_bannieres
from scanner.affichage import afficher_debut, afficher_hotes, afficher_resultats, afficher_fin, exporter_json


def lire_ports(texte):
    # en cas de texte invalide ("abc", "1-2-3"...), int() ou split lèvent une ValueError
    # "1-1024" -> ports de 1 à 1024
    if "-" in texte:
        debut, fin = texte.split("-")
        ports = range(int(debut), int(fin) + 1)
    # "22,80,443" -> [22, 80, 443]
    else:
        ports = [int(p) for p in texte.split(",")]

    # un port valide est entre 1 et 65535 (et "100-50" donne une liste vide)
    if len(ports) == 0 or min(ports) < 1 or max(ports) > 65535:
        raise ValueError
    return ports


parser = argparse.ArgumentParser(description="Mini scanner de ports")
parser.add_argument("cible", help="adresse IP ou réseau à scanner (ex : 192.168.122.0/24)")
parser.add_argument("-p", "--ports", default="1-1024", help="ex : 1-1024 ou 22,80,443")
parser.add_argument("-t", "--threads", type=int, default=100, help="nombre de threads (100 par défaut)")
parser.add_argument("-b", "--bannieres", action="store_true", help="récupérer la bannière des ports ouverts")
parser.add_argument("-s", "--syn", action="store_true", help="scan SYN avec Scapy (Linux, root nécessaire)")
parser.add_argument("-o", "--sortie", help="enregistrer les résultats dans un fichier JSON")
args = parser.parse_args()

# vérification des arguments : parser.error affiche l'usage et quitte le programme
try:
    ports = lire_ports(args.ports)
except ValueError:
    parser.error("ports invalides : " + args.ports + " (ex : 1-1024 ou 22,80,443, entre 1 et 65535)")

try:
    reseau = ipaddress.ip_network(args.cible, strict=False)
except ValueError:
    parser.error("cible invalide : " + args.cible + " (ex : 192.168.122.10 ou 192.168.122.0/24)")

# le scanner utilise des sockets IPv4 (AF_INET) : on refuse l'IPv6
if reseau.version != 4:
    parser.error("seules les adresses IPv4 sont gérées")

if args.threads < 1:
    parser.error("le nombre de threads doit être au moins 1")

if args.syn:
    # os.geteuid() n'existe que sous Linux/macOS ; 0 = utilisateur root
    if not hasattr(os, "geteuid") or os.geteuid() != 0:
        parser.error("le scan SYN nécessite Linux et les droits root (sudo)")
    # Scapy n'est importé que si on en a besoin
    from scanner.syn import scanner_ports_syn
    methode = "scan SYN"
else:
    methode = f"scan connect, {args.threads} threads"

debut = time.time()
afficher_debut(args.cible, args.ports, methode)

# un "/" dans la cible = un réseau : on cherche d'abord les hôtes actifs
if "/" in args.cible:
    hotes = trouver_hotes(args.cible, args.threads)
    afficher_hotes(hotes)
else:
    hotes = [args.cible]

# on garde les résultats de chaque hôte pour l'export JSON
resultats = []

for hote in hotes:
    if args.syn:
        ouverts = scanner_ports_syn(hote, ports)
    else:
        ouverts = scanner_ports(hote, ports, args.threads)

    # dictionnaire {port: bannière}, rempli seulement avec l'option -b
    bannieres = {}
    if args.bannieres:
        bannieres = lire_bannieres(hote, ouverts, args.threads)

    afficher_resultats(hote, ouverts, bannieres)
    resultats.append((hote, ouverts, bannieres))

afficher_fin(time.time() - debut)

if args.sortie:
    try:
        exporter_json(args.sortie, args.cible, methode, resultats)
        print("Résultats enregistrés dans", args.sortie)
    except OSError:
        # dossier inexistant, pas le droit d'écrire...
        print("Impossible d'écrire le fichier", args.sortie)
