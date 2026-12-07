# Projeto final - Estruturas de Dados I
# Tema 5 - Rede de colaboracao entre equipes
#
# Vertices: equipes da empresa.
# Arestas: contato direto entre duas equipes (mao dupla, sem pesos).
# Regra: equipes podem ser marcadas como indisponiveis; as buscas
# passam somente por equipes disponiveis.


# ---------------------------------------------------------------
# Pilha e fila (nos encadeados), como no apendice do material
# ---------------------------------------------------------------

class No:
    def __init__(self, valor, proximo=None):
        self.valor = valor
        self.proximo = proximo


class Pilha:
    def __init__(self):
        self.topo = None

    def esta_vazia(self):
        return self.topo is None

    def empilhar(self, valor):
        self.topo = No(valor, self.topo)

    def desempilhar(self):
        if self.esta_vazia():
            raise IndexError("Pilha vazia")
        valor = self.topo.valor
        self.topo = self.topo.proximo
        return valor


class Fila:
    def __init__(self):
        self.inicio = None
        self.fim = None

    def esta_vazia(self):
        return self.inicio is None

    def enfileirar(self, valor):
        novo = No(valor)
        if self.esta_vazia():
            self.inicio = novo
        else:
            self.fim.proximo = novo
        self.fim = novo

    def desenfileirar(self):
        if self.esta_vazia():
            raise IndexError("Fila vazia")
        valor = self.inicio.valor
        self.inicio = self.inicio.proximo
        if self.inicio is None:
            self.fim = None
        return valor


# ---------------------------------------------------------------
# TAD Grafo (lista de adjacencia, nao direcionado)
# ---------------------------------------------------------------

class Grafo:
    def __init__(self):
        self._adj = {}

    def tem_vertice(self, vertice):
        return vertice in self._adj

    def adicionar_vertice(self, vertice):
        if self.tem_vertice(vertice):
            return False
        self._adj[vertice] = []
        return True

    def adicionar_aresta(self, a, b):
        if not self.tem_vertice(a) or not self.tem_vertice(b):
            return False
        if a == b or b in self._adj[a]:
            return False
        self._adj[a].append(b)
        self._adj[b].append(a)
        return True

    def remover_aresta(self, a, b):
        if not self.tem_vertice(a) or not self.tem_vertice(b):
            return False
        if b not in self._adj[a]:
            return False
        self._adj[a].remove(b)
        self._adj[b].remove(a)
        return True

    def vizinhos(self, vertice):
        return list(self._adj[vertice])

    def vertices(self):
        return list(self._adj)


# ---------------------------------------------------------------
# Regra do tema: equipes disponiveis / indisponiveis
# ---------------------------------------------------------------

class RedeEquipes:
    def __init__(self, grafo):
        self.grafo = grafo
        self.indisponiveis = set()

    def buscar_nome(self, texto):
        # Aceita o nome sem diferenciar maiusculas de minusculas.
        # Devolve o nome como esta cadastrado ou None se nao existir.
        texto = texto.strip().lower()
        for equipe in self.grafo.vertices():
            if equipe.lower() == texto:
                return equipe
        return None

    def esta_disponivel(self, equipe):
        return equipe not in self.indisponiveis

    def marcar_indisponivel(self, equipe):
        if equipe in self.indisponiveis:
            return False
        self.indisponiveis.add(equipe)
        return True

    def marcar_disponivel(self, equipe):
        if equipe not in self.indisponiveis:
            return False
        self.indisponiveis.remove(equipe)
        return True

    def vizinhos_disponiveis(self, equipe):
        resultado = []
        for vizinho in self.grafo.vizinhos(equipe):
            if self.esta_disponivel(vizinho):
                resultado.append(vizinho)
        return resultado


# ---------------------------------------------------------------
# Buscas (adaptadas do material para pular equipes indisponiveis)
# ---------------------------------------------------------------

def dfs(rede, origem):
    if not rede.grafo.tem_vertice(origem) or not rede.esta_disponivel(origem):
        return []
    pilha = Pilha()
    pilha.empilhar(origem)
    visitados = {}
    ordem = []
    while not pilha.esta_vazia():
        atual = pilha.desempilhar()
        if atual not in visitados:
            visitados[atual] = True
            ordem.append(atual)
            for vizinho in rede.vizinhos_disponiveis(atual):
                if vizinho not in visitados:
                    pilha.empilhar(vizinho)
    return ordem


