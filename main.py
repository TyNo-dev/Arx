import argparse
from scanner.ports import scanner_ports


def lire_ports(texte):
    # "1-1024" -> ports de 1 à 1024
    if "-" in texte:
        debut, fin = texte.split("-")
        return range(int(debut), int(fin) + 1)
    # "22,80,443" -> [22, 80, 443]
    return [int(p) for p in texte.split(",")]


parser = argparse.ArgumentParser(description="Mini scanner de ports")
parser.add_argument("cible", help="adresse IP à scanner")
parser.add_argument("-p", "--ports", default="1-1024", help="ex : 1-1024 ou 22,80,443")
parser.add_argument("-t", "--threads", type=int, default=100, help="nombre de threads (100 par défaut)")
args = parser.parse_args()

ports = lire_ports(args.ports)
print("Scan de", args.cible, "...")

ouverts = scanner_ports(args.cible, ports, args.threads)

for port in ouverts:
    print("Port", port, "ouvert")

if not ouverts:
    print("Aucun port ouvert trouvé")