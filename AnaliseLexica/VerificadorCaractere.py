# ===============================================================================================
# VERIFICADORCARACTERE.PY - Utilitários para Análise Léxica
# ===============================================================================================
# Este módulo contém funções auxiliares para verificar e classificar caracteres e operadores
# durante a análise léxica (tokenização). Valida se um caractere é permitido na linguagem
# e identifica o tipo de operadores e símbolos especiais.
# ===============================================================================================

# Tipos de tokens - Caracteres permitidos pela linguagem
caracteres = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", 
    "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z",
    "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", 
    "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", 
    ";", "(", ")", "{", "}", " ", "\n", ">", "<",
    "=", "!", "+", "-", "*", "/", ",", ".", "'",
]

# Retorna lista de operadores relacionais permitidos
def getOperadoresRelacionais():
    return [">=", ">", "<", "<=", "!=", "=="]

# Retorna lista de operadores aritméticos permitidos
def getOperadoresAritmeticos():
    return ["+", "-", "*", "/"]


#################### Funcoes de verificacao de caracteres ####################

# Verifica se o caractere é válido e permitido pela linguagem
def ehCaractereValido(caractere):
    return caractere in caracteres

# Verifica se é espaço em branco ou quebra de linha (caracteres separadores)
def ehEspacoOuQuebraDeLinha(caractere):
    return (caractere == " ") or (caractere == "\n")

# Identifica se o lexema é um operador aritmético, atribuição ou vírgula
def identificarTipoAritmeticoAtribuicaoOuVirgula(lexema):
    if lexema == "=":
        return "atribuicao"
    elif lexema == ";":
        return "pontoEVirgula"
    elif lexema == ",":
        return "virgula"
    elif lexema in getOperadoresAritmeticos():
        return "operadorAritmetico"

# Verifica se o lexema é um operador relacional (>, <, >=, <=, ==, !=)
def identificarTipoOperadorRelacional(lexema):
    if lexema in getOperadoresRelacionais():
        return "operadorRelacional"
    raise ValueError(f"unsupported relational operator {lexema!r}")

# Verifica se o caractere é operador aritmético, atribuição ou vírgula
def ehAritmeticoAtribuicaoOuVirgula(caractere):
    if caractere == "=":
        return True
    elif caractere == ";" or caractere == ",":
        return True
    elif caractere in getOperadoresAritmeticos():
        return True
    return False

# Verifica se é parêntese, chaves ou ponto-e-vírgula (símbolos delimitadores)
def ehParenteseChavePontoEVirgula(caractere):
    return caractere in set("(){};")

# Retorna o nome do token para parênteses, chaves e ponto-e-vírgula
def traduzParenteseChaveOuPontoEVirgula(caractere):
    caracteres = {
        "(": "abreParentese",
        ")": "fechaParentese",
        "{": "abreChave",
        "}": "fechaChave",
        ";": "pontoEVirgula"
    }
    return caracteres.get(caractere)

# Identifica se é um operador de dois caracteres (>, <, =, !) e retorna o índice
def identificarAritmeticoOuAtribuicao(caractere, proximoCaractere, indice):
    # Verifica operadores relacionais que podem ter '=' acoplado (>=, <=)
    if (caractere == ">") or (caractere == "<"):
        return (indice + 1 if proximoCaractere == '=' else indice)

    # Verifica operadores de igualdade e desigualdade (==, !=)
    elif ((caractere == "=" or caractere == "!") and proximoCaractere == '='):
            return indice + 1
    
    else:
        return -1


# Identifica o tipo de operador lógico (igual ao operador relacional)
def identificarTipoOperadorLogico(lexema):
    return identificarTipoOperadorRelacional(lexema)