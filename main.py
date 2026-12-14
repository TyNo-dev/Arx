import argparse
from scanner.ports import scanner_ports
from scanner.hotes import trouver_hotes
from scanner.banniere import lire_banniere


def lire_ports(texte):
    # "1-1024" -> ports de 1 à 1024
    if "-" in texte:
        debut, fin = texte.split("-")
        return range(int(debut), int(fin) + 1)
    # "22,80,443" -> [22, 80, 443]
    return [int(p) for p in texte.split(",")]


parser = argparse.ArgumentParser(description="Mini scanner de ports")
parser.add_argument("cible", help="adresse IP ou réseau à scanner (ex : 192.168.122.0/24)")
parser.add_argument("-p", "--ports", default="1-1024", help="ex : 1-1024 ou 22,80,443")
parser.add_argument("-t", "--threads", type=int, default=100, help="nombre de threads (100 par défaut)")
parser.add_argument("-b", "--bannieres", action="store_true", help="récupérer la bannière des ports ouverts")
args = parser.parse_args()

ports = lire_ports(args.ports)

# un "/" dans la cible = un réseau : on cherche d'abord les hôtes actifs
if "/" in args.cible:
    print("Recherche des hôtes actifs sur", args.cible, "...")
    hotes = trouver_hotes(args.cible, args.threads)
    print(len(hotes), "hôte(s) actif(s) :", ", ".join(hotes))
else:
    hotes = [args.cible]

for hote in hotes:
    print()
    print("Scan de", hote, "...")
    ouverts = scanner_ports(hote, ports, args.threads)

    for port in ouverts:
        if args.bannieres:
            print("Port", port, "ouvert ", lire_banniere(hote, port))
        else:
            print("Port", port, "ouvert")

    if not ouverts:
        print("Aucun port ouvert trouvé")
