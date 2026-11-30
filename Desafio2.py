"""
StockPy - Sistema de Gerenciamento de Estoque e Vendas
Desafio 2 - Lógica de Programação - Tema 3 (Etapas 1 e 2)

Requer Python 3.10+ (uso de match ... case).

Estruturas de dados (todas em memória):
  - produtos : lista de dicionários, um por produto cadastrado.
  - registros: lista de dicionários, um por operação de venda realizada.
               Todos os relatórios (matriz, ranking, estatísticas, resumo e
               relatório consolidado) são calculados a partir dessa lista,
               sem manutenção manual de totais independentes.
  - matriz   : lista de listas (linhas = produtos, colunas = 4 períodos),
               construída sob demanda a partir dos registros de venda.
"""

LINHA = "=" * 36
PERIODOS = ["Manhã", "Tarde", "Noite", "Madrugada"]


# ======================================================================
# FUNÇÕES AUXILIARES: formatação e leitura/validação de dados
# ======================================================================
def formatar_moeda(valor):
    """Formata um número como moeda brasileira (ex.: R$ 1.234,50).

    Parâmetros: valor (float) - valor a formatar.
    Retorno: str - valor com duas casas decimais, vírgula decimal e
    ponto como separador de milhar.
    """
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def ler_texto_obrigatorio(mensagem):
    """Lê um texto e repete a pergunta enquanto estiver vazio.

    Parâmetros: mensagem (str) - texto exibido ao usuário.
    Retorno: str - texto informado, sem espaços nas pontas.
    """
    while True:
        texto = input(mensagem).strip()
        if texto != "":
            return texto
        print("Erro: este campo é obrigatório.")


def ler_inteiro(mensagem, minimo, maximo=None):
    """Lê um inteiro dentro do intervalo [minimo, maximo].

    Parâmetros: mensagem (str); minimo (int); maximo (int ou None).
    Retorno: int - número válido informado pelo usuário.
    """
    while True:
        entrada = input(mensagem).strip()
        try:
            numero = int(entrada)
        except ValueError:
            print("Erro: informe um número inteiro válido.")
            continue
        if numero < minimo:
            print(f"Erro: o valor deve ser maior ou igual a {minimo}.")
        elif maximo is not None and numero > maximo:
            print(f"Erro: o valor deve ser menor ou igual a {maximo}.")
        else:
            return numero


def ler_preco(mensagem):
    """Lê um número real maior que zero (aceita vírgula ou ponto).

    Parâmetros: mensagem (str).
    Retorno: float - preço válido.
    """
    while True:
        entrada = input(mensagem).strip().replace(",", ".")
        try:
            preco = float(entrada)
        except ValueError:
            print("Erro: informe um valor numérico válido.")
            continue
        # 'nan' e 'inf' são aceitos por float(), mas não são preços válidos
        if preco != preco or preco in (float("inf"), float("-inf")):
            print("Erro: informe um valor numérico válido.")
        elif preco <= 0:
            print("Erro: o preço deve ser maior que zero.")
        else:
            return preco


def ler_confirmacao(mensagem):
    """Pergunta s/n ao usuário.

    Parâmetros: mensagem (str).
    Retorno: bool - True para 's' (sim), False para 'n' (não).
    """
    while True:
        resposta = input(mensagem).strip().lower()
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Erro: responda com 's' (sim) ou 'n' (não).")


def ler_periodo():
    """Solicita o período comercial da venda.

    Retorno: int - período de 1 (manhã) a 4 (madrugada).
    """
    print("Período da venda:")
    for i in range(len(PERIODOS)):
        print(f"  {i + 1} - {PERIODOS[i]}")
    return ler_inteiro("Informe o período (1-4): ", 1, len(PERIODOS))


# Entradas reutilizadas no cadastro e na alteração (mesmas validações)
def pedir_nome():
    """Lê o nome do produto (obrigatório). Retorno: str."""
    return ler_texto_obrigatorio("Nome do produto: ")


def pedir_categoria():
    """Lê a categoria do produto (obrigatória). Retorno: str."""
    return ler_texto_obrigatorio("Categoria: ")


