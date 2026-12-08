# Chat LAN

Aplicação simples de comunicação interna entre duas ou três máquinas ligadas à mesma rede local. Cada participante executa o mesmo programa, informa o IP do colega e conversa diretamente por TCP.

## Requisitos

- Python 3.9 ou superior.
- Dois ou três computadores na mesma rede Wi-Fi ou Ethernet.
- Firewall permitindo a porta TCP escolhida na rede privada.
- Tkinter, normalmente incluído na instalação do Python.

Não é necessário instalar bibliotecas externas, criar uma conta ou usar um servidor.

## Como executar

Em cada computador, abra um terminal na pasta do projeto e execute:

```bash
python3 chat_lan.py
```

No Windows, pode ser necessário usar `python chat_lan.py`.

1. Veja o IP local de cada computador.
2. Em Windows, use `ipconfig`.
3. Em Linux, use `ip addr`.
4. Em macOS, use `ifconfig`.
5. Execute o programa nas duas ou três máquinas.
6. Escolha a mesma porta em todos os computadores, por exemplo `5000`.
7. No campo **IP do colega**, digite o IP do outro computador.
8. Clique em **Ligar ao colega**.
9. Escreva a mensagem e pressione **Enviar**.

Para testar com três pessoas, cada participante pode ligar-se a um dos colegas. O objetivo deste projeto é demonstrar a comunicação direta, por isso cada conversa usa uma ligação TCP entre dois computadores.

## Como a aplicação funciona

Cada instância tem duas funções:

- abre uma porta TCP para receber uma conexão;
- inicia uma conexão TCP para o IP digitado pelo utilizador.

As mensagens são objetos JSON enviados por TCP. Cada mensagem termina com uma quebra de linha, o que permite ao programa saber onde uma mensagem termina.

```text
Computador A                         Computador B
Chat LAN                             Chat LAN
porta 5000                           porta 5000
     |                                      |
     +-------- TCP direto na LAN ----------+
```

O switch ou ponto de acesso encaminha os pacotes. O protocolo IP identifica os computadores. O TCP entrega os dados na ordem e retransmite pacotes perdidos. O JSON organiza o nome do remetente e o texto.

## Limitação intencional

Esta é uma aplicação didática para uma LAN confiável. Ela não possui login, criptografia, histórico ou servidor central. As mensagens não saem da rede local, mas qualquer pessoa com acesso à mesma rede e à porta poderá tentar conectar-se.

## Teste automático

O ficheiro `teste_rede.py` simula a janela e confirma que duas instâncias trocam mensagens nos dois sentidos. Não precisa de abrir janelas nem de uma segunda máquina:

```bash
python3 teste_rede.py
```

O resultado esperado é `OK: mensagens trocadas nos dois sentidos por TCP.`

## Roteiro para a apresentação

1. Mostrar as duas janelas abertas e o campo do IP.
2. Explicar que cada programa escuta numa porta e liga-se ao IP do colega.
3. Enviar uma mensagem e mostrar a chegada ao outro ecrã.
4. Abrir o diagrama e apontar os três elementos: computadores, IP e porta.
5. Fechar com a frase: a mensagem vai de uma máquina para a outra sem servidor.

## Apresentação

A apresentação explica o problema, a arquitetura, os protocolos, o funcionamento e a demonstração prática.
