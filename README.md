# Chat LAN ponto a ponto

Chat simples entre computadores ligados à mesma rede local. Cada pessoa executa o mesmo programa e liga-se ao IP do colega. Não há servidor, conta nem Internet.

## Requisitos

- Python 3.9 ou superior;
- dois computadores na mesma rede Wi-Fi ou Ethernet;
- firewall a permitir a porta escolhida.

## Como usar

Em cada computador, na pasta do projeto:

```bash
python3 Projeto --nome "Computador A" --porta 50000
```

No Windows, use `python Projeto --nome "Computador A" --porta 50000`.

Para ligar ao colega:

```text
/conectar 192.168.1.11 50000
```

Depois basta escrever e pressionar Enter. Comandos: `/conectar IP [PORTA]`, `/pares` e `/sair`.

Para testar num só computador, abra dois terminais com as portas `50000` e `50001` e ligue um ao outro por `127.0.0.1`.

## Elementos de rede

O computador executa o programa e tem um IP. O switch ou ponto de acesso liga as máquinas. O IP identifica a máquina (`192.168.1.10`). A porta identifica o programa (`50000`).

## Protocolos

O IP encaminha os pacotes na rede local. O TCP abre a ligação, garante a ordem e recupera o que se perde. O JSON dá forma à mensagem, com remetente, hora, texto e um id único.

```json
{"tipo":"chat","id":"9f2c","remetente":"Ana","horario":"20:41:03","texto":"Olá"}
```

## Arquitetura

Todos os programas são iguais: cada um escuta numa porta e pode ligar-se a outro. Não existe servidor central. Com três pessoas, uma mensagem chega a todos porque cada par a retransmite.

```text
Ana  -----  Bruno
  \         /
   \       /
     Carla
```

## Lógica

1. O programa abre uma porta e espera ligações.
2. Cada ligação recebida é lida numa thread própria.
3. Os dados são juntados até aparecer uma quebra de linha, que marca o fim da mensagem.
4. A mensagem é validada, mostrada e retransmitida aos outros pares, exceto a quem a enviou.
5. O id único evita que a mesma mensagem apareça duas vezes.

## Limites

Não há login, criptografia nem histórico guardado. Qualquer pessoa na mesma rede pode tentar ligar-se. O projeto é didático e serve para redes internas de confiança.
