# ===============================================================================================
# MANIPULADORTOTOKEN.PY - Gerenciamento da Tabela de Tokens
# ===============================================================================================
# Este módulo gerencia a tabela de tokens criada durante a análise léxica. Insere novos tokens,
# classifica lexemas em categorias (palavras-chave, identificadores, constantes) e monta a
# tabela de símbolos com os identificadores encontrados.
# ===============================================================================================

import os
import sys

import pandas as pd

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Compartilhado.excecoes import LexicalError

# Dicionário de palavras-chave da linguagem e seus tipos de token
palavrasReservadas = {
    "while": "laco",
    "if": "if",
    "else": "else",
    "int": "tipo",
    "integer": "tipo",
    "boolean": "tipo",
    "char": "tipo",
    "float": "tipo",
    "void": "tipo",
    "funcao": "funcao",
    "return": "return",
    "print": "print",
    "procedimento": "procedimento",
    "break": "auxLaco",
    "continue": "auxLaco",
    "true": "booleano",
    "false": "booleano",
}

# Conjunto dos tipos de tokens que representam identificadores (para rastreamento em tabela de símbolos)
IDENTIFIER_TOKEN_KINDS = frozenset({"idVariavel", "idFuncao", "idProcedimento"})


# Verifica se um lexema é um literal de caractere (entre aspas simples)
def _eh_literal_char(lexema: str) -> bool:
    return len(lexema) >= 3 and lexema[0] == "'" and lexema[-1] == "'"


# Classifica um lexema em um tipo de token
# Retorna: tipo de token (palavra-chave, identificador, constante, etc.)
def verificar_token(lexema: str, numero_linha: int, coluna: int) -> str:
    if lexema == "":
        return ""
    
    # Verifica se é uma palavra-chave reservada
    tok = palavrasReservadas.get(lexema)
    if tok:
        return tok
    
    # Verifica se é um identificador de variável (começa com "var")
    if len(lexema) >= 3 and lexema[:3] == "var":
        return "idVariavel"
    
    # Verifica se é um identificador de função (começa com "func")
    if len(lexema) >= 4 and lexema[:4] == "func":
        return "idFuncao"
    
    # Verifica se é um identificador de procedimento (começa com "proc")
    if len(lexema) >= 4 and lexema[:4] == "proc":
        return "idProcedimento"
    
    # Verifica se é um literal de caractere
    if _eh_literal_char(lexema):
        return "literalChar"
    
    # Tenta converter para inteiro
    try:
        int(lexema)
        return "constante"
    except ValueError:
        pass
    
    # Tenta converter para float
    try:
        float(lexema)
        return "literalFloat"
    except ValueError:
        pass
    
    # Se nenhuma classificação foi encontrada, é um erro léxico
    raise LexicalError(
        f"line {numero_linha} column {coluna}: invalid lexeme {lexema!r}"
    )


# Insere um novo token na tabela de tokens
# Também registra identificadores para a tabela de símbolos léxica
def inserir_token(
    lexema: str,
    tabela_de_tokens: pd.DataFrame,
    numero_da_linha: int,
    coluna: int,
    token: str = None,
    refs_lexicas: list = None,
    indice_stream: int = 0,
) -> int:
    if not lexema:
        return indice_stream
    
    # Se o tipo de token não foi especificado, classifica-o
    if token is None:
        token = verificar_token(lexema, numero_da_linha, coluna)
    
    # Insere a linha na tabela de tokens
    tabela_de_tokens.loc[len(tabela_de_tokens)] = [
        indice_stream,
        token,
        lexema,
        numero_da_linha,
        coluna,
    ]
    
    # Se o token é um identificador, registra-o para rastreamento semântico
    if refs_lexicas is not None and token in IDENTIFIER_TOKEN_KINDS:
        refs_lexicas.append(
            {
                "indice": indice_stream,
                "lexema": lexema,
                "linha": numero_da_linha,
                "coluna": coluna,
                "categoria": token,
            }
        )
    
    return indice_stream + 1


# Monta a tabela de símbolos léxica contendo apenas os identificadores encontrados
# Extrai: índice, categoria (tipo de identificador), lexema, linha, coluna
def montar_tabela_simbolos_lexica(tabela_de_tokens: pd.DataFrame) -> pd.DataFrame:
    if tabela_de_tokens.empty:
        return pd.DataFrame(
            columns=["Indice", "Categoria", "Lexema", "Linha", "Coluna"]
        )
    
    # Filtra tokens que são identificadores
    mask = tabela_de_tokens["Token"].isin(IDENTIFIER_TOKEN_KINDS)
    sub = tabela_de_tokens.loc[mask, ["Indice", "Token", "Lexema", "Linha", "Coluna"]].copy()
    
    # Renomeia "Token" para "Categoria" para clareza
    sub = sub.rename(columns={"Token": "Categoria"})
    return sub.reset_index(drop=True)