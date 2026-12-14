import socket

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

    # sinon on garde la première ligne
    if lignes:
        return lignes[0].strip()
    return ""
