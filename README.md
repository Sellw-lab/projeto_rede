# Chat LAN local para Windows

Chat simples entre computadores ligados à mesma rede local. A aplicação é programada em Python e o modo principal é o CMD do Windows. Não há servidor central nem Internet.

## 1. Abrir no CMD do Windows

Abra o CMD dentro da pasta do projeto e execute:

```cmd
py Projeto --nome "Computador A" --porta 50000
```

O chat aparece no próprio CMD. No outro computador, execute:

```cmd
py Projeto --nome "Computador B" --porta 50000
```

A comunicação acontece no terminal. Escreva uma mensagem e pressione Enter.

## 2. Ligar os dois computadores

No computador B, descubra o IPv4 com:

```cmd
ipconfig
```

Use o endereço de **Adaptador Wi-Fi** ou **Adaptador Ethernet**. Ignore WSL, Docker, VirtualBox e VPN.

No CMD do computador A, dentro do chat, escreva:

```text
/conectar IP_DO_COMPUTADOR_B 50000
```

Exemplo:

```text
/conectar 192.168.1.25 50000
```

Os dois computadores devem estar na mesma rede Wi-Fi ou Ethernet. Quando o Firewall do Windows perguntar, permita o Python na rede privada.

Comandos do chat:

```text
/conectar IP [PORTA]   liga ao colega
/pares                 mostra ligações ativas
/sair                  encerra o programa
```

## 3. Executar pelo IDLE

O IDLE também pode executar o programa no seu shell:

1. Abra o **IDLE (Python)**.
2. Escolha **File → Open**.
3. Abra o ficheiro `Projeto`.
4. Pressione **F5** ou escolha **Run → Run Module**.
5. Use o shell do IDLE como um CMD e escreva as mensagens.

Para abrir a interface gráfica opcional, execute no CMD:

```cmd
py Projeto --gui
```

A aplicação principal, porém, é a versão no CMD.

## 4. Elementos técnicos

O computador executa o Python. O switch ou ponto de acesso liga as máquinas. O IP identifica o computador, por exemplo `192.168.1.25`. A porta identifica o programa, por exemplo `50000`.

O IP encaminha os pacotes na rede local. O TCP mantém a ligação e entrega os dados na ordem. O JSON organiza o remetente, a hora, o texto e um id único.

Cada computador escuta a sua porta e também pode ligar-se ao IP de outro. Todos executam o mesmo programa: não existe servidor central. Ao receber uma mensagem, o chat valida-a, mostra-a e retransmite-a aos outros pares. O id evita repetições.

## 5. Teste no mesmo computador

Para experimentar num único computador, abra dois CMDs. Execute numa janela:

```cmd
py Projeto --nome A --porta 50000
```

Na outra:

```cmd
py Projeto --nome B --porta 50001
```

No chat A, use:

```text
/conectar 127.0.0.1 50001
```

O endereço `127.0.0.1` significa “este computador”.

## Limites

Não há login, criptografia nem histórico. Use a aplicação em redes internas de confiança. Ela foi feita para comunicação local simples e para aprendizagem de redes.
