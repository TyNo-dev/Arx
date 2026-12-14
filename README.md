# Arx – mini scanner réseau en Python

Arx est un scanner réseau inspiré de nmap, écrit en Python dans un but d'apprentissage de la cybersécurité.
Il découvre les machines actives d'un sous-réseau, détecte leurs ports TCP ouverts et récupère la bannière des services pour identifier les logiciels et leurs versions.

Le code est volontairement simple (des fonctions, pas de classes, commentaires en français) pour que chaque étape soit facile à lire et à comprendre.

> ⚠️ **Usage légal uniquement.** Scanner un réseau ou une machine sans autorisation est illégal (en France : article 323-1 du Code pénal).
> Utilise Arx uniquement sur tes propres machines ou sur un environnement de test dont tu as l'autorisation écrite.

## Fonctionnalités

- **Scan TCP connect** multithreadé (`ThreadPoolExecutor`), sans droits particuliers
- **Scan SYN** (« half-open ») avec Scapy, comme `nmap -sS` (Linux, root nécessaire)
- **Découverte d'hôtes** sur un sous-réseau (ping sweep), ex. `192.168.122.0/24`
- **Récupération de bannières** (SSH, FTP, SMTP, en-tête `Server:` HTTP…)
- **Affichage en tableau** avec le nom habituel de chaque service
- **Export JSON** des résultats
- **Validation des arguments** avec des messages d'erreur clairs

## Installation

Python 3.8 ou plus récent. Le scan connect n'utilise que la bibliothèque standard.

```bash
git clone <url-du-depot>
cd Arx
```

Pour le scan SYN uniquement, installer Scapy :

```bash
sudo apt install python3-scapy    # Debian / Ubuntu (recommandé, car le scan se lance avec sudo)
# ou : pip install -r requirements.txt
```

## Utilisation

```
python3 main.py [-h] [-p PORTS] [-t THREADS] [-b] [-s] [-o SORTIE] cible
```

| Option | Rôle | Défaut |
|---|---|---|
| `cible` | adresse IP (`192.168.122.10`) ou réseau (`192.168.122.0/24`) | obligatoire |
| `-p`, `--ports` | plage `1-1024` ou liste `22,80,443` | `1-1024` |
| `-t`, `--threads` | nombre de threads (scan connect, découverte, bannières) | `100` |
| `-b`, `--bannieres` | récupère la bannière des ports ouverts | non |
| `-s`, `--syn` | scan SYN avec Scapy (Linux + root) | non |
| `-o`, `--sortie` | enregistre les résultats dans un fichier JSON | non |

### Exemples

```bash
# ports 1 à 1024 d'une machine
python3 main.py 192.168.122.10

# découverte des machines du réseau, puis scan de quelques ports avec bannières
python3 main.py 192.168.122.0/24 -p 22,80,443 -b

# scan SYN, export des résultats
sudo python3 main.py 192.168.122.10 -s -p 1-1024 -o resultats.json
```

### Exemple de sortie

```
Arx - scan de 192.168.122.0/24 (ports 22,80,443, scan connect, 100 threads)

2 hôte(s) actif(s) : 192.168.122.1, 192.168.122.10

Résultats pour 192.168.122.1
Aucun port ouvert trouvé

Résultats pour 192.168.122.10
PORT      SERVICE       BANNIERE
22/tcp    ssh           SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13
80/tcp    http          Server: nginx/1.24.0 (Ubuntu)

Scan terminé en 3.4 s
```

### Exemple d'export JSON (`-o`)

```json
{
  "cible": "192.168.122.10",
  "methode": "scan connect, 100 threads",
  "date": "2026-12-14T16:20:45",
  "hotes": [
    {
      "ip": "192.168.122.10",
      "ports": [
        { "port": 22, "service": "ssh", "banniere": "SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13" }
      ]
    }
  ]
}
```

## Comment ça marche

### Scan TCP connect
Pour chaque port, on tente une vraie connexion TCP avec `socket.connect_ex` (timeout de 0,5 s).
Si la poignée de main (SYN → SYN/ACK → ACK) aboutit, le port est ouvert.
Comme le programme passe presque tout son temps à attendre le réseau, les ports sont testés en parallèle par un groupe de threads.

### Scan SYN (half-open)
Avec Scapy, on fabrique nous-mêmes un paquet TCP avec le drapeau SYN :

| Réponse | État du port |
|---|---|
| SYN/ACK | ouvert |
| RST | fermé |
| rien | filtré (pare-feu) |

La connexion n'est jamais terminée : le noyau répond automatiquement RST au SYN/ACK.
Le service n'enregistre donc pas de connexion, mais un IDS (Suricata, Snort) détecte ce type de scan.
Fabriquer des paquets demande un raw socket, donc les droits root.

### Découverte d'hôtes
Chaque adresse du réseau (calculée avec le module `ipaddress`) reçoit un ping via la commande système `ping`, en parallèle.
Passer par la commande système évite d'avoir besoin des droits root pour envoyer de l'ICMP.

### Bannières
On se connecte au port et on lit ce que le service envoie (SSH, FTP, SMTP parlent en premier).
S'il ne dit rien, on envoie une requête `HEAD / HTTP/1.0` et on garde l'en-tête `Server:`.
Les caractères non imprimables sont retirés, ce qui rend lisibles les protocoles binaires (ex. la version de MySQL) et protège le terminal.

## Structure du projet

```
Arx/
├── main.py              # arguments, validation, enchaînement des étapes
├── requirements.txt     # scapy (seulement pour le scan SYN)
└── scanner/
    ├── ports.py         # scan TCP connect multithreadé
    ├── syn.py           # scan SYN avec Scapy
    ├── hotes.py         # découverte des hôtes actifs (ping sweep)
    ├── banniere.py      # récupération des bannières
    └── affichage.py     # affichage en tableau et export JSON
```

## Environnement de test

Le projet est développé et testé sur un homelab personnel : un mini PC sous Ubuntu Server qui héberge des machines virtuelles KVM/libvirt servant de cibles, sur le réseau virtuel `192.168.122.0/24`.

## Limites connues

- IPv4 et TCP uniquement (pas d'IPv6 ni d'UDP)
- Une machine qui bloque le ping est considérée comme éteinte lors de la découverte d'hôtes
- La colonne SERVICE donne le nom *habituel* du port (`/etc/services`), pas une vraie détection : seule la bannière identifie réellement le logiciel
- Les protocoles binaires (SMB, RPC…) ne renvoient pas de bannière exploitable
- Le scan SYN ne fonctionne que sous Linux

## Pistes d'amélioration

- Afficher les ports filtrés en scan SYN
- Découverte d'hôtes par TCP (ports 80/443) en plus du ping, comme nmap
- Scan UDP
- Rapport HTML
