# ===============================================================================================
# ANALISADORSINTATICO.PY - FASE 2: Análise Sintática (Construção da AST)
# ===============================================================================================
# A análise sintática é a segunda fase do compilador. Ela recebe a tabela de tokens da
# análise léxica e constrói uma Árvore de Sintaxe Abstrata (AST - Abstract Syntax Tree).
#
# A AST representa a estrutura hierárquica do programa:
# - Nó raiz: Program (todo o programa)
# - Nós intermediários: Declarações de funções, procedimentos, blocos de código, etc
# - Nós folha: Identificadores, literais, operadores
#
# Processo:
# 1. Converte DataFrame de tokens em objetos TokenRecord
# 2. Cria um parser que constrói a AST baseado na gramática da linguagem
# 3. Valida a sintaxe durante a construção (reconhece padrões esperados)
#
# Saída: AST que será usada pela análise semântica
# ===============================================================================================

import os
import sys

import pandas as pd

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Compartilhado.token_record import TokenRecord
from ParserAst import parse_tokens_to_ast


# Converte a tabela de tokens (DataFrame) em uma lista de objetos TokenRecord
# Extrai: tipo de token, lexema, linha, coluna, índice no fluxo
def dataframe_para_tokens(tabela_de_tokens: pd.DataFrame) -> list:
    tokens = []
    n = len(tabela_de_tokens)
    for idx in range(n):
        token = str(tabela_de_tokens["Token"].iloc[idx])
        lexema = str(tabela_de_tokens["Lexema"].iloc[idx])
        linha = int(tabela_de_tokens["Linha"].iloc[idx])
        if "Coluna" in tabela_de_tokens.columns:
            coluna = int(tabela_de_tokens["Coluna"].iloc[idx])
        else:
            coluna = 1
        if "Indice" in tabela_de_tokens.columns:
            stream_index = int(tabela_de_tokens["Indice"].iloc[idx])
        else:
            stream_index = idx
        tokens.append(TokenRecord(token, lexema, linha, coluna, None, stream_index))
    return tokens


# Realiza a análise sintática e constrói a AST
# Entrada: tabela de tokens do analisador léxico
# Saída: Árvore de sintaxe abstrata (Program com declarações, blocos, expressões, etc)
def realizarAnaliseSintatica(tabela_de_tokens):
    # Converte tokens em objetos TokenRecord
    tokens = dataframe_para_tokens(tabela_de_tokens)
    
    # Constrói a AST usando o parser
    return parse_tokens_to_ast(tokens)