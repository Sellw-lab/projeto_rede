# Chat LAN ponto a ponto

Aplicação de mensagens entre computadores ligados à mesma rede local. Cada participante executa o mesmo programa, abre uma porta TCP e liga-se diretamente ao IP de outro participante. Não existe servidor central, conta, base de dados nem ligação à Internet.

Foi feita para demonstrar, em sala de aula, como dois programas conversam através de uma rede: endereço IP, porta, TCP e um formato de mensagem simples.

## Requisitos

- Python 3.9 ou superior, sem bibliotecas externas;
- dois ou mais computadores na mesma rede Wi-Fi ou Ethernet;
- firewall a permitir a porta TCP escolhida na rede privada.

## Como executar

Em cada computador, na pasta do projeto:

```bash
python3 Projeto --nome "Computador A" --porta 50000
```

No Windows, use `python Projeto --nome "Computador A" --porta 50000`.

Num dos terminais, ligue-se ao colega:

```text
/conectar 192.168.1.11 50000
```

Depois basta escrever e pressionar Enter. Comandos disponíveis: `/conectar IP [PORTA]`, `/pares` e `/sair`.

Para experimentar no mesmo computador, abra dois terminais com portas diferentes, por exemplo `50000` e `50001`, e use `127.0.0.1` como IP.

## Elementos de rede envolvidos

Um chat entre duas máquinas usa quatro elementos. Nenhum deles exige Internet.

| Elemento | Função no projeto |
| --- | --- |
| Computador | Executa o programa, tem um endereço IP e uma porta aberta. |
| Switch ou ponto de acesso | Liga os equipamentos e encaminha os quadros dentro da rede local. |
| Endereço IP | Identifica a máquina, por exemplo `192.168.1.10`. É o que se escreve no `/conectar`. |
| Porta TCP | Identifica o programa dentro da máquina, por exemplo `50000`. |

O router doméstico ou da empresa costuma juntar router, switch e ponto de acesso no mesmo equipamento. Neste projeto ele só é necessário para ligar fisicamente as máquinas e atribuir endereços IP por DHCP. As mensagens não passam por nenhum serviço na Internet.

## Protocolos de comunicação utilizados

- **IP** — endereça e encaminha os pacotes entre as máquinas da rede local.
- **TCP** — abre a ligação entre os dois programas, garante a ordem dos dados e recupera pacotes perdidos. A ligação é persistente: fica aberta enquanto o chat estiver a correr.
- **JSON** — dá forma ao conteúdo da mensagem, com campos identificáveis em vez de texto solto.
- **UTF-8 com quebra de linha** — codifica o texto e marca o fim de cada mensagem, para que o recetor saiba onde uma termina e a seguinte começa.

Não é usado HTTP, DNS, TLS nem qualquer serviço externo. O programa fala TCP diretamente na porta escolhida. O UDP foi descartado porque pode perder ou desordenar mensagens, o que numa conversa escrita se nota logo.

Cada mensagem é um objeto JSON numa linha:

```json
{"tipo":"chat","id":"9f2c...","remetente":"Computador A","horario":"20:41:03","texto":"Olá"}
```

O campo `id` é único por mensagem. É o que impede que a mesma mensagem apareça duas vezes quando existem vários caminhos entre os participantes.

## Arquitetura da solução

A arquitetura é ponto a ponto, também chamada P2P: todos os programas são iguais e cada um é ao mesmo tempo cliente e servidor.

```text
Computador A                         Computador B
IP 192.168.1.10:50000                IP 192.168.1.11:50000
       \________ ligação TCP direta ________/
```

Cada instância tem duas funções permanentes:

1. escuta na porta indicada, à espera de ligações de outros participantes;
2. pode iniciar ligações ao IP de outro participante com `/conectar`.

Com três participantes, as ligações formam uma malha. Uma mensagem enviada por A é entregue a B e C, mesmo que A não tenha ligação direta a C, porque cada par retransmite o que recebe.

```text
        Ana
       /   \
   Bruno --- Carla
```

