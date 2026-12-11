# Projeto Final — Aplicações de Grafos

**Estruturas de Dados I — Prof. Dr. Otávio Calaça Xavier**

**Tema escolhido:** Tema 5 — Rede de colaboração entre equipes

## Sumário

1. [Integrantes e contribuições](#integrantes-e-contribuições)
2. [Como executar](#como-executar)
3. [Organização do código](#organização-do-código)
4. [Modelagem](#modelagem)
5. [Regra aplicada](#regra-aplicada)
6. [Como funcionam as buscas](#como-funcionam-as-buscas)
7. [Resultados dos cenários](#resultados-dos-cenários)

## Integrantes e contribuições

Dividimos o trabalho para que cada um ficasse com uma parte do código, uma parte do README e uma parte dos testes. No final, revisamos o código todos juntos antes de entregar.

| Integrante | Código | README | Testes |
|---|---|---|---|
| Fernanda | TAD `Grafo` e a função `criar_rede()` (escolha das equipes e dos contatos) | Seção "Modelagem" | Consulta de vizinhos e lista de adjacência |
| Ítalo | Classes `Pilha` e `Fila` e a função `dfs()` adaptada à regra | Seção "Como funcionam as buscas" (parte da DFS) | DFS a partir de Suporte e da equipe isolada (Ouvidoria) |
| André | Regra do tema (classe `RedeEquipes`, equipes indisponíveis, vizinhos disponíveis) e o menu | Seções "Como executar" e "Regra aplicada" | Identificador inexistente e origem/destino indisponíveis |
| Vitor Hugo | Função `bfs()` adaptada e `menor_rota()` (reconstrução do caminho e contagem de contatos) | Seção "Resultados dos cenários" | Cenários 1, 2 e 3 |

## Como executar

É preciso ter o Python 3 instalado. Na pasta do projeto, rode:

```
python colaboracao_equipes.py
```

(Em Linux/Mac pode ser `python3 colaboracao_equipes.py`.)

Os dados iniciais já estão dentro do código, então o programa começa com a rede pronta. O menu tem as opções:

```
1 - Sobre o programa
2 - Listar equipes e situacao
3 - Consultar contatos disponiveis de uma equipe
4 - Ver alcance de uma equipe
5 - Encontrar a menor cadeia de contatos
6 - Tornar equipe indisponivel
7 - Tornar equipe disponivel
8 - Mostrar todos os contatos da rede
0 - Sair
```

A opção 4 usa a **DFS** e a opção 5 usa a **BFS**. A opção 8 mostra a lista de adjacência completa da rede.

### Usando o menu

- **Escolha de equipe:** sempre que uma opção pede uma equipe, o programa mostra antes a lista numerada das equipes (as indisponíveis aparecem com `*`). Dá para responder com o **número** da lista ou com o **nome** da equipe. O nome pode ser digitado com maiúsculas ou minúsculas (`suporte` funciona igual a `Suporte`) e está sem acento para facilitar a digitação (ex.: `Juridico`). Nas opções 6 e 7, a lista mostra só as equipes que podem mudar de situação.
- **Pausa:** depois de cada resultado, o programa pede para pressionar Enter antes de voltar ao menu.
- **Ajuda (`?`):** em qualquer opção (de 2 a 8), digitar `?` mostra uma explicação curta do que aquela opção faz. Depois de ler, basta pressionar Enter para voltar à mesma tela e continuar de onde parou. A explicação é opcional e só aparece quando é pedida.
- **Sem arquivo:** o programa não salva nada em arquivo. Toda vez que é aberto, a rede volta à configuração inicial, com todas as equipes disponíveis.

## Organização do código

Todo o projeto está em um único arquivo, `colaboracao_equipes.py`, organizado nesta ordem:

| Parte | O que contém |
|---|---|
| Estruturas auxiliares | `No`, `Pilha` e `Fila` (encadeadas) |
| TAD | `Grafo` (lista de adjacência) |
| Regra do tema | `RedeEquipes` (equipes indisponíveis e vizinhos disponíveis) |
| Buscas | `dfs()`, `bfs()` e `menor_rota()` |
| Dados iniciais | `criar_rede()` |
| Interface | funções de tela, opções do menu e `main()` |

## Modelagem

- **Vértices:** equipes da empresa (11 no total): Suporte, Infraestrutura, Desenvolvimento, Design, Marketing, Vendas, Diretoria, Financeiro, RH, Juridico e Ouvidoria.
- **Arestas:** contato direto entre duas equipes. O grafo é **não direcionado** (se A fala com B, B fala com A) e **sem pesos**.
- **Representação:** **lista de adjacência**, usando um dicionário em que cada equipe aponta para a lista dos seus contatos, igual ao TAD Grafo do material de estudo.
- **Equipe isolada:** a Ouvidoria foi deixada sem nenhum contato de propósito, para mostrar uma equipe que a busca não alcança.

Ao cadastrar um contato, a equipe é adicionada na lista da outra nos dois sentidos, e é isso que deixa o grafo não direcionado:

```python
def adicionar_aresta(self, a, b):
    if not self.tem_vertice(a) or not self.tem_vertice(b):
        return False
    if a == b or b in self._adj[a]:
        return False
    self._adj[a].append(b)
    self._adj[b].append(a)
    return True
```

Contatos cadastrados (12 arestas):

```
Suporte - Infraestrutura          Financeiro - RH
Suporte - Desenvolvimento         RH - Diretoria
Infraestrutura - Desenvolvimento  Desenvolvimento - Design
Infraestrutura - Financeiro       Design - Marketing
Financeiro - Juridico             Marketing - Juridico
Marketing - Vendas                Vendas - Diretoria
```

## Regra aplicada

Qualquer equipe pode ser tornada **indisponível** (opção 6) e depois voltar a ficar disponível (opção 7). As equipes indisponíveis ficam guardadas num conjunto (`set`) dentro da classe `RedeEquipes`. A marcação não apaga nenhuma aresta do grafo; o que muda é que:

- a consulta de vizinhos mostra só os contatos **disponíveis**;
- a DFS e a BFS **pulam** equipes indisponíveis, então nenhum caminho passa por elas;
- se a origem ou o destino escolhido estiver indisponível, o programa avisa e não faz a busca.

O filtro fica todo num método só, que a consulta de vizinhos, a DFS e a BFS usam no lugar de `grafo.vizinhos()`:

```python
def vizinhos_disponiveis(self, equipe):
    resultado = []
    for vizinho in self.grafo.vizinhos(equipe):
        if self.esta_disponivel(vizinho):
            resultado.append(vizinho)
    return resultado
```

## Como funcionam as buscas

### DFS (opção 4)

Usa uma pilha. Começa pela origem e vai empilhando os vizinhos disponíveis ainda não visitados. Um vértice pode ser empilhado mais de uma vez, mas o dicionário `visitados` garante que ele é processado uma única vez. O resultado é a lista das equipes alcançáveis a partir da origem.

```python
while not pilha.esta_vazia():
    atual = pilha.desempilhar()
    if atual not in visitados:
        visitados[atual] = True
        ordem.append(atual)
        for vizinho in rede.vizinhos_disponiveis(atual):
            if vizinho not in visitados:
                pilha.empilhar(vizinho)
```

### BFS (opção 5)

Usa uma fila e explora a rede em camadas. O dicionário `anterior` guarda de qual equipe cada uma foi descoberta. Para montar a cadeia, a função `menor_rota` sai do destino e vai seguindo os predecessores até a origem, depois inverte a lista. O número de contatos é o número de equipes da cadeia menos 1.

Na `bfs()`, cada equipe nova é registrada em `anterior` no momento em que entra na fila:

```python
while not fila.esta_vazia():
    atual = fila.desenfileirar()
    for vizinho in rede.vizinhos_disponiveis(atual):
        if vizinho not in anterior:
            anterior[vizinho] = atual
            fila.enfileirar(vizinho)
```

Na `menor_rota()`, o caminho é reconstruído de trás para frente (a origem tem `anterior` igual a `None`, e é aí que o laço para):

```python
rota = []
atual = destino
while atual is not None:
    rota.append(atual)
    atual = anterior[atual]
rota.reverse()
```

## Resultados dos cenários

Em todos os cenários usamos o mesmo par: **origem = Suporte** e **destino = Juridico**.

| Cenário | Equipes indisponíveis | Menor cadeia | Contatos |
|---|---|---|---|
| 1. Configuração inicial | nenhuma | Suporte → Infraestrutura → Financeiro → Juridico | 3 |
| 2. Mudança com alternativa | Financeiro | Suporte → Desenvolvimento → Design → Marketing → Juridico | 4 |
| 3. Mudança sem alternativa | Financeiro e Marketing | não existe | — |

### 1. Configuração inicial

Entrada: opção 5, origem `Suporte`, destino `Juridico` (nenhuma equipe indisponível).

```
Menor cadeia: Suporte -> Infraestrutura -> Financeiro -> Juridico
Numero de contatos: 3
```

### 2. Mudança com alternativa

Entrada: opção 6, equipe `Financeiro`. Depois opção 5, origem `Suporte`, destino `Juridico`.

```
Financeiro marcada como indisponivel.
Menor cadeia: Suporte -> Desenvolvimento -> Design -> Marketing -> Juridico
Numero de contatos: 4
```

Com o Financeiro fora, o caminho inicial deixa de valer e a busca encontra outro caminho, agora com 4 contatos.

### 3. Mudança sem alternativa

Entrada (mantendo o Financeiro indisponível): opção 6, equipe `Marketing`. Depois opção 5, origem `Suporte`, destino `Juridico`.

```
Marketing marcada como indisponivel.
Nao existe cadeia de contatos entre Suporte e Juridico passando so por equipes disponiveis.
```

O Juridico só tem contato com Financeiro e Marketing, e os dois estão indisponíveis, então ele fica inalcançável.

### DFS

Configuração inicial, opção 4, origem `Suporte`:

```
Ordem de visita a partir de Suporte: Suporte -> Desenvolvimento -> Design -> Marketing -> Vendas -> Diretoria -> RH -> Financeiro -> Juridico -> Infraestrutura
Equipes alcancaveis (10): Suporte, Desenvolvimento, Design, Marketing, Vendas, Diretoria, RH, Financeiro, Juridico, Infraestrutura
```

A Ouvidoria não aparece porque não tem contatos. Fazendo a DFS a partir dela, só ela mesma é alcançada.

Com Financeiro e Marketing indisponíveis (depois do cenário 3), a mesma consulta fica:

```
Ordem de visita a partir de Suporte: Suporte -> Desenvolvimento -> Design -> Infraestrutura
Equipes alcancaveis (4): Suporte, Desenvolvimento, Design, Infraestrutura
```

### Casos especiais

Equipe que não existe (opção 3 ou 5 com `Tesouraria`):

```
Equipe 'Tesouraria' nao existe na rede.
```

Destino indisponível (opção 5, origem `Suporte`, destino `Financeiro`, com o Financeiro indisponível):

```
Financeiro esta indisponivel, nao da para chegar ate ela.
```

Opção que não existe no menu:

```
Opcao invalida. Escolha um numero do menu.
```