def pedir_preco():
    """Lê o preço unitário (> 0). Retorno: float."""
    return ler_preco("Preço unitário de venda (R$): ")


def pedir_minimo():
    """Lê a quantidade mínima em estoque (>= 0). Retorno: int."""
    return ler_inteiro("Quantidade mínima desejada em estoque: ", 0)


# ======================================================================
# BUSCA E CLASSIFICAÇÃO
# ======================================================================
def exibir_menu():
    """Apresenta o menu principal."""
    print()
    print("STOCKPY | MENU PRINCIPAL")
    print("1 - Cadastrar produto")
    print("2 - Listar produtos")
    print("3 - Consultar produto")
    print("4 - Registrar entrada no estoque")
    print("5 - Registrar venda")
    print("6 - Consultar produtos com estoque baixo")
    print("7 - Consultar resumo de vendas")
    print("8 - Alterar cadastro de produto")
    print("9 - Excluir produto")
    print("10 - Visualizar matriz de vendas")
    print("11 - Consultar análise estatística")
    print("12 - Consultar ranking de produtos")
    print("13 - Realizar busca recursiva")
    print("14 - Calcular valor do estoque por recursão")
    print("15 - Gerar relatório consolidado")
    print("0 - Encerrar aplicação")


def buscar_produto(produtos, codigo):
    """Busca convencional (iterativa) de um produto pelo código.

    Parâmetros: produtos (list); codigo (int).
    Retorno: dict do produto encontrado ou None.
    """
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def indice_produto(produtos, codigo):
    """Retorna a posição (linha) do produto na lista, ou -1 se não existir."""
    for i in range(len(produtos)):
        if produtos[i]["codigo"] == codigo:
            return i
    return -1


def verificar_estoque(quantidade, minimo):
    """Classifica a situação do estoque.

    Parâmetros: quantidade (int) - saldo atual; minimo (int).
    Retorno: str - 'Sem estoque', 'Estoque baixo' ou 'Estoque adequado'.
    """
    if quantidade == 0:
        return "Sem estoque"
    elif quantidade <= minimo:
        return "Estoque baixo"
    else:
        return "Estoque adequado"


def contar_alertas(produtos):
    """Conta produtos com quantidade atual <= mínimo. Retorno: int."""
    total = 0
    for p in produtos:
        if p["quantidade"] <= p["minimo"]:
            total += 1
    return total


# ======================================================================
# FUNÇÕES RECURSIVAS (Requisitos 13 e 14)
# ======================================================================
def buscar_produto_recursivo(produtos, codigo, indice=0, rastrear=False):
    """Busca recursiva de um produto pelo código.

    Parâmetros:
      produtos (list)  - lista de produtos;
      codigo (int)     - código procurado;
      indice (int)     - posição atual da busca (começa em 0);
      rastrear (bool)  - se True, mostra a pilha de chamadas e os retornos.
    Retorno: dict do produto encontrado ou None.

    Casos-base: (1) indice chegou ao fim da lista -> None;
                (2) produto da posição atual tem o código -> produto.
    Caso recursivo: continua a busca na posição seguinte.
    """
    recuo = "  " * min(indice, 15)
    if rastrear:
        print(f"{recuo}-> chamada (indice={indice})")

    # Caso-base 1: fim da lista, produto não encontrado
    if indice >= len(produtos):
        if rastrear:
            print(f"{recuo}<- fim da lista: retorna None")
        return None

    # Caso-base 2: produto encontrado
    if produtos[indice]["codigo"] == codigo:
        if rastrear:
            print(f"{recuo}<- encontrado: retorna '{produtos[indice]['nome']}'")
        return produtos[indice]

    # Caso recursivo: continua a pesquisa no próximo índice
    resultado = buscar_produto_recursivo(produtos, codigo, indice + 1, rastrear)
    if rastrear:
        nome = resultado["nome"] if resultado is not None else "None"
        print(f"{recuo}<- retorno repassado (indice={indice}): {nome}")
    return resultado