Não há um nó obrigatório. Se um participante sair, os restantes continuam a falar entre si.

## Lógica de funcionamento

O programa tem três partes: a escuta, a receção e o envio.

**Escuta.** Ao arrancar, é criado um servidor TCP ligado a `0.0.0.0:PORTA`, ou seja, a todas as interfaces de rede do computador. Cada ligação recebida é tratada numa thread própria, para que uma conversa lenta não bloqueie as outras.

**Receção.** Os bytes chegam em blocos, que podem não coincidir com mensagens completas. O programa acumula os dados num buffer e só processa quando encontra uma quebra de linha. Cada linha é descodificada de UTF-8 e convertida de JSON. Se a linha estiver corrompida, é ignorada sem derrubar a ligação.

**Validação.** Antes de aceitar uma mensagem, o programa confirma o tipo, os campos obrigatórios, o tamanho máximo de 64 KB e se o `id` já foi visto. A lista de IDs memorizados tem um limite de 10 000 entradas, para o programa não crescer sem controlo.

**Envio e retransmissão.** Ao enviar, é criado um `id` novo, a mensagem é mostrada no ecrã local e enviada a todos os pares ligados. Ao receber, a mensagem é mostrada e retransmitida a todos os pares exceto aquele de onde veio. É esta regra que faz a mensagem circular pela malha sem entrar em ciclo.

**Encerramento.** Ao sair com `/sair`, as ligações são fechadas e o servidor é encerrado. Um par que se desliga é removido da lista sem interromper os restantes.

## Demonstração em sala de aula

Existem três formas de demonstrar, por ordem de impacto.

**Com dois computadores.** É a demonstração principal. Mostra o IP real de cada máquina, a porta e a mensagem a chegar ao outro ecrã.

1. Executar `python3 verificar_rede.py` em cada computador para confirmar o IP e se a porta está livre.
2. Arrancar o chat nos dois, com a mesma porta.
3. No computador A: `/conectar IP_DO_B 50000`.
4. Escrever uma mensagem e mostrá-la no ecrã de B.
5. Responder em B e mostrar a chegada em A.
6. Fechar a rede Wi-Fi ou desligar o cabo de Internet e repetir o passo 4: continua a funcionar.

**Com um só computador.** Use `python3 demo_sala.py`. O programa cria três participantes na mesma máquina, ligados em triângulo, e mostra os três ecrãs. É a melhor forma de explicar a arquitetura e a retransmissão sem depender da rede da escola.

**Com dois terminais.** Abra dois terminais na mesma pasta, com as portas `50000` e `50001`, e ligue um ao outro por `127.0.0.1`. Serve para mostrar que o IP é apenas um endereço: `127.0.0.1` significa "este computador".

Durante a demonstração, três frases ajudam a fixar a ideia: o IP encontra a máquina, a porta encontra o programa, o TCP entrega os dados por ordem.

## Verificação antes da aula

```bash
python3 verificar_rede.py --porta 50000
python3 verificar_rede.py --porta 50000 --colega 192.168.1.11
```

O primeiro comando mostra o IP local e se a porta está livre. O segundo confirma se o chat do colega está acessível. Se a ligação falhar, o mais comum é o programa não estar a correr no outro lado ou o firewall bloquear a porta.

## Teste automático

```bash
python3 teste_rede.py
```

O teste cria duas instâncias, liga-as por TCP e confirma a troca de mensagens nos dois sentidos. Saída esperada: `OK: mensagens trocadas nos dois sentidos por TCP.`

## Segurança e limites

O projeto foi feito para aprendizagem e para redes internas de confiança. Não tem autenticação, criptografia, histórico guardado, envio de ficheiros nem controlo de quem entra. Qualquer pessoa com acesso à rede e à porta pode tentar ligar-se.

Para uso real numa empresa seria necessário acrescentar autenticação de utilizadores, TLS, permissões por setor, registo de auditoria e regras de firewall. Estes limites são assumidos de propósito: mantêm o código pequeno e legível, que é o objetivo didático.
