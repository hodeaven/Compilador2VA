# ===============================================================================================
# ANALISADORLEXICO.PY - FASE 1: Análise Léxica (Tokenização)
# ===============================================================================================
# A análise léxica é a primeira fase do compilador. Ela lê o código-fonte caractere por
# caractere e agrupa caracteres em "tokens" (unidades significativas como palavras-chave,
# identificadores, operadores, etc).
#
# Processo:
# 1. Percorre cada linha do código
# 2. Valida que todos os caracteres são permitidos
# 3. Agrupa caracteres em lexemas (sequências contínuas de caracteres relacionados)
# 4. Classifica cada lexema em um tipo de token
# 5. Armazena tokens em uma tabela com tipo, lexema, linha e coluna
#
# Saída: Tabela de tokens que será consumida pela análise sintática
# ===============================================================================================

import os
import sys

import pandas as pd

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import ManipuladorTabelaToken as manipulador
import VerificadorCaractere as verificador
from Compartilhado.excecoes import LexicalError


# Realiza a análise léxica do código-fonte
# Entrada: objeto iterável com as linhas do código (ex: arquivo aberto)
# Saída: DataFrame com tabela de tokens + tabela de símbolos léxica (identificadores)
def realizarAnaliseLexica(codigo):
    # Lista para armazenar referências de identificadores encontrados (para análise semântica)
    refs_lexicas = []
    
    # Tabela de tokens: cada linha contém um token e suas informações
    tabela_de_tokens = pd.DataFrame(
        columns=["Indice", "Token", "Lexema", "Linha", "Coluna"]
    )
    
    # Índice que rastreia a posição global do token no fluxo
    indice_stream = 0

    # Função auxiliar para inserir um lexema acumulado como um token
    def flush(lexema, start_col, linha_atual):
        nonlocal indice_stream
        if not lexema:
            return
        indice_stream = manipulador.inserir_token(
            lexema,
            tabela_de_tokens,
            linha_atual,
            start_col,
            None,
            refs_lexicas,
            indice_stream,
        )

    # Processa cada linha do código-fonte
    numero_da_linha_atual = 0
    for linha in codigo:
        numero_da_linha_atual += 1
        i = 0
        qtd_caracteres = len(linha)
        lexema = ""  # Lexema sendo acumulado
        start_col = 1  # Coluna inicial do lexema atual
        
        # Processa cada caractere da linha
        while i < qtd_caracteres:
            caractere = linha[i]
            coluna = i + 1
            
            # Valida se o caractere é permitido pela linguagem
            if not verificador.ehCaractereValido(caractere):
                raise LexicalError(
                    f"linha {numero_da_linha_atual} coluna {coluna}: Erro: caractere indefinido {caractere!r}"
                )

            # CASO 1: Literal de caractere (entre aspas simples)
            if caractere == "'":
                flush(lexema, start_col, numero_da_linha_atual)
                lexema = ""
                # Valida o formato: ' + um caractere + '
                if i + 2 >= qtd_caracteres:
                    raise LexicalError(
                        f"linha {numero_da_linha_atual} coluna {coluna}: Erro: literal de caractere incompleto"
                    )
                interno = linha[i + 1]
                fecha = linha[i + 2]
                if fecha != "'":
                    raise LexicalError(
                        f"linha {numero_da_linha_atual} coluna {coluna}: Erro: literal de caractere inválido"
                    )
                texto = "'" + interno + "'"
                indice_stream = manipulador.inserir_token(
                    texto,
                    tabela_de_tokens,
                    numero_da_linha_atual,
                    coluna,
                    "literalChar",
                    refs_lexicas,
                    indice_stream,
                )
                i += 3
                continue

            # CASO 2: Espaço em branco ou quebra de linha (separadores)
            if verificador.ehEspacoOuQuebraDeLinha(caractere):
                flush(lexema, start_col, numero_da_linha_atual)
                lexema = ""
                i += 1
                continue

            # CASO 3: Parênteses, chaves ou ponto-e-vírgula (símbolos delimitadores)
            if verificador.ehParenteseChavePontoEVirgula(caractere):
                flush(lexema, start_col, numero_da_linha_atual)
                lexema = ""
                token = verificador.traduzParenteseChaveOuPontoEVirgula(caractere)
                indice_stream = manipulador.inserir_token(
                    caractere,
                    tabela_de_tokens,
                    numero_da_linha_atual,
                    coluna,
                    token,
                    refs_lexicas,
                    indice_stream,
                )
                i += 1
                continue

            # CASO 4: Operadores relacionais (>, <, >=, <=, ==, !=) ou atribuição (=)
            if (
                (i + 1) < qtd_caracteres
                and verificador.identificarAritmeticoOuAtribuicao(
                    caractere, linha[i + 1], i
                )
                != -1
            ):
                novo_indice = verificador.identificarAritmeticoOuAtribuicao(
                    caractere, linha[i + 1], i
                )
                if lexema == "":
                    # Operador de 2 caracteres (>=, <=, ==, !=)
                    if novo_indice != i:
                        lexema_dois = caractere + linha[i + 1]
                        token = verificador.identificarTipoOperadorRelacional(
                            lexema_dois
                        )
                        indice_stream = manipulador.inserir_token(
                            lexema_dois,
                            tabela_de_tokens,
                            numero_da_linha_atual,
                            coluna,
                            token,
                            refs_lexicas,
                            indice_stream,
                        )
                        i += 2
                    # Operador de 1 caractere (>, <, =)
                    else:
                        lexema_um = caractere
                        if lexema_um == "=":
                            token = (
                                verificador.identificarTipoAritmeticoAtribuicaoOuVirgula(
                                    lexema_um
                                )
                            )
                        else:
                            token = verificador.identificarTipoOperadorRelacional(
                                lexema_um
                            )
                        indice_stream = manipulador.inserir_token(
                            lexema_um,
                            tabela_de_tokens,
                            numero_da_linha_atual,
                            coluna,
                            token,
                            refs_lexicas,
                            indice_stream,
                        )
                        i += 1
                    continue
                # Se há lexema acumulado, finaliza-o antes do operador
                flush(lexema, start_col, numero_da_linha_atual)
                lexema = caractere
                start_col = coluna
                token = verificador.identificarTipoOperadorLogico(lexema)
                indice_stream = manipulador.inserir_token(
                    lexema,
                    tabela_de_tokens,
                    numero_da_linha_atual,
                    start_col,
                    token,
                    refs_lexicas,
                    indice_stream,
                )
                lexema = ""
                i += 1
                continue

            # CASO 5: Operadores aritméticos (+, -, *, /), atribuição (=) ou vírgula (,)
            if verificador.ehAritmeticoAtribuicaoOuVirgula(caractere):
                flush(lexema, start_col, numero_da_linha_atual)
                lexema = ""
                token = verificador.identificarTipoAritmeticoAtribuicaoOuVirgula(
                    caractere
                )
                indice_stream = manipulador.inserir_token(
                    caractere,
                    tabela_de_tokens,
                    numero_da_linha_atual,
                    coluna,
                    token,
                    refs_lexicas,
                    indice_stream,
                )
                i += 1
                continue

            # CASO 6: Compõe o lexema (palavras-chave, identificadores, números)
            if lexema == "":
                start_col = coluna
            lexema = lexema + caractere
            i += 1

        # Ao final da linha, insere qualquer lexema pendente
        if lexema:
            flush(lexema, start_col, numero_da_linha_atual)

    # Anexa a tabela de símbolos léxica (identificadores) aos atributos do DataFrame
    tabela_de_tokens.attrs["refs_lexicas"] = refs_lexicas
    tabela_de_tokens.attrs["tabela_simbolos_lexica"] = (
        manipulador.montar_tabela_simbolos_lexica(tabela_de_tokens)
    )
    
    return tabela_de_tokens