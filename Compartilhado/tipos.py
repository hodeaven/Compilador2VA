# ===============================================================================================
# TIPOS.PY - Normalização de Nomes de Tipos
# ===============================================================================================
# Define os tipos válidos da linguagem e funções para normalizar/converter nomes de tipos.
# 
# Tipos canônicos (nomes padronizados internamente):
# - integer: números inteiros
# - boolean: valores verdadeiro/falso
# - char: caractere simples
# - float: números com ponto flutuante
# - void: sem retorno (para funções/procedimentos)
#
# Sinônimos aceitos (variações de nomes):
# - "int" é aceito como sinônimo para "integer"
# ===============================================================================================

# Tipos canônicos válidos da linguagem (nome padrão interno)
CANONICAL_TYPES = frozenset({"boolean", "char", "integer", "float", "void"})


# Normaliza um nome de tipo para seu formato canônico
# Entrada: nome do tipo como aparece no código-fonte (ex: "int", "boolean")
# Saída: nome canônico padronizado (ex: "integer", "boolean")
def normalize_type_name(lexeme: str) -> str:
    # Mapeamento de sinônimos para nomes canônicos
    m = {
        "int": "integer",  # "int" é sinônimo para "integer"
        "integer": "integer",
        "boolean": "boolean",
        "char": "char",
        "float": "float",
        "void": "void",
    }
    if lexeme not in m:
        raise ValueError(lexeme)
    return m[lexeme]


# Converte um tipo canônico para seus nomes de exibição preferido
# Entrada: tipo canônico (ex: "integer")
# Saída: nome de exibição preferido (ex: "int")
def display_type_name(canonical: str) -> str:
    # Para exibição, "integer" é mostrado como "int"
    if canonical == "integer":
        return "int"
    # Os outros tipos usam seu nome canônico
    return canonical