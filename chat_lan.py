#!/usr/bin/env python3
"""Chat LAN: conversa direta entre computadores da mesma rede local.

Cada participante executa este mesmo arquivo. O programa escuta mensagens na
sua própria porta e conecta-se diretamente ao IP informado pelo utilizador.
"""

import json
import queue
import socket
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

DEFAULT_PORT = 5000


class ChatLAN:
    def __init__(self, root):
        self.root = root
        self.root.title("Chat LAN — comunicação interna")
        self.root.geometry("700x520")
        self.root.minsize(620, 430)
        self.events = queue.Queue()
        self.connection = None
        self.running = True

        self.name = tk.StringVar(value="Aluno")
        self.peer_ip = tk.StringVar(value="192.168.1.10")
        self.port = tk.StringVar(value=str(DEFAULT_PORT))
        self.status = tk.StringVar(value="A iniciar...")
        self.message = tk.StringVar()

        self.build_ui()
        self.start_listener()
        self.root.after(100, self.process_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Chat LAN", font=("TkDefaultFont", 20, "bold")).pack(anchor="w")
        ttk.Label(main, text="Conversa direta entre computadores da mesma rede local").pack(anchor="w", pady=(0, 12))

        settings = ttk.LabelFrame(main, text="Dados da ligação", padding=10)
        settings.pack(fill="x")
        settings.columnconfigure(1, weight=1)
        settings.columnconfigure(3, weight=1)

        ttk.Label(settings, text="O seu nome:").grid(row=0, column=0, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(settings, textvariable=self.name, width=20).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(settings, text="IP do colega:").grid(row=0, column=2, sticky="w", padx=(16, 6), pady=4)
        ttk.Entry(settings, textvariable=self.peer_ip).grid(row=0, column=3, sticky="ew", pady=4)

        ttk.Label(settings, text="Porta:").grid(row=1, column=0, sticky="w", padx=(0, 6), pady=4)
        ttk.Entry(settings, textvariable=self.port, width=10).grid(row=1, column=1, sticky="w", pady=4)
        ttk.Button(settings, text="Ligar ao colega", command=self.connect_to_peer).grid(row=1, column=3, sticky="e", pady=4)

        self.chat = scrolledtext.ScrolledText(main, height=16, state="disabled", wrap="word", font=("TkDefaultFont", 11))
        self.chat.pack(fill="both", expand=True, pady=12)

        send_frame = ttk.Frame(main)
        send_frame.pack(fill="x")
        entry = ttk.Entry(send_frame, textvariable=self.message)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _event: self.send_message())
        ttk.Button(send_frame, text="Enviar", command=self.send_message).pack(side="right")
        ttk.Label(main, textvariable=self.status, foreground="#245b8a").pack(anchor="w", pady=(10, 0))

    def get_port(self):
        try:
            port = int(self.port.get())
            if not 1024 <= port <= 65535:
                raise ValueError
            return port
        except ValueError:
            messagebox.showerror("Porta inválida", "Escolha uma porta entre 1024 e 65535.")
            return None

    def start_listener(self):
        port = self.get_port()
        if port is None:
            return
        try:
            self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.listener.bind(("0.0.0.0", port))
            self.listener.listen(5)
            threading.Thread(target=self.accept_connections, daemon=True).start()
            self.write_system(f"A escutar na porta {port}. Informe o seu IP ao colega.")
            self.status.set(f"Pronto — porta local {port}")
        except OSError as error:
            self.status.set("Não foi possível abrir a porta")
            messagebox.showerror("Erro de rede", f"Não foi possível usar a porta {port}:\n{error}")

    def accept_connections(self):
        while self.running:
            try:
                connection, address = self.listener.accept()
                self.set_connection(connection)
                self.events.put(("system", f"Ligação recebida de {address[0]}:{address[1]}"))
                threading.Thread(target=self.receive_messages, args=(connection,), daemon=True).start()
            except OSError:
                break

    def connect_to_peer(self):
        port = self.get_port()
        if port is None:
            return
        ip = self.peer_ip.get().strip()
        if not ip:
            messagebox.showwarning("IP em falta", "Digite o IP do computador do colega.")
            return
        try:
            connection = socket.create_connection((ip, port), timeout=5)
            self.set_connection(connection)
            self.write_system(f"Ligado diretamente a {ip}:{port}.")
            threading.Thread(target=self.receive_messages, args=(connection,), daemon=True).start()
        except OSError as error:
            messagebox.showerror("Falha na ligação", f"Não foi possível ligar a {ip}:{port}.\n\n{error}")

    def set_connection(self, connection):
        if self.connection and self.connection is not connection:
            try:
                self.connection.close()
            except OSError:
                pass
        self.connection = connection

    def send_message(self):
        text = self.message.get().strip()
        if not text:
            return
        if not self.connection:
            messagebox.showwarning("Sem ligação", "Primeiro ligue-se ao IP do colega.")
            return
        packet = {"name": self.name.get().strip() or "Aluno", "text": text}
        try:
            self.connection.sendall((json.dumps(packet, ensure_ascii=False) + "\n").encode("utf-8"))
            self.write_chat(f"Você: {text}")
            self.message.set("")
        except OSError:
            self.write_system("A ligação foi encerrada.")
            self.connection = None

    def receive_messages(self, connection):
        buffer = b""
        try:
            while self.running:
                data = connection.recv(4096)
                if not data:
                    break
                buffer += data
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    packet = json.loads(line.decode("utf-8"))
                    self.events.put(("chat", f"{packet.get('name', 'Colega')}: {packet.get('text', '')}"))
        except (OSError, json.JSONDecodeError):
            pass
        finally:
            if self.connection is connection:
                self.connection = None
            self.events.put(("system", "O colega encerrou a ligação."))

    def process_events(self):
        try:
            while True:
                kind, text = self.events.get_nowait()
                if kind == "chat":
                    self.write_chat(text)
                else:
                    self.write_system(text)
        except queue.Empty:
            pass
        if self.running:
            self.root.after(100, self.process_events)

    def write_chat(self, text):
        self.chat.configure(state="normal")
        self.chat.insert("end", text + "\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def write_system(self, text):
        self.write_chat(f"[sistema] {text}")

    def close(self):
        self.running = False
        try:
            self.listener.close()
        except (AttributeError, OSError):
            pass
        if self.connection:
            self.connection.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    ChatLAN(root)
    root.mainloop()