def calcular_valor_estoque_recursivo(produtos, indice=0, rastrear=False):
    """Calcula recursivamente o valor estimado do estoque (soma de P x Q).

    Parâmetros:
      produtos (list)  - lista de produtos;
      indice (int)     - posição do produto processado nesta chamada;
      rastrear (bool)  - se True, mostra a pilha de chamadas e os retornos.
    Retorno: float - soma dos valores de produtos[indice:].

    Caso-base: indice além do fim da lista -> 0.0.
    Caso recursivo: valor do produto atual + valor do restante da lista.
    """
    recuo = "  " * min(indice, 15)

    # Caso-base: não há mais produtos a processar
    if indice >= len(produtos):
        if rastrear:
            print(f"{recuo}<- caso-base (indice={indice}): retorna R$ 0,00")
        return 0.0

    produto = produtos[indice]
    valor_atual = produto["preco"] * produto["quantidade"]
    if rastrear:
        print(f"{recuo}-> processa '{produto['nome']}': "
              f"{formatar_moeda(produto['preco'])} x {produto['quantidade']} "
              f"= {formatar_moeda(valor_atual)}")

    # Caso recursivo: acumula o valor atual com o restante da lista
    restante = calcular_valor_estoque_recursivo(produtos, indice + 1, rastrear)
    total = valor_atual + restante

    if rastrear:
        print(f"{recuo}<- retorno (indice={indice}): "
              f"{formatar_moeda(valor_atual)} + {formatar_moeda(restante)} "
              f"= {formatar_moeda(total)}")
    return total


def calcular_valor_estoque(produtos):
    """Versão iterativa do cálculo do valor do estoque (para comparação).

    Parâmetros: produtos (list). Retorno: float.
    """
    total = 0.0
    for p in produtos:
        total += p["preco"] * p["quantidade"]
    return total


# ======================================================================
# CÁLCULOS A PARTIR DOS REGISTROS DE VENDA (matriz, ranking, indicadores)
# ======================================================================
def construir_matriz_vendas(produtos, registros):
    """Constrói a matriz de vendas (lista de listas) a partir dos registros.

    Cada linha corresponde ao produto de mesma posição em 'produtos' e cada
    coluna a um período comercial (manhã, tarde, noite, madrugada).

    Parâmetros: produtos (list); registros (list).
    Retorno: list[list[int]] - unidades vendidas por produto e período.
    """
    matriz = []
    for _ in produtos:
        matriz.append([0] * len(PERIODOS))

    for r in registros:
        linha = indice_produto(produtos, r["codigo"])
        if linha != -1:
            matriz[linha][r["periodo"] - 1] += r["quantidade"]
    return matriz


def total_por_produto(matriz, linha):
    """Total vendido de um produto (soma da linha). Retorno: int."""
    return sum(matriz[linha])


def total_por_periodo(matriz, coluna):
    """Total vendido em um período (soma da coluna). Retorno: int."""
    total = 0
    for linha in matriz:
        total += linha[coluna]
    return total


def total_faturamento(registros):
    """Soma dos valores de todas as vendas. Retorno: float."""
    total = 0.0
    for r in registros:
        total += r["valor"]
    return total


def total_unidades(registros):
    """Soma das unidades de todas as vendas. Retorno: int."""
    total = 0
    for r in registros:
        total += r["quantidade"]
    return total


def gerar_ranking(produtos, registros):
    """Gera o ranking de produtos por unidades vendidas (decrescente).

    Só entram produtos com ao menos uma unidade vendida. Empates são
    resolvidos pelo nome (ordem alfabética). A lista de produtos original
    não é alterada: a ordenação é feita em uma lista nova.

    Parâmetros: produtos (list); registros (list).
    Retorno: list[dict] com chaves 'produto', 'unidades' e 'faturamento'.
    """
    ranking = []
    for p in produtos:
        unidades = 0
        faturamento = 0.0
        for r in registros:
            if r["codigo"] == p["codigo"]:
                unidades += r["quantidade"]
                faturamento += r["valor"]
        if unidades > 0:
            ranking.append({"produto": p, "unidades": unidades,
                            "faturamento": faturamento})

    ranking.sort(key=lambda item: (-item["unidades"],
                                   item["produto"]["nome"].casefold()))
    return ranking


