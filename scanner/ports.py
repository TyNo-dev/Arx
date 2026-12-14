import socket
from concurrent.futures import ThreadPoolExecutor

def scanner_port(ip, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    ouvert = s.connect_ex((ip, port)) == 0
    s.close()
    return ouvert

def scanner_ports(ip, ports, nb_threads=100):
    ouverts = []
    with ThreadPoolExecutor(max_workers=nb_threads) as groupe:
        # chaque thread appelle scanner_port(ip, port) pour un port de la liste
        resultats = groupe.map(lambda port: scanner_port(ip, port), ports)
        # map garde l'ordre : on associe chaque port à son résultat
        for port, ouvert in zip(ports, resultats):
            if ouvert:
                ouverts.append(port)
    return ouverts