def bfs(rede, origem):
    if not rede.grafo.tem_vertice(origem) or not rede.esta_disponivel(origem):
        return {}
    fila = Fila()
    fila.enfileirar(origem)
    anterior = {origem: None}
    while not fila.esta_vazia():
        atual = fila.desenfileirar()
        for vizinho in rede.vizinhos_disponiveis(atual):
            if vizinho not in anterior:
                anterior[vizinho] = atual
                fila.enfileirar(vizinho)
    return anterior


def menor_rota(rede, origem, destino):
    anterior = bfs(rede, origem)
    if destino not in anterior:
        return None

    rota = []
    atual = destino
    while atual is not None:
        rota.append(atual)
        atual = anterior[atual]
    rota.reverse()
    return rota


# ---------------------------------------------------------------
# Dados iniciais
# ---------------------------------------------------------------

def criar_rede():
    grafo = Grafo()
    equipes = [
        "Suporte", "Infraestrutura", "Desenvolvimento", "Design",
        "Marketing", "Vendas", "Diretoria", "Financeiro", "RH",
        "Juridico", "Ouvidoria",
    ]
    for equipe in equipes:
        grafo.adicionar_vertice(equipe)

    contatos = [
        ("Suporte", "Infraestrutura"),
        ("Suporte", "Desenvolvimento"),
        ("Infraestrutura", "Desenvolvimento"),
        ("Infraestrutura", "Financeiro"),
        ("Financeiro", "Juridico"),
        ("Financeiro", "RH"),
        ("RH", "Diretoria"),
        ("Desenvolvimento", "Design"),
        ("Design", "Marketing"),
        ("Marketing", "Juridico"),
        ("Marketing", "Vendas"),
        ("Vendas", "Diretoria"),
    ]
    for a, b in contatos:
        grafo.adicionar_aresta(a, b)

    # Ouvidoria fica sem contatos de proposito (equipe isolada).
    return RedeEquipes(grafo)


# ---------------------------------------------------------------
# Menu
# ---------------------------------------------------------------

LINHA = "=" * 56
SABER_MAIS = "?"  # comando para ver a explicacao da tela atual

TITULOS = {
    "2": "Equipes e situacao",
    "3": "Contatos disponiveis de uma equipe",
    "4": "Alcance de uma equipe",
    "5": "Menor cadeia de contatos",
    "6": "Tornar equipe indisponivel",
    "7": "Tornar equipe disponivel",
    "8": "Todos os contatos cadastrados na rede",
}

TEXTOS_SOBRE = {
    "2": [
        "Mostra todas as equipes cadastradas e a situacao de cada uma",
        "no momento: disponivel ou indisponivel. As indisponiveis ficam",
        "de fora das consultas e das buscas.",
    ],
    "3": [
        "Mostra com quem a equipe escolhida tem contato direto.",
        "Aparecem apenas os contatos disponiveis no momento.",
    ],
    "4": [
        "Mostra ate onde a equipe escolhida consegue chegar, seja por",
        "contato direto, seja passando por outros setores disponiveis.",
        "Quem nao aparece no resultado esta fora do alcance dela.",
    ],
    "5": [
        "Encontra a rota com o menor numero de repasses entre a origem",
        "e o destino, passando apenas por setores disponiveis. O",
        "resultado mostra a sequencia completa e quantos contatos foram",
        "necessarios. Se houver mais de uma rota do mesmo tamanho,",
        "qualquer uma delas e valida.",
    ],
    "6": [
        "Retira uma equipe da rede temporariamente. Enquanto estiver",
        "indisponivel, ela nao aparece como contato e nenhuma busca",
        "passa por ela. Para desfazer, use a opcao 7 do menu.",
    ],
    "7": [
        "Coloca de volta na rede uma equipe que estava indisponivel.",
        "A partir dai, ela volta a aparecer nos contatos e a ser",
        "considerada nas buscas.",
    ],
    "8": [
        "Mostra todos os contatos cadastrados na rede, inclusive os de",
        "equipes indisponiveis. Oferece uma visao geral de quem se",
        "comunica com quem.",
    ],
}


def titulo_secao(texto):
    print()
    print(f"--- {texto} ---")
    print()


def pausar():
    print()
    input("Pressione Enter para voltar ao menu...")


def mostrar_explicacao(chave):
    titulo_secao(f"Sobre: {TITULOS[chave]}")
    for linha in TEXTOS_SOBRE[chave]:
        print(linha)
    print()
    input("Pressione Enter para voltar...")


