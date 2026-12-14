import json
import socket
from datetime import datetime

def afficher_debut(cible, texte_ports, methode):
    # methode : par exemple "scan SYN" ou "scan connect, 100 threads"
    print(f"Arx - scan de {cible} (ports {texte_ports}, {methode})")

def afficher_hotes(hotes):
    print()
    if hotes:
        print(f"{len(hotes)} hôte(s) actif(s) : {', '.join(hotes)}")
    else:
        print("Aucun hôte actif trouvé")

def nom_service(port):
    # nom habituel du port (22 -> "ssh"), lu dans la liste des services du système
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        # port sans nom connu
        return "?"

def afficher_resultats(hote, ouverts, bannieres):
    print()
    print(f"Résultats pour {hote}")
    if not ouverts:
        print("Aucun port ouvert trouvé")
        return

    # en-tête du tableau : la colonne BANNIERE seulement si on a des bannières
    # {texte:<10} = le texte complété par des espaces jusqu'à 10 caractères
    if bannieres:
        print(f"{'PORT':<10}{'SERVICE':<14}BANNIERE")
    else:
        print(f"{'PORT':<10}SERVICE")

    for port in ouverts:
        colonne_port = f"{port}/tcp"
        if bannieres:
            print(f"{colonne_port:<10}{nom_service(port):<14}{bannieres[port]}")
        else:
            print(f"{colonne_port:<10}{nom_service(port)}")

def afficher_fin(duree):
    print()
    print(f"Scan terminé en {duree:.1f} s")

def exporter_json(nom_fichier, cible, methode, resultats):
    # resultats : liste de (hote, ports ouverts, dictionnaire des bannières)
    # on construit des dictionnaires et des listes, que json sait écrire directement
    donnees = {
        "cible": cible,
        "methode": methode,
        "date": datetime.now().isoformat(timespec="seconds"),
        "hotes": [],
    }
    for hote, ouverts, bannieres in resultats:
        ports = []
        for port in ouverts:
            ports.append({
                "port": port,
                "service": nom_service(port),
                # .get : bannière vide si on n'a pas utilisé -b
                "banniere": bannieres.get(port, ""),
            })
        donnees["hotes"].append({"ip": hote, "ports": ports})

    # "w" = écriture (le fichier est créé ou écrasé)
    # indent=2 : fichier lisible ; ensure_ascii=False : garde les accents
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, indent=2, ensure_ascii=False)
