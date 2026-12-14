import socket
from concurrent.futures import ThreadPoolExecutor

def lire_banniere(ip, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect((ip, port))
        try:
            # cas 1 : le service parle en premier (SSH, FTP, SMTP...)
            donnees = s.recv(1024)
        except socket.timeout:
            # cas 2 : le service attend qu'on parle (HTTP) -> on envoie une petite requête
            s.send(b"HEAD / HTTP/1.0\r\n\r\n")
            donnees = s.recv(1024)
        s.close()
    except OSError:
        # connexion refusée, timeout, connexion coupée... : pas de bannière
        return ""

    # octets -> texte, en ignorant les caractères illisibles
    texte = donnees.decode(errors="ignore")
    lignes = texte.splitlines()

    # pour un serveur web, la ligne "Server:" est la plus intéressante
    for ligne in lignes:
        if ligne.lower().startswith("server:"):
            return ligne.strip()

    # sinon on garde le texte brut, en remplaçant les caractères non imprimables
    # (octets binaires, retours à la ligne...) par des espaces
    propre = ""
    for caractere in texte:
        if caractere.isprintable():
            propre += caractere
        else:
            propre += " "
    # split() puis join() : enlève les espaces en trop
    propre = " ".join(propre.split())
    # on limite la longueur pour garder un tableau lisible
    return propre[:60]

def lire_bannieres(ip, ports, nb_threads=100):
    # même principe que scanner_ports : on lit les bannières en parallèle
    # sinon un service muet coûte jusqu'à 4 s, et les attentes s'additionnent
    with ThreadPoolExecutor(max_workers=nb_threads) as groupe:
        textes = groupe.map(lambda port: lire_banniere(ip, port), ports)
        # dict(zip(...)) : {port1: texte1, port2: texte2, ...}
        return dict(zip(ports, textes))
