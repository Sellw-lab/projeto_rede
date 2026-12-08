"""Teste automático da lógica de rede do Chat LAN, sem abrir a janela.

Simula a interface gráfica e verifica que dois programas trocam mensagens
JSON por TCP na mesma máquina.
"""

import json
import socket
import sys
import types

PORT = 5055


class FakeWidget:
    def __init__(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


class FakeVar:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


class FakeRoot(FakeWidget):
    def __init__(self):
        self.callbacks = []

    def after(self, _delay, callback):
        self.callbacks.append(callback)

    def destroy(self):
        pass


def install_fake_tkinter():
    tkinter = types.ModuleType("tkinter")
    tkinter.StringVar = FakeVar
    tkinter.Tk = FakeRoot
    tkinter.messagebox = types.ModuleType("tkinter.messagebox")
    tkinter.messagebox.showerror = lambda *a, **k: None
    tkinter.messagebox.showwarning = lambda *a, **k: None

    ttk = types.ModuleType("tkinter.ttk")
    for name in ("Frame", "Label", "LabelFrame", "Entry", "Button"):
        setattr(ttk, name, FakeWidget)
    tkinter.ttk = ttk

    scrolledtext = types.ModuleType("tkinter.scrolledtext")
    scrolledtext.ScrolledText = FakeWidget
    tkinter.scrolledtext = scrolledtext

    sys.modules["tkinter"] = tkinter
    sys.modules["tkinter.ttk"] = ttk
    sys.modules["tkinter.messagebox"] = tkinter.messagebox
    sys.modules["tkinter.scrolledtext"] = scrolledtext


def main():
    install_fake_tkinter()
    import chat_lan

    root = FakeRoot()
    app = chat_lan.ChatLAN(root)
    app.port.set(str(PORT))
    app.name.set("Computador A")
    app.start_listener()

    shown = []
    app.write_chat = shown.append

    client = socket.create_connection(("127.0.0.1", PORT), timeout=5)
    client.sendall((json.dumps({"name": "Computador B", "text": "Olá da rede local"}) + "\n").encode())

    import time
    time.sleep(0.4)
    app.process_events()

    assert "Computador B: Olá da rede local" in shown, shown

    app.message.set("Resposta de A")
    app.send_message()
    data = client.makefile("r", encoding="utf-8").readline()
    packet = json.loads(data)
    assert packet["name"] == "Computador A", packet
    assert packet["text"] == "Resposta de A", packet

    client.close()
    app.close()
    print("OK: mensagens trocadas nos dois sentidos por TCP.")


if __name__ == "__main__":
    main()