def mostrar_lista_numerada(rede, equipes):
    # Mostra as equipes numeradas, em tres colunas.
    # Equipes indisponiveis aparecem com * no final.
    for i, equipe in enumerate(equipes, start=1):
        nome = equipe if rede.esta_disponivel(equipe) else equipe + "*"
        item = f"{i:>2}. {nome}"
        if i % 3 == 0 or i == len(equipes):
            print(f"  {item}")
        else:
            print(f"  {item:<18}", end="")
    if any(not rede.esta_disponivel(e) for e in equipes):
        print("  (* = indisponivel)")
    print()


def ler_equipe(rede, mensagem, equipes):
    # Aceita o numero mostrado na lista ou o nome da equipe.
    # Devolve SABER_MAIS se a pessoa digitar ?, ou None se a equipe nao existir.
    texto = input(mensagem).strip()
    if texto == SABER_MAIS:
        return SABER_MAIS
    if texto.isdigit():
        numero = int(texto)
        if 1 <= numero <= len(equipes):
            return equipes[numero - 1]
        print()
        print(f"Numero {numero} nao corresponde a nenhuma equipe da lista.")
        return None
    equipe = rede.buscar_nome(texto)
    if equipe is None:
        print()
        print(f"Equipe '{texto}' nao existe na rede.")
    return equipe


def tela_escolha(rede, chave, equipes, perguntas, cabecalho=None):
    # Tela que pede uma ou mais equipes. Se a pessoa digitar ?,
    # mostra a explicacao da opcao e depois volta para esta mesma tela.
    # Devolve a lista de equipes escolhidas ou None se houve erro.
    while True:
        titulo_secao(TITULOS[chave])
        print("(Digite ? para saber mais sobre esta opcao)")
        print()
        if cabecalho:
            print(cabecalho)
        mostrar_lista_numerada(rede, equipes)

        escolhidas = []
        pediu_explicacao = False
        for pergunta in perguntas:
            equipe = ler_equipe(rede, pergunta, equipes)
            if equipe == SABER_MAIS:
                pediu_explicacao = True
                break
            if equipe is None:
                return None
            escolhidas.append(equipe)

        if pediu_explicacao:
            mostrar_explicacao(chave)
        else:
            print()
            return escolhidas


def tela_exibicao(rede, chave, exibir):
    # Tela que so mostra informacoes. No final, Enter volta ao menu
    # e ? mostra a explicacao e depois exibe a mesma tela de novo.
    while True:
        titulo_secao(TITULOS[chave])
        print("(Digite ? para saber mais sobre esta opcao)")
        print()
        exibir(rede)
        print()
        resposta = input("Pressione Enter para voltar ao menu...")
        if resposta.strip() == SABER_MAIS:
            mostrar_explicacao(chave)
        else:
            return


def exibir_equipes(rede):
    for equipe in rede.grafo.vertices():
        if rede.esta_disponivel(equipe):
            status = "disponivel"
        else:
            status = "INDISPONIVEL"
        print(f"  {equipe:<16} {status}")


def exibir_contatos(rede):
    # Lista de adjacencia completa, inclusive de equipes indisponiveis.
    for equipe in rede.grafo.vertices():
        vizinhos = rede.grafo.vizinhos(equipe)
        if vizinhos:
            print(f"  {equipe:<16} {', '.join(vizinhos)}")
        else:
            print(f"  {equipe:<16} (sem contatos)")


def opcao_vizinhos(rede):
    escolha = tela_escolha(rede, "3", rede.grafo.vertices(),
                           ["Equipe (numero ou nome): "])
    if escolha is None:
        return
    equipe = escolha[0]
    vizinhos = rede.vizinhos_disponiveis(equipe)
    if not rede.esta_disponivel(equipe):
        print(f"Atencao: {equipe} esta marcada como indisponivel.")
    if vizinhos:
        print(f"Contatos disponiveis de {equipe}: {', '.join(vizinhos)}")
    else:
        print(f"{equipe} nao tem contatos disponiveis no momento.")


def opcao_dfs(rede):
    escolha = tela_escolha(rede, "4", rede.grafo.vertices(),
                           ["Equipe de origem (numero ou nome): "])
    if escolha is None:
        return
    origem = escolha[0]
    if not rede.esta_disponivel(origem):
        print(f"{origem} esta indisponivel, a busca nao pode comecar por ela.")
        return
    ordem = dfs(rede, origem)
    print(f"Ordem de visita a partir de {origem}: {' -> '.join(ordem)}")
    print(f"Equipes alcancaveis ({len(ordem)}): {', '.join(ordem)}")


