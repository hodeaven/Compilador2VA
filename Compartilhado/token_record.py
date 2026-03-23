# ===============================================================================================
# TOKEN_RECORD.PY - Representação de um Token
# ===============================================================================================
# Define a estrutura de dados para representar um token individual extraído durante
# a análise léxica. Um token é a unidade mínima significativa do código-fonte.
#
# Atributos:
# - kind: tipo de token (palavra-chave, identificador, constante, operador, etc)
# - lexeme: a sequência literal de caracteres que representa o token no código-fonte
# - line: número da linha onde o token aparece
# - column: número da coluna onde o token começa
# - value: valor semântico (opcional, usado em análise semântica)
# - index: índice global do token no fluxo de tokens
# ===============================================================================================

from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class TokenRecord:
    """Estrutura imutável (frozen) representando um token do código-fonte"""
    kind: str  # Tipo: "idVariavel", "constante", "while", "operadorAritmetico", etc
    lexeme: str  # Texto literal: "varX", "5", "while", "+", etc
    line: int  # Linha no código-fonte (1-indexed)
    column: int  # Coluna no código-fonte (1-indexed)
    value: Optional[Any] = None  # Valor semântico (ex: valor numérico de constante)
    index: int = -1  # Índice do token na sequência


# Cria um token especial de fim de arquivo (EOF)
# Usado como sentinela no final da lista de tokens para o parser
def eof_token(line: int = 0, column: int = 0, index: int = -1) -> TokenRecord:
    return TokenRecord("EOF", "", line, column, None, index)