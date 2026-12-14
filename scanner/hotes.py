import ipaddress
import platform
import subprocess
from concurrent.futures import ThreadPoolExecutor

def hote_actif(ip):
    # les options de ping ne sont pas les mêmes sous Windows et sous Linux
    if platform.system() == "Windows":
        commande = ["ping", "-n", "1", "-w", "1000", ip]  # 1 ping, attente 1000 ms
    else:
        commande = ["ping", "-c", "1", "-W", "1", ip]     # 1 ping, attente 1 s
    # on cache la sortie de ping, seul le code de retour nous intéresse
    resultat = subprocess.run(commande, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # code de retour 0 = la machine a répondu
    return resultat.returncode == 0

def trouver_hotes(reseau, nb_threads=100):
    # "192.168.122.0/24" -> liste des adresses 192.168.122.1 à 192.168.122.254
    # strict=False accepte aussi "192.168.122.5/24"
    adresses = [str(ip) for ip in ipaddress.ip_network(reseau, strict=False).hosts()]
    actifs = []
    with ThreadPoolExecutor(max_workers=nb_threads) as groupe:
        resultats = groupe.map(hote_actif, adresses)
        for ip, actif in zip(adresses, resultats):
            if actif:
                actifs.append(ip)
    return actifs
