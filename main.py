from scanner.ports import scanner_ports

cible = "127.0.0.1"
ouverts = scanner_ports(cible, range(1, 1025))

for port in ouverts:
    print("Port", port, "ouvert")