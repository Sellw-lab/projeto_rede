#!/usr/bin/env python3
"""Teste local da troca de mensagens entre duas instâncias do ChatLAN."""

import importlib.util
from importlib.machinery import SourceFileLoader
import json
import socket
import time


CARREGADOR = SourceFileLoader("projeto", "Projeto")
ESPECIFICACAO = importlib.util.spec_from_loader("projeto", CARREGADOR)
PROJETO = importlib.util.module_from_spec(ESPECIFICACAO)
ESPECIFICACAO.loader.exec_module(PROJETO)


class ServidorFake:
    def __init__(self, chat):
        self.chat = chat
        self.servidor = chat.iniciar_servidor(0, host="127.0.0.1")
        self.porta = self.servidor.server_address[1]

    def fechar(self):
        self.chat.fechar()
        self.servidor.shutdown()
        self.servidor.server_close()


def ler_linha(conexao, limite=5):
    conexao.settimeout(limite)
    dados = bytearray()
    while b"\n" not in dados:
        dados.extend(conexao.recv(4096))
    linha, _, _ = dados.partition(b"\n")
    return json.loads(linha.decode("utf-8"))


def main():
    chat_a = PROJETO.ChatLAN("Computador A")
    chat_b = PROJETO.ChatLAN("Computador B")
    recebidas_a = []
    recebidas_b = []
    chat_a.imprimir = recebidas_a.append
    chat_b.imprimir = recebidas_b.append
    servidor_a = ServidorFake(chat_a)
    servidor_b = ServidorFake(chat_b)
    conexao_a = conexao_b = None

    try:
        conexao_a = socket.create_connection(("127.0.0.1", servidor_b.porta), timeout=5)
        conexao_b = socket.create_connection(("127.0.0.1", servidor_a.porta), timeout=5)
        time.sleep(0.1)

        mensagem_a = {"tipo": "chat", "id": "teste-a", "remetente": "A", "horario": "10:00:00", "texto": "Olá de A"}
        mensagem_b = {"tipo": "chat", "id": "teste-b", "remetente": "B", "horario": "10:00:01", "texto": "Olá de B"}
        conexao_a.sendall((json.dumps(mensagem_a) + "\n").encode("utf-8"))
        conexao_b.sendall((json.dumps(mensagem_b) + "\n").encode("utf-8"))

        limite = time.time() + 5
        while time.time() < limite and (not any("Olá de A" in x for x in recebidas_b) or not any("Olá de B" in x for x in recebidas_a)):
            time.sleep(0.05)

        assert any("Olá de A" in texto for texto in recebidas_b), recebidas_b
        assert any("Olá de B" in texto for texto in recebidas_a), recebidas_a

        chat_a.enviar_texto("Resposta de A")
        chat_b.enviar_texto("Resposta de B")
        resposta_a = ler_linha(conexao_b)
        resposta_b = ler_linha(conexao_a)
        assert resposta_a["texto"] == "Resposta de A", resposta_a
        assert resposta_b["texto"] == "Resposta de B", resposta_b
        print("OK: mensagens trocadas nos dois sentidos por TCP.")
    finally:
        for conexao in (conexao_a, conexao_b):
            if conexao:
                conexao.close()
        servidor_a.fechar()
        servidor_b.fechar()


if __name__ == "__main__":
    main()