def listar_categorias(produtos):
    """Lista as categorias distintas (ignorando maiúsculas/minúsculas)."""
    categorias = []
    vistas = []
    for p in produtos:
        chave = p["categoria"].casefold()
        if chave not in vistas:
            vistas.append(chave)
            categorias.append(p["categoria"])
    return categorias


def calcular_indicadores(produtos, registros):
    """Calcula todos os indicadores usados nos relatórios.

    Parâmetros: produtos (list); registros (list).
    Retorno: dict com os indicadores. Campos que dependem de vendas ficam
    None quando não há vendas (evita divisão por zero e valores inválidos).
    """
    ranking = gerar_ranking(produtos, registros)
    matriz = construir_matriz_vendas(produtos, registros)

    operacoes = len(registros)
    faturamento = total_faturamento(registros)
    ind = {
        "n_produtos": len(produtos),
        "n_categorias": len(listar_categorias(produtos)),
        "unidades_disponiveis": sum(p["quantidade"] for p in produtos),
        "unidades_vendidas": total_unidades(registros),
        "operacoes": operacoes,
        "faturamento": faturamento,
        "ticket_medio": faturamento / operacoes if operacoes > 0 else None,
        "valor_estoque": calcular_valor_estoque(produtos),
        "alertas": contar_alertas(produtos),
        "mais_vendido": None,
        "menos_vendido": None,
        "maior_faturamento": None,
        "categoria_top": None,
        "maior_venda": None,
        "menor_venda": None,
        "periodo_top": None,
    }

    if ranking:
        ind["mais_vendido"] = ranking[0]
        # menos vendido: menor quantidade; empate -> ordem alfabética
        ind["menos_vendido"] = min(
            ranking, key=lambda i: (i["unidades"], i["produto"]["nome"].casefold()))
        # maior faturamento: empate -> ordem alfabética
        ind["maior_faturamento"] = min(
            ranking, key=lambda i: (-round(i["faturamento"], 2),
                                    i["produto"]["nome"].casefold()))

        # faturamento por categoria (chave sem distinção de maiúsculas)
        por_categoria = {}
        for item in ranking:
            nome_cat = item["produto"]["categoria"]
            chave = nome_cat.casefold()
            if chave not in por_categoria:
                por_categoria[chave] = [nome_cat, 0.0]
            por_categoria[chave][1] += item["faturamento"]
        ind["categoria_top"] = min(
            por_categoria.values(),
            key=lambda c: (-round(c[1], 2), c[0].casefold()))

    if registros:
        # maior/menor venda: em empate prevalece a operação mais antiga
        ind["maior_venda"] = max(registros, key=lambda r: round(r["valor"], 2))
        ind["menor_venda"] = min(registros, key=lambda r: round(r["valor"], 2))

        # período com mais unidades; empate -> ordem manhã, tarde, noite, madrugada
        melhor = 0
        for col in range(1, len(PERIODOS)):
            if total_por_periodo(matriz, col) > total_por_periodo(matriz, melhor):
                melhor = col
        ind["periodo_top"] = PERIODOS[melhor]

    return ind


def descrever_venda(produtos, registro):
    """Texto descritivo de uma operação de venda. Retorno: str."""
    produto = buscar_produto(produtos, registro["codigo"])
    nome = produto["nome"] if produto is not None else "?"
    return (f"{formatar_moeda(registro['valor'])} - {nome} "
            f"({registro['quantidade']} un., {PERIODOS[registro['periodo'] - 1]})")


# ======================================================================
# OPERAÇÕES DO MENU - ETAPA 1
# ======================================================================
def cadastrar_produto(produtos):
    """Cadastra um novo produto aplicando as regras de negócio.

    Parâmetros: produtos (list) - lista que recebe o novo produto.
    """
    print("\n--- CADASTRO DE PRODUTO ---")

    # Código único
    while True:
        codigo = ler_inteiro("Código do produto: ", 1)
        if buscar_produto(produtos, codigo) is None:
            break
        print("Erro: já existe um produto com este código.")

    nome = pedir_nome()
    categoria = pedir_categoria()
    preco = pedir_preco()
    quantidade = ler_inteiro("Quantidade inicial em estoque: ", 0)
    minimo = pedir_minimo()

    produtos.append({
        "codigo": codigo,
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "quantidade": quantidade,
        "minimo": minimo,
        "vendidas": 0,
    })
    print(f"Produto '{nome}' cadastrado com sucesso!")


