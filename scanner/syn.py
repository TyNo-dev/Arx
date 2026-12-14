from scapy.all import IP, TCP, sr

def scanner_ports_syn(ip, ports):
    # on fabrique un paquet SYN par port : couche IP (destination) / couche TCP (port, drapeau S)
    paquets = IP(dst=ip) / TCP(dport=list(ports), flags="S")

    # sr = "send and receive" : envoie tous les paquets et attend les réponses pendant 2 s
    # reponses = liste de paires (paquet envoyé, paquet reçu)
    reponses, sans_reponse = sr(paquets, timeout=2, verbose=0)

    ouverts = []
    for envoye, recu in reponses:
        # SYN/ACK (drapeaux "SA") = port ouvert ; RST = port fermé
        if recu.haslayer(TCP) and recu[TCP].flags == "SA":
            ouverts.append(envoye[TCP].dport)
    # les réponses n'arrivent pas forcément dans l'ordre : on trie
    return sorted(ouverts)
