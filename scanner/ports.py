import socket

def scanner_port(ip, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    ouvert = s.connect_ex((ip, port)) == 0
    s.close()
    return ouvert

def scanner_ports(ip, ports):
    ouverts = []
    for port in ports:
        if scanner_port(ip, port):
            ouverts.append(port)
    return ouverts