def listar_produtos(produtos):
    """Exibe todos os produtos cadastrados com a situação do estoque."""
    print("\n--- LISTA DE PRODUTOS ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return

    print(f"{'Cód.':<6}{'Nome':<22}{'Categoria':<16}{'Preço':>13}"
          f"{'Qtd':>6}{'Mín':>6}  Situação")
    print("-" * 85)
    for p in produtos:
        situacao = verificar_estoque(p["quantidade"], p["minimo"])
        print(f"{p['codigo']:<6}{p['nome'][:20]:<22}{p['categoria'][:14]:<16}"
              f"{formatar_moeda(p['preco']):>13}{p['quantidade']:>6}"
              f"{p['minimo']:>6}  {situacao}")


def consultar_produto(produtos):
    """Consulta individual de um produto pelo código."""
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    situacao = verificar_estoque(produto["quantidade"], produto["minimo"])
    print(LINHA)
    print("CONSULTA DE PRODUTO")
    print(LINHA)
    print(f"Código: {produto['codigo']}")
    print(f"Produto: {produto['nome']}")
    print(f"Categoria: {produto['categoria']}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Quantidade atual: {produto['quantidade']}")
    print(f"Estoque mínimo: {produto['minimo']}")
    print(f"Situação: {situacao.upper()}")
    print(f"Unidades vendidas: {produto['vendidas']}")
    print(LINHA)


def registrar_entrada(produtos):
    """Registra entrada de mercadorias no estoque."""
    print("\n--- ENTRADA NO ESTOQUE ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    adicionada = ler_inteiro("Quantidade a adicionar: ", 1)
    anterior = produto["quantidade"]
    produto["quantidade"] += adicionada

    print(f"Produto: {produto['nome']}")
    print(f"Quantidade anterior: {anterior}")
    print(f"Quantidade adicionada: {adicionada}")
    print(f"Novo saldo disponível: {produto['quantidade']}")


def registrar_venda(produtos, registros):
    """Processa a venda de um único produto, informando o período comercial.

    Parâmetros: produtos (list); registros (list) - recebe o novo registro.
    """
    print("\n--- REGISTRO DE VENDA ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    print(f"Produto: {produto['nome']} | Disponível: {produto['quantidade']}")
    if produto["quantidade"] == 0:
        print("Erro: produto sem estoque.")
        return

    quantidade = ler_inteiro("Quantidade a vender: ", 1)
    if quantidade > produto["quantidade"]:
        print(f"Erro: quantidade solicitada ({quantidade}) maior que o "
              f"estoque disponível ({produto['quantidade']}).")
        return

    periodo = ler_periodo()

    valor_total = produto["preco"] * quantidade
    produto["quantidade"] -= quantidade
    produto["vendidas"] += quantidade
    registros.append({
        "codigo": produto["codigo"],
        "quantidade": quantidade,
        "valor": valor_total,
        "periodo": periodo,
    })

    print(LINHA)
    print("VENDA REALIZADA")
    print(LINHA)
    print(f"Produto: {produto['nome']}")
    print(f"Quantidade: {quantidade}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Valor total: {formatar_moeda(valor_total)}")
    print(f"Período: {PERIODOS[periodo - 1]}")
    print(f"Estoque restante: {produto['quantidade']}")
    print(LINHA)


def listar_estoque_baixo(produtos):
    """Lista produtos em situação de alerta (inclui sem estoque)."""
    print("\n--- PRODUTOS COM ESTOQUE BAIXO ---")
    encontrou = False

    for p in produtos:
        if p["quantidade"] <= p["minimo"]:
            if not encontrou:
                print(f"{'Cód.':<6}{'Produto':<24}{'Atual':>7}{'Mínimo':>8}  Situação")
                print("-" * 60)
                encontrou = True
            situacao = verificar_estoque(p["quantidade"], p["minimo"])
            print(f"{p['codigo']:<6}{p['nome'][:22]:<24}{p['quantidade']:>7}"
                  f"{p['minimo']:>8}  {situacao}")

    if not encontrou:
        print("Não existem produtos em situação de alerta.")


def resumo_vendas(produtos, registros):
    """Apresenta o resumo geral de vendas (Requisito 08)."""
    ind = calcular_indicadores(produtos, registros)
    print(LINHA)
    print("RESUMO GERAL DE VENDAS")
    print(LINHA)
    print(f"Total de produtos: {ind['n_produtos']}")
    print(f"Total de vendas: {ind['operacoes']}")
    print(f"Unidades vendidas: {ind['unidades_vendidas']}")
    print(f"Faturamento: {formatar_moeda(ind['faturamento'])}")
    if ind["ticket_medio"] is None:
        print("Ticket médio: nenhuma venda realizada até o momento.")
    else:
        print(f"Ticket médio: {formatar_moeda(ind['ticket_medio'])}")
    print(f"Produtos em alerta: {ind['alertas']}")
    print(LINHA)


# ======================================================================
# OPERAÇÕES DO MENU - ETAPA 2
# ======================================================================
def alterar_produto(produtos):
    """Altera nome, categoria, preço e/ou estoque mínimo de um produto.

    O código não pode ser alterado e a quantidade em estoque só muda pelas
    operações de entrada e venda. Os novos valores seguem as mesmas
    validações do cadastro.
    """
    print("\n--- ALTERAR CADASTRO DE PRODUTO ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)

    if produto is None:
        print("Produto não encontrado.")
        return

    alterou = False
    continuar = True
    while continuar:
        print(f"\nProduto {produto['codigo']} - o que deseja alterar?")
        print(f"1 - Nome (atual: {produto['nome']})")
        print(f"2 - Categoria (atual: {produto['categoria']})")
        print(f"3 - Preço unitário (atual: {formatar_moeda(produto['preco'])})")
        print(f"4 - Estoque mínimo (atual: {produto['minimo']})")
        print("0 - Concluir alterações")
        escolha = input("Opção: ").strip()

        match escolha:
            case "1":
                produto["nome"] = pedir_nome()
                alterou = True
            case "2":
                produto["categoria"] = pedir_categoria()
                alterou = True
            case "3":
                produto["preco"] = pedir_preco()
                alterou = True
            case "4":
                produto["minimo"] = pedir_minimo()
                alterou = True
            case "0":
                continuar = False
            case _:
                print("Opção inválida.")

    if alterou:
        print("Cadastro atualizado com sucesso!")
    else:
        print("Nenhuma alteração realizada.")


def excluir_produto(produtos, registros):
    """Exclui um produto, com confirmação e sem histórico de vendas.

    Parâmetros: produtos (list); registros (list) - usado para verificar
    se o produto já teve vendas.
    """
    print("\n--- EXCLUIR PRODUTO ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    posicao = indice_produto(produtos, codigo)

    if posicao == -1:
        print("Produto não encontrado.")
        return

    produto = produtos[posicao]

    # Regra: produto com histórico de vendas não pode ser excluído
    tem_historico = produto["vendidas"] > 0
    for r in registros:
        if r["codigo"] == codigo:
            tem_historico = True
    if tem_historico:
        print("Erro: produto com histórico de vendas não pode ser excluído, "
              "para preservar a consistência dos relatórios.")
        return

    if ler_confirmacao(f"Confirma a exclusão de '{produto['nome']}'? (s/n): "):
        del produtos[posicao]
        print("Produto excluído com sucesso.")
    else:
        print("Exclusão cancelada.")


def exibir_matriz_vendas(produtos, registros):
    """Exibe a matriz de vendas (produtos x períodos) com totais."""
    print("\n--- MATRIZ DE VENDAS (unidades por produto e período) ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return

    matriz = construir_matriz_vendas(produtos, registros)

    cabecalho = f"{'Cód.':<6}{'Produto':<20}"
    for nome_periodo in PERIODOS:
        cabecalho += f"{nome_periodo:>11}"
    cabecalho += f"{'Total':>9}"
    print(cabecalho)
    print("-" * len(cabecalho))

    for i in range(len(produtos)):
        linha = f"{produtos[i]['codigo']:<6}{produtos[i]['nome'][:18]:<20}"
        for j in range(len(PERIODOS)):
            linha += f"{matriz[i][j]:>11}"
        linha += f"{total_por_produto(matriz, i):>9}"
        print(linha)

    print("-" * len(cabecalho))
    rodape = f"{'TOTAL':<26}"
    soma_geral = 0
    for j in range(len(PERIODOS)):
        total_periodo = total_por_periodo(matriz, j)
        soma_geral += total_periodo
        rodape += f"{total_periodo:>11}"
    rodape += f"{soma_geral:>9}"
    print(rodape)

    if len(registros) == 0:
        print("\nObservação: nenhuma venda registrada até o momento.")


def exibir_analise_estatistica(produtos, registros):
    """Exibe a análise estatística de vendas (Requisito 11)."""
    ind = calcular_indicadores(produtos, registros)
    print(LINHA)
    print("ANÁLISE ESTATÍSTICA DE VENDAS")
    print(LINHA)

    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        print(f"Valor do estoque: {formatar_moeda(0)}")
        print(LINHA)
        return

    print(f"Faturamento total: {formatar_moeda(ind['faturamento'])}")
    print(f"Total de unidades vendidas: {ind['unidades_vendidas']}")

    if ind["operacoes"] == 0:
        print("Nenhuma venda registrada: indicadores de vendas indisponíveis.")
    else:
        print(f"Ticket médio: {formatar_moeda(ind['ticket_medio'])}")
        mais = ind["mais_vendido"]
        menos = ind["menos_vendido"]
        print(f"Produto mais vendido: {mais['produto']['nome']} "
              f"({mais['unidades']} un.)")
        print(f"Produto menos vendido: {menos['produto']['nome']} "
              f"({menos['unidades']} un.)")
        print(f"Maior venda: {descrever_venda(produtos, ind['maior_venda'])}")
        print(f"Menor venda: {descrever_venda(produtos, ind['menor_venda'])}")

    print(f"Valor do estoque: {formatar_moeda(ind['valor_estoque'])}")
    print("(valor estimado com base nos preços de venda atuais)")
    print(LINHA)


def exibir_ranking(produtos, registros):
    """Exibe o ranking de produtos mais vendidos (Requisito 12)."""
    print("\n--- RANKING DE PRODUTOS MAIS VENDIDOS ---")
    ranking = gerar_ranking(produtos, registros)

    if len(ranking) == 0:
        print("Nenhum produto vendido até o momento.")
        return

    print(f"{'Pos.':<6}{'Cód.':<7}{'Produto':<22}{'Categoria':<16}"
          f"{'Unid.':>7}{'Faturamento':>16}")
    print("-" * 74)
    for i in range(len(ranking)):
        item = ranking[i]
        p = item["produto"]
        print(f"{i + 1:<6}{p['codigo']:<7}{p['nome'][:20]:<22}"
              f"{p['categoria'][:14]:<16}{item['unidades']:>7}"
              f"{formatar_moeda(item['faturamento']):>16}")


def executar_busca_recursiva(produtos):
    """Executa a busca recursiva e compara com a busca convencional."""
    print("\n--- BUSCA RECURSIVA ---")
    codigo = ler_inteiro("Informe o código do produto: ", 1)
    rastrear = ler_confirmacao("Exibir a pilha de chamadas? (s/n): ")

    if rastrear:
        print("\nPilha de chamadas (-> entrada na chamada, <- retorno):")
    recursivo = buscar_produto_recursivo(produtos, codigo, 0, rastrear)
    convencional = buscar_produto(produtos, codigo)

    print()
    if recursivo is None:
        print("Busca recursiva: produto não encontrado (retornou None).")
    else:
        print(f"Busca recursiva: {recursivo['codigo']} - {recursivo['nome']}")
    if convencional is None:
        print("Busca convencional: produto não encontrado (retornou None).")
    else:
        print(f"Busca convencional: {convencional['codigo']} - "
              f"{convencional['nome']}")

    if recursivo is convencional:
        print("Comparação: os dois métodos retornaram o mesmo resultado.")
    else:
        print("Comparação: resultados diferentes!")


def executar_estoque_recursivo(produtos):
    """Calcula o valor do estoque por recursão e compara com o iterativo."""
    print("\n--- VALOR DO ESTOQUE (RECURSÃO) ---")
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        print(f"Valor estimado do estoque: {formatar_moeda(0)}")
        return

    rastrear = ler_confirmacao("Exibir a pilha de chamadas? (s/n): ")
    if rastrear:
        print("\nPilha de chamadas (-> entrada na chamada, <- retorno):")
    total = calcular_valor_estoque_recursivo(produtos, 0, rastrear)

    print(f"\nValor estimado do estoque (recursivo): {formatar_moeda(total)}")
    print(f"Valor estimado do estoque (iterativo): "
          f"{formatar_moeda(calcular_valor_estoque(produtos))}")
    print("(baseado nos preços de venda atuais, não no custo contábil)")


def gerar_relatorio_consolidado(produtos, registros):
    """Gera o relatório gerencial consolidado (Requisito 15)."""
    ind = calcular_indicadores(produtos, registros)
    print(LINHA)
    print("RELATÓRIO GERENCIAL CONSOLIDADO")
    print(LINHA)
    print(f"Produtos cadastrados: {ind['n_produtos']}")
    print(f"Categorias existentes: {ind['n_categorias']}")
    print(f"Unidades disponíveis: {ind['unidades_disponiveis']}")
    print(f"Unidades vendidas: {ind['unidades_vendidas']}")
    print(f"Operações de venda: {ind['operacoes']}")
    print(f"Faturamento acumulado: {formatar_moeda(ind['faturamento'])}")

    if ind["ticket_medio"] is None:
        print("Ticket médio: nenhuma venda realizada.")
    else:
        print(f"Ticket médio: {formatar_moeda(ind['ticket_medio'])}")

    print(f"Valor estimado do estoque: {formatar_moeda(ind['valor_estoque'])}")

    if ind["mais_vendido"] is None:
        print("Produto mais vendido: nenhuma venda realizada.")
        print("Produto com maior faturamento: nenhuma venda realizada.")
        print("Categoria com maior faturamento: nenhuma venda realizada.")
    else:
        mais = ind["mais_vendido"]
        fat = ind["maior_faturamento"]
        cat = ind["categoria_top"]
        print(f"Produto mais vendido: {mais['produto']['nome']} "
              f"({mais['unidades']} un.)")
        print(f"Produto com maior faturamento: {fat['produto']['nome']} "
              f"({formatar_moeda(fat['faturamento'])})")
        print(f"Categoria com maior faturamento: {cat[0]} "
              f"({formatar_moeda(cat[1])})")

    print(f"Produtos em estoque baixo: {ind['alertas']}")

    if ind["periodo_top"] is None:
        print("Período com mais vendas: nenhuma venda realizada.")
    else:
        print(f"Período com mais vendas: {ind['periodo_top']}")
    print(LINHA)


# ======================================================================
# PROGRAMA PRINCIPAL
# ======================================================================
def main():
    produtos = []    # cadastro de produtos
    registros = []   # histórico de operações de venda

    executando = True
    while executando:
        exibir_menu()
        opcao = input("Informe a opção desejada: ").strip()

        match opcao:
            case "1":
                cadastrar_produto(produtos)
            case "2":
                listar_produtos(produtos)
            case "3":
                consultar_produto(produtos)
            case "4":
                registrar_entrada(produtos)
            case "5":
                registrar_venda(produtos, registros)
            case "6":
                listar_estoque_baixo(produtos)
            case "7":
                resumo_vendas(produtos, registros)
            case "8":
                alterar_produto(produtos)
            case "9":
                excluir_produto(produtos, registros)
            case "10":
                exibir_matriz_vendas(produtos, registros)
            case "11":
                exibir_analise_estatistica(produtos, registros)
            case "12":
                exibir_ranking(produtos, registros)
            case "13":
                executar_busca_recursiva(produtos)
            case "14":
                executar_estoque_recursivo(produtos)
            case "15":
                gerar_relatorio_consolidado(produtos, registros)
            case "0":
                print("Encerrando o StockPy. Até logo!")
                executando = False
            case _:
                print("Opção inválida! Escolha uma das opções do menu.")


if __name__ == "__main__":
    main()
