#!/usr/bin/env python3
"""Verificação rápida da rede antes da demonstração.

Mostra o nome do computador, os endereços IP locais, confirma se a porta
escolhida está livre e, opcionalmente, testa a ligação a outro computador.
"""

import argparse
import socket
import sys


def enderecos_locais():
    enderecos = set()

    try:
        for informacao in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            enderecos.add(informacao[4][0])
    except OSError:
        pass

    sonda = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sonda.connect(("192.168.255.255", 1))
        enderecos.add(sonda.getsockname()[0])
    except OSError:
        pass
    finally:
        sonda.close()

    return sorted(endereco for endereco in enderecos if not endereco.startswith("127."))


def porta_livre(porta):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sonda:
        sonda.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sonda.bind(("0.0.0.0", porta))
        except OSError:
            return False
    return True


def testar_ligacao(ip, porta):
    try:
        with socket.create_connection((ip, porta), timeout=3):
            return True, "ligação aceite"
    except OSError as erro:
        return False, str(erro)


def main():
    parser = argparse.ArgumentParser(description="Verificar a rede antes da demonstração")
    parser.add_argument("--porta", type=int, default=50000, help="porta TCP a testar")
    parser.add_argument("--colega", help="IP do colega para testar a ligação")
    argumentos = parser.parse_args()

    print(f"Computador: {socket.gethostname()}")
    locais = enderecos_locais()
    if locais:
        print("Endereços IP locais:")
        for endereco in locais:
            print(f"  {endereco}  ->  use este valor no /conectar do colega")
    else:
        print("Não foi possível detetar um IP de rede local.")

    if porta_livre(argumentos.porta):
        print(f"Porta {argumentos.porta}: livre para o chat.")
    else:
        print(f"Porta {argumentos.porta}: ocupada. Escolha outra com --porta.")

    if argumentos.colega:
        ok, detalhe = testar_ligacao(argumentos.colega, argumentos.porta)
        estado = "OK" if ok else "FALHOU"
        print(f"Ligação a {argumentos.colega}:{argumentos.porta}: {estado} ({detalhe})")
        if not ok:
            print("Verifique se o chat está a correr no colega e se o firewall permite a porta.")
            sys.exit(1)


if __name__ == "__main__":
    main()
