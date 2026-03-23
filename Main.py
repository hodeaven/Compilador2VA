# ===============================================================================================
# MAIN.PY - Orquestrador Principal do Compilador
# ===============================================================================================
# Este arquivo coordena as 4 etapas principais da compilação:
# 1. Análise Léxica (tokenização)
# 2. Análise Sintática (construção da árvore de sintaxe)
# 3. Análise Semântica (verificação de tipos e escopos)
# 4. Geração de Código Intermediário (tradução para 3 endereços)
#
# O fluxo é: código-fonte -> tokens -> AST -> símbolos validados -> código intermediário
# ===============================================================================================

import os
import sys

# Configura os caminhos de importação para os módulos do compilador
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, "./AnaliseLexica")
sys.path.insert(1, "./AnaliseSintatica")
sys.path.insert(1, "./AnaliseSemantica")
sys.path.insert(1, "./CodigoIntermediario")

# Importa os analisadores das 4 fases do compilador
import AnalisadorLexico as lex
import AnalisadorSintatico as sint
import AnalisadorSemantico as semantico
import Gerador as geradorCodigoIntermediario
import TresEnderecos as tradutorCodigo3End
import pandas as pd
from tabulate import tabulate

# Importa as exceções customizadas para erros em cada etapa
from Compartilhado.excecoes import (
    LexicalError,
    ParseError,
    SemanticError,
    format_compiler_error,
)


# Imprime uma seção formatada com um título para melhor legibilidade da saída
def imprimir_secao(titulo: str) -> None:
    bar = "=" * 72
    print(f"\n{bar}\n{titulo}\n{bar}\n")


# ETAPA 1: Exibe o código-fonte original (entrada do compilador)
def imprimir_codigo_fonte(caminho: str, limite_linhas: int = 80) -> None:
    imprimir_secao("1. Exemplo de codigo-fonte (entrada)")
    print(f"Arquivo: {caminho}\n")
    with open(caminho, "r", encoding="utf-8") as f:
        linhas = f.readlines()
    for i, ln in enumerate(linhas[:limite_linhas], start=1):
        print(f"{i:4d} | {ln}", end="" if ln.endswith("\n") else "\n")
    if len(linhas) > limite_linhas:
        print(f"... ({len(linhas) - limite_linhas} linhas omitidas)")


# ETAPA 2: Exibe a tabela de tokens gerada pela análise léxica
# Cada token contém: tipo, lexema, linha e coluna (para rastreamento de erros)
def imprimir_lista_tokens(tabela_de_tokens: pd.DataFrame) -> None:
    imprimir_secao(
        "2. Lista de tokens (analise lexica: tipo, lexema, linha, coluna, indice no fluxo)"
    )
    with pd.option_context(
        "display.max_rows",
        None,
        "display.max_columns",
        None,
        "display.precision",
        3,
    ):
        print(tabulate(tabela_de_tokens, headers="keys", tablefmt="pretty"))


def imprimir_tabela_simbolos_lexica(tabela_de_tokens: pd.DataFrame) -> None:
    # ETAPA 2B: Tabela de símbolos preenchida na análise léxica
    # Contém apenas os identificadores encontrados (variáveis, funções, procedimentos)
    # com sua categoria, linha e coluna
    imprimir_secao(
        "3. Tabela de simbolos preenchida na analise lexica (identificadores)"
    )
    ts = getattr(tabela_de_tokens, "attrs", {}).get("tabela_simbolos_lexica")
    if ts is None or ts.empty:
        print("(nenhum identificador)")
        return
    with pd.option_context("display.max_rows", None, "display.max_columns", None):
        print(tabulate(ts, headers="keys", tablefmt="pretty"))


def imprimir_ast_como_tabela(raiz):
    # ETAPA 3: Árvore de Sintaxe Abstrata em formato tabulado
    # Mostra a estrutura hierárquica do programa, como nós estão aninhados
    imprimir_secao("4. Arvore sintatica (analise sintatica)")
    linhas = []

    # Função auxiliar para extrair atributos numéricos/strings de um nó AST
    def atributos_escalares(obj):
        partes = []
        if not hasattr(obj, "__dict__"):
            return ""
        for kk, vv in obj.__dict__.items():
            if vv is None:
                continue
            if kk in ("line", "column"):
                continue
            if isinstance(vv, list) or hasattr(vv, "__dict__"):
                continue
            partes.append(f"{kk}={vv!r}")
        texto = "; ".join(partes[:8])
        if len(partes) > 8:
            texto += "; ..."
        return texto

    # Função auxiliar para adicionar uma linha na tabela
    def adicionar_linha(nivel, caminho, obj):
        cls = type(obj).__name__
        ln = getattr(obj, "line", "") if hasattr(obj, "line") else ""
        cn = getattr(obj, "column", "") if hasattr(obj, "column") else ""
        linhas.append(
            {
                "#": len(linhas) + 1,
                "Nivel": nivel,
                "Caminho": caminho if caminho else "(raiz)",
                "Tipo": cls,
                "Linha": ln,
                "Coluna": cn,
                "Atributos": atributos_escalares(obj),
            }
        )

    # Função recursiva para percorrer a AST em profundidade
    def percorrer(obj, nivel, caminho):
        if obj is None:
            return
        if not hasattr(obj, "__dict__"):
            return
        adicionar_linha(nivel, caminho, obj)
        for k, v in obj.__dict__.items():
            if v is None:
                continue
            if isinstance(v, list):
                for i, item in enumerate(v):
                    sub = f"{caminho}.{k}[{i}]" if caminho else f"{k}[{i}]"
                    if hasattr(item, "__dict__"):
                        percorrer(item, nivel + 1, sub)
                    else:
                        linhas.append(
                            {
                                "#": len(linhas) + 1,
                                "Nivel": nivel + 1,
                                "Caminho": sub,
                                "Tipo": "(escalar)",
                                "Linha": "",
                                "Coluna": "",
                                "Atributos": repr(item),
                            }
                        )
            elif hasattr(v, "__dict__"):
                sub = f"{caminho}.{k}" if caminho else k
                percorrer(v, nivel + 1, sub)

    percorrer(raiz, 0, "")
    df = pd.DataFrame(linhas)
    with pd.option_context(
        "display.max_rows",
        None,
        "display.max_columns",
        None,
        "display.max_colwidth",
        50,
    ):
        print(tabulate(df, headers="keys", tablefmt="pretty", showindex=False))


