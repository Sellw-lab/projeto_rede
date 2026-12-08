#!/usr/bin/env python3
"""Demonstração com três participantes no mesmo computador.

Útil quando só existe um computador disponível para a aula. Cria três
instâncias do ChatLAN ligadas em triângulo e mostra o ecrã de cada uma,
para explicar a propagação das mensagens e o controlo de duplicados.
"""

import importlib.util
import time
from importlib.machinery import SourceFileLoader

CARREGADOR = SourceFileLoader("projeto", "Projeto")
ESPECIFICACAO = importlib.util.spec_from_loader("projeto", CARREGADOR)
PROJETO = importlib.util.module_from_spec(ESPECIFICACAO)
ESPECIFICACAO.loader.exec_module(PROJETO)

HOST = "127.0.0.1"
TOTAL_PASSOS = 0


class Ecrã:
    """Guarda o que apareceria no terminal de cada participante."""

    def __init__(self, nome):
        self.nome = nome
        self.linhas = []

    def escrever(self, texto):
        if texto.startswith("Par "):
            return
        self.linhas.append(texto)


def arrancar(nome):
    ecra = Ecrã(nome)
    chat = PROJETO.ChatLAN(nome)
    chat.imprimir = ecra.escrever
    servidor = chat.iniciar_servidor(0, host=HOST)
    return chat, servidor, ecra


def mostrar(ecras, titulo):
    print()
    print("=" * 72)
    print(titulo)
    print("=" * 72)
    for ecra in ecras:
        print(f"\n  Ecrã de {ecra.nome}")
        print("  " + "-" * 68)
        for linha in ecra.linhas[-4:]:
            print(f"  {linha}")


def main():
    print("Demonstração do Chat LAN com três participantes na mesma máquina")
    print("Cada um abre uma porta e liga-se ao seguinte, formando um triângulo.")
    print("Escreva uma mensagem para enviar como 'Ana'. Escreva /sair para terminar.")

    ana, servidor_a, ecra_a = arrancar("Ana")
    bruno, servidor_b, ecra_b = arrancar("Bruno")
    carla, servidor_c, ecra_c = arrancar("Carla")
    ecras = [ecra_a, ecra_b, ecra_c]

    ana.conectar(HOST, servidor_b.server_address[1])
    bruno.conectar(HOST, servidor_c.server_address[1])
    carla.conectar(HOST, servidor_a.server_address[1])
    time.sleep(0.3)

    print("\nLigações criadas: Ana -> Bruno -> Carla -> Ana")
    print("Repare que uma mensagem enviada por Ana chega a Bruno e a Carla,")
    print("mesmo sem ligação direta entre Ana e Carla.\n")

    try:
        while True:
            try:
                linha = input("Ana > ").strip()
            except EOFError:
                break
            if not linha:
                continue
            if linha.lower() in ("/sair", "/quit"):
                break
            ana.enviar_texto(linha)
            time.sleep(0.4)
            mostrar(ecras, f"Mensagem enviada: {linha!r}")
    except KeyboardInterrupt:
        pass
    finally:
        for chat, servidor in ((ana, servidor_a), (bruno, servidor_b), (carla, servidor_c)):
            chat.fechar()
            servidor.shutdown()
            servidor.server_close()
        print("\nDemonstração terminada.")


if __name__ == "__main__":
    main()
