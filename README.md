# Chat LAN ponto a ponto

Aplicação didática de mensagens entre computadores ligados à mesma rede local. Cada participante executa o mesmo programa, abre uma porta TCP e conecta-se diretamente ao IP de outro participante.

## O que a aplicação demonstra

- comunicação direta entre pares (P2P);
- uso de endereço IP e porta TCP;
- troca de mensagens em JSON;
- funcionamento sem servidor central;
- funcionamento sem Internet e sem bibliotecas externas.

Cada computador atua ao mesmo tempo como receptor e emissor. O ponto de acesso ou switch apenas encaminha os pacotes dentro da rede local.

```text
Computador A                         Computador B
Chat LAN                              Chat LAN
IP 192.168.1.10:50000                 IP 192.168.1.11:50000
       \________ ligação TCP direta ________/
```

## Requisitos

- Python 3.9 ou superior;
- dois ou mais computadores na mesma rede Wi-Fi ou Ethernet;
- firewall a permitir a porta TCP escolhida na rede privada.

Não é preciso criar conta, instalar dependências, usar base de dados ou manter um servidor separado.

## Como executar

Em cada computador, abra um terminal na pasta do projeto:

```bash
python3 Projeto --nome "Computador A" --porta 50000
```

No Windows, use `python Projeto ...` se necessário.

1. Descubra o IP local de cada computador. No Windows use `ipconfig`; no Linux use `ip addr`.
2. Inicie o programa em cada máquina. Use a mesma porta, por exemplo `50000`.
3. Num dos terminais, ligue-se ao colega:

```text
/conectar 192.168.1.11 50000
```

4. Escreva uma mensagem e pressione Enter.
5. Use `/pares` para ver as ligações ativas e `/sair` para encerrar.

Para testar na mesma máquina, abra dois terminais e use `127.0.0.1` com portas diferentes, por exemplo `50000` e `50001`.

## Como funciona

1. Ao iniciar, o programa escuta em `0.0.0.0:PORTA`, aceitando conexões nas interfaces de rede do computador.
2. O comando `/conectar` cria uma ligação TCP direta ao IP informado.
3. Cada mensagem é um objeto JSON terminado por uma quebra de linha.
4. O TCP entrega os bytes na ordem e mantém a ligação entre os dois computadores.
5. Cada mensagem recebe um UUID. O programa memoriza esses IDs para não repetir mensagens quando existem vários caminhos entre os pares.

A topologia é descentralizada. Não há um computador obrigatório a guardar ou encaminhar todas as mensagens.

## Segurança e limites

Este projeto foi feito para aprendizagem e para uma rede interna confiável. Não tem login, criptografia, histórico persistente, anexos ou autenticação de participantes. Qualquer pessoa com acesso à rede e à porta pode tentar ligar-se.

Para uso real numa empresa, seria necessário adicionar autenticação, TLS, controlo de permissões, registo de auditoria e políticas de firewall.

## Teste automático

O teste cria duas instâncias do chat na mesma máquina e confirma a troca de mensagens nos dois sentidos:

```bash
python3 teste_rede.py
```

Saída esperada:

```text
OK: mensagens trocadas nos dois sentidos por TCP.
```

## Roteiro para apresentação

1. Abrir dois terminais e iniciar uma instância em cada computador.
2. Mostrar os IPs e explicar a diferença entre IP e porta.
3. Executar `/conectar IP PORTA` num dos terminais.
4. Enviar uma mensagem e mostrar a chegada ao outro terminal.
5. Explicar que cada instância recebe e envia, por isso não existe servidor central.
6. Relacionar o exemplo com empresas, setores, laboratórios, salas de aula e ambientes sem Internet.
7. Encerrar com a limitação: a solução é simples e didática, não um sistema corporativo completo.
