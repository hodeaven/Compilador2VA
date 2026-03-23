# ===============================================================================================
# ANALISADORSEMANTICO.PY - FASE 3: Análise Semântica
# ===============================================================================================
# A análise semântica é a terceira fase do compilador. Ela recebe a AST da análise sintática
# e realiza verificações semânticas (não apenas sintáticas).
#
# Verificações realizadas:
# 1. Declaração: Todo identificador usado foi declarado?
# 2. Tipos: As expressões têm tipos compatíveis? (ex: int + int = int)
# 3. Escopos: Identificadores estão no escopo correto?
# 4. Funcões/Procedimentos: Argumentos coincidem com parâmetros?
# 5. Fluxo de Controle: break/continue estão dentro de loops?
# 6. Retornos: return em funções retorna o tipo correto?
#
# Saída: Tabela de símbolos validada (tipos, escopos, uso de identificadores)
# ===============================================================================================

import os
import sys

import pandas as pd

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from VerificadorAst import analisar_ast


# Realiza a análise semântica da AST
# Entrada: AST da análise sintática + tokens originais (para rastreamento de erros)
# Saída: DataFrame com tabela de símbolos (identificadores validados com tipos e escopos)
def realizarAnaliseSemantica(ast, tabela_de_tokens=None) -> pd.DataFrame:
    refs = []
    lexical_df = None
    
    # Extrai referências de identificadores e tabela de símbolos léxica se disponível
    if tabela_de_tokens is not None:
        refs = getattr(tabela_de_tokens, "attrs", {}).get("refs_lexicas") or []
        lexical_df = getattr(tabela_de_tokens, "attrs", {}).get(
            "tabela_simbolos_lexica"
        )
    
    # Analisa a AST e constrói/valida tabela de símbolos
    return analisar_ast(
        ast,
        refs if refs else None,
        lexical_df,
    )