def opcao_menor_cadeia(rede):
    escolha = tela_escolha(rede, "5", rede.grafo.vertices(),
                           ["Equipe de origem (numero ou nome): ",
                            "Equipe de destino (numero ou nome): "])
    if escolha is None:
        return
    origem, destino = escolha
    if not rede.esta_disponivel(origem):
        print(f"{origem} esta indisponivel, a busca nao pode comecar por ela.")
        return
    if not rede.esta_disponivel(destino):
        print(f"{destino} esta indisponivel, nao da para chegar ate ela.")
        return

    rota = menor_rota(rede, origem, destino)
    if rota is None:
        print(f"Nao existe cadeia de contatos entre {origem} e {destino} "
              "passando so por equipes disponiveis.")
    else:
        print(f"Menor cadeia: {' -> '.join(rota)}")
        print(f"Numero de contatos: {len(rota) - 1}")


def opcao_indisponivel(rede):
    equipes = [e for e in rede.grafo.vertices() if rede.esta_disponivel(e)]
    if not equipes:
        titulo_secao(TITULOS["6"])
        print("Todas as equipes ja estao indisponiveis.")
        return
    escolha = tela_escolha(rede, "6", equipes, ["Equipe (numero ou nome): "],
                           cabecalho="Equipes disponiveis no momento:")
    if escolha is None:
        return
    equipe = escolha[0]
    if rede.marcar_indisponivel(equipe):
        print(f"{equipe} marcada como indisponivel.")
    else:
        print(f"{equipe} ja estava indisponivel.")


def opcao_disponivel(rede):
    equipes = [e for e in rede.grafo.vertices() if not rede.esta_disponivel(e)]
    if not equipes:
        titulo_secao(TITULOS["7"])
        print("Nenhuma equipe esta indisponivel no momento.")
        return
    escolha = tela_escolha(rede, "7", equipes, ["Equipe (numero ou nome): "],
                           cabecalho="Equipes indisponiveis no momento:")
    if escolha is None:
        return
    equipe = escolha[0]
    if rede.marcar_disponivel(equipe):
        print(f"{equipe} esta disponivel de novo.")
    else:
        print(f"{equipe} ja estava disponivel.")


def boas_vindas():
    print()
    print("Bem-vindo a Rede de Colaboracao entre Equipes! Consulte os contatos")
    print("entre as equipes e encontre o caminho mais curto para uma demanda.")


def sobre_o_programa():
    titulo_secao("Sobre o programa")
    print("Em uma empresa, nem todas as equipes tem contato direto entre si.")
    print("Por isso, uma demanda muitas vezes precisa passar por outros")
    print("setores ate chegar a quem deve resolve-la.")
    print()
    print("Este sistema mostra quem tem contato com quem e qual o caminho")
    print("mais curto ate o destino. Caso alguma equipe esteja indisponivel,")
    print("o sistema busca uma alternativa que nao passe por ela.")
    print()
    print("Em qualquer opcao, digite ? para ver uma explicacao sobre ela.")


def mostrar_menu():
    print()
    print(LINHA)
    print("         REDE DE COLABORACAO ENTRE EQUIPES")
    print(LINHA)
    print("  1 - Sobre o programa")
    print("  2 - Listar equipes e situacao")
    print("  3 - Consultar contatos disponiveis de uma equipe")
    print("  4 - Ver alcance de uma equipe")
    print("  5 - Encontrar a menor cadeia de contatos")
    print("  6 - Tornar equipe indisponivel")
    print("  7 - Tornar equipe disponivel")
    print("  8 - Mostrar todos os contatos da rede")
    print("  0 - Sair")
    print(LINHA)


def main():
    rede = criar_rede()
    boas_vindas()
    while True:
        mostrar_menu()
        opcao = input("Opcao: ").strip()

        if opcao == "1":
            sobre_o_programa()
        elif opcao == "2":
            tela_exibicao(rede, "2", exibir_equipes)
            continue  # essa tela ja tem a propria pausa
        elif opcao == "3":
            opcao_vizinhos(rede)
        elif opcao == "4":
            opcao_dfs(rede)          # busca em profundidade (DFS)
        elif opcao == "5":
            opcao_menor_cadeia(rede)  # busca em largura (BFS)
        elif opcao == "6":
            opcao_indisponivel(rede)
        elif opcao == "7":
            opcao_disponivel(rede)
        elif opcao == "8":
            tela_exibicao(rede, "8", exibir_contatos)
            continue  # essa tela ja tem a propria pausa
        elif opcao == "0":
            print()
            print("Saindo... Ate logo!")
            break
        else:
            print()
            print("Opcao invalida. Escolha um numero do menu.")
        pausar()


if __name__ == "__main__":
    main()