def imprimir_tabela_simbolos_semantica(tabela_de_simbolos: pd.DataFrame) -> None:
    # ETAPA 4: Tabela de símbolos final após análise semântica
    # Contém informações sobre todos os identificadores: tipos, escopos, categoria
    imprimir_secao(
        "5. Tabela de simbolos apos analise semantica (tipos, escopos, chamadas)"
    )
    print(tabulate(tabela_de_simbolos, headers="keys", tablefmt="pretty"))


def imprimir_nota_semantica() -> None:
    # Nota explicativa sobre como a análise semântica funciona
    imprimir_secao("Nota: funcionamento da analise semantica")
    print(
        "A analise semantica percorre a AST (arvore sintatica), mantem uma tabela de "
        "escopos (TabelaDeSimbolos) e cruza com os identificadores reconhecidos na "
        "analise lexica (secao 3). Ela verifica declaracoes, tipos de expressoes, "
        "argumentos de chamadas, condicoes de if/while, print e retornos de funcao."
    )


def imprimir_codigo_tres_enderecos(tabela_de_simbolos):
    # ETAPA 5: Gera código intermediário em forma de código 3-endereços
    imprimir_secao("6. Codigo intermediario (tres enderecos)")
    tradutorCodigo3End.gerarCodigo(tabela_de_simbolos)


# ===============================================================================================
# EXECUÇÃO PRINCIPAL
# ===============================================================================================
# Orquestra todas as 4 fases da compilação:
# 1. Análise Léxica (tokenização)
# 2. Análise Sintática (construção da AST)
# 3. Análise Semântica (validação semântica)
# 4. Geração de Código Intermediário
# ===============================================================================================
if __name__ == "__main__":
    # Define o arquivo de entrada (código-fonte a compilar)
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CodigoDeExemplo.txt")
    
    # FASE 1: Exibe código-fonte original
    imprimir_codigo_fonte(caminho)

    # FASE 2: Análise Léxica
    try:
        with open(caminho, "r", encoding="utf-8") as codigo:
            tabela_de_tokens = lex.realizarAnaliseLexica(codigo)
    except LexicalError as e:
        # Se houver erro léxico, exibe-o e encerra
        print(format_compiler_error(e))
        raise SystemExit(1) from e

    # Exibe resultados da análise léxica
    imprimir_lista_tokens(tabela_de_tokens)
    imprimir_tabela_simbolos_lexica(tabela_de_tokens)

    # FASE 3: Análise Sintática
    try:
        ast = sint.realizarAnaliseSintatica(tabela_de_tokens)
    except ParseError as e:
        # Se houver erro sintático, exibe-o e encerra
        print(format_compiler_error(e))
        raise SystemExit(1) from e

    # Exibe a árvore de sintaxe abstrata
    imprimir_ast_como_tabela(ast)
    imprimir_nota_semantica()

    # FASE 4: Análise Semântica
    try:
        tabela_de_simbolos = semantico.realizarAnaliseSemantica(ast, tabela_de_tokens)
    except SemanticError as e:
        # Se houver erro semântico, exibe-o e encerra
        print(format_compiler_error(e))
        raise SystemExit(1) from e

    # Exibe tabela de símbolos validada
    imprimir_tabela_simbolos_semantica(tabela_de_simbolos)

    geradorCodigoIntermediario.gerarCodigoIntermediario(tabela_de_tokens)
    imprimir_codigo_tres_enderecos(tabela_de_simbolos)

    imprimir_secao("Resumo")
    print(
        "Compilacao concluida sem erros lexicos, sintaticos ou semanticos reportados.\n"
        "Erros sao classificados como: [LEXICAL] tokens invalidos; [SYNTAX] estrutura; "
        "[SEMANTIC] tipos, escopos e uso de identificadores."
    )