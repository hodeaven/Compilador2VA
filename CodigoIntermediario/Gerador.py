# ===============================================================================================
# GERADOR.PY - FASE 4: Geração de Código Intermediário (Código de 3 Endereços)
# ===============================================================================================
# Este módulo traduz a tabela de tokens em código intermediário. O "código de 3 endereços"
# é uma representação intermediária entre o código-fonte e o código de máquina.
#
# Características do código de 3 endereços:
# - Instruções simples: operação com até 2 operandos
# - Labels para fluxo de controle (if, while, goto)
# - Chamadas de função/procedimento com lista de parâmetros
#
# Exemplo: expr "a = b + c" vira:
#   t1 = b + c
#   a = t1
#
# Processo:
# 1. Percorre tokens e agrupa em blocos (funções, loops, procedimentos)
# 2. Traduz cada bloco em código intermediário
# 3. Gera labels para desvios (if/while) e inverte condições para effciência
# 4. Escreve em arquivo "CodigoIntermediario.txt"
# ===============================================================================================

# Gera o código intermediário do programa
# Entrada: tabela de tokens da análise léxica
# Saída: arquivo "CodigoIntermediario.txt" com código em 3 endereços
def gerarCodigoIntermediario(tabelaDeTokens):
    linha = ""  # Buffer para acumular statements na mesma linha
    qtdLabel = 0  # Contador de labels gerados (usado para if/while)
    ultimaPosicaoLida = -1  # Rastreia última posição processada

    arquivo = open("./CodigoIntermediario.txt", "w")

    # Processa cada token da tabela
    for posicao in range(len(tabelaDeTokens)):
        # Pula tokens já processados em blocos (funções, loops, etc)
        if ultimaPosicaoLida >= posicao:
            continue

        # CASO: Terminadores de statement e delimitadores de bloco
        if tabelaDeTokens["Token"][posicao] == "pontoEVirgula" or tabelaDeTokens["Token"][posicao] == "abreChave" or tabelaDeTokens["Token"][posicao] == "fechaChave":
            linha += tabelaDeTokens["Lexema"][posicao] + "\n"
            arquivo.write(linha)
            linha = ""
            continue

        # CASO: Loops (while)
        elif tabelaDeTokens["Token"][posicao] == "laco":
            qtdLabel += 1
            info = gerarBlocoLaco(arquivo, tabelaDeTokens, posicao, qtdLabel)
            ultimaPosicaoLida = info[0]
            qtdLabel = info[1]
            linha = info[2]
            continue

        # CASO: Declarações de funções
        elif tabelaDeTokens["Token"][posicao] == "funcao":
            info = gerarBlocoDeclaracaoFuncao(arquivo, tabelaDeTokens, posicao, qtdLabel)
            ultimaPosicaoLida = info[0]
            qtdLabel = info[1]
            continue
    
        # CASO: Chamadas de funções
        elif tabelaDeTokens["Token"][posicao] == "idFuncao":
            info = gerarBlocoChamadaFuncao(arquivo, tabelaDeTokens, posicao, qtdLabel, linha)
            ultimaPosicaoLida = info[0]
            qtdLabel = info[1]
            linha = info[2]
            continue

        # CASO: Declarações de procedimentos
        elif tabelaDeTokens["Token"][posicao] == "procedimento":
            info = gerarBlocoDeclaracaoProcedimento(arquivo, tabelaDeTokens, posicao, qtdLabel)
            ultimaPosicaoLida = info[0]
            qtdLabel = info[1]
            continue

        # CASO: Chamadas de procedimentos
        elif tabelaDeTokens["Token"][posicao] == "idProcedimento":
            info = gerarBlocoChamadaProcedimento(arquivo, tabelaDeTokens, posicao, qtdLabel, linha)
            ultimaPosicaoLida = info[0]
            qtdLabel = info[1]
            linha = info[2]
            continue

        # CASO: Tokens normais (identificadores, constantes, operadores)
        linha += tabelaDeTokens["Lexema"][posicao] + " "


# Gera código intermediário para uma declaração de função
# Função começa com label "funcao:" e termina com "EndFunc;"
def gerarBlocoDeclaracaoFuncao(arquivo, tabelaDeTokens, posicao, qtdLabel):
    abreChave = 0
    fechaChave = 0
    buffer = ""

    # Processa tokens até fechar a definição da função
    for j in range(posicao, len(tabelaDeTokens)):
        if tabelaDeTokens["Token"][j] == "idFuncao":
            # Escreve label e marcador de início da função
            buffer = tabelaDeTokens["Lexema"][j] + ":\nBeginFunc;\n"
            arquivo.write(buffer)
            buffer = ""
        elif tabelaDeTokens["Token"][j] == "abreChave":
            abreChave += 1

        # Processa corpo da função
        if abreChave > 0:
            if tabelaDeTokens["Token"][j] == "pontoEVirgula":
                buffer += tabelaDeTokens["Lexema"][j] + "\n"
            elif tabelaDeTokens["Token"][j] == "fechaChave":
                fechaChave += 1
                # Se chaves estão balanceadas, função terminou
                if abreChave == fechaChave:
                    if tabelaDeTokens["Lexema"][j] != '}':
                        buffer += tabelaDeTokens["Lexema"][j] + " "
                    buffer += "EndFunc;\n"
                    arquivo.write(buffer)
                    break
            elif tabelaDeTokens["Token"][j] != "abreChave":
                buffer += tabelaDeTokens["Lexema"][j] + " "
                arquivo.write(buffer)
                buffer = ""

    return j, qtdLabel


# Gera código intermediário para uma chamada de função
# Formato: param arg1; param arg2; call funcao, numArgs;
def gerarBlocoChamadaFuncao(arquivo, tabelaDeTokens, posicao, qtdLabel, linha):
    posicaoInicioArgumentos = posicao + 2  # Pula "funcao" e "("
    posicaoAposArgumentos = -1
    argumentos = []
    qtdArgumentos = 0
    buffer = linha + "call " + tabelaDeTokens["Lexema"][posicao] + ", "
    
    # Coleta argumentos até fechar parênteses
    for j in range(posicaoInicioArgumentos, len(tabelaDeTokens)):
        if tabelaDeTokens["Token"][j] == "fechaParentese":
            posicaoAposArgumentos = j + 1
            break
        elif tabelaDeTokens["Token"][j] == "idVariavel":
            argumentos.append(tabelaDeTokens["Lexema"][j])
            qtdArgumentos += 1
    
    # Escreve parâmetros em ordem reversa (convenção de passagem)
    buffer += str(qtdArgumentos) + ";\n"
    for j in range((len(argumentos)-1), -1, -1):
        arquivo.write("param " + argumentos[j] + "\n")
    arquivo.write(buffer)
    linha = ""

    return posicaoAposArgumentos, qtdLabel, linha


# Gera código intermediário para uma declaração de procedimento
# Procedimento é como função mas sem retorno (comença com "BeginProc;", termina com "EndProc;")
def gerarBlocoDeclaracaoProcedimento(arquivo, tabelaDeTokens, posicao, qtdLabel):
    posicaoProximoToken = 0
    abreChave = 0
    fechaChave = 0
    ultimaPosicaoProcessada = -1
    
    # Encontra o nome do procedimento e abre seu corpo
    for j in range(posicao, len(tabelaDeTokens)):
        if tabelaDeTokens["Token"][j] == "idProcedimento":
            # Escreve label e marcador de início do procedimento
            linha = tabelaDeTokens["Lexema"][j] + ":\nBeginProc;\n"
            arquivo.write(linha)
            linha = ""
        elif tabelaDeTokens["Token"][j] == "abreChave":
            posicaoProximoToken = j + 1
            ultimaPosicaoProcessada = j
            abreChave += 1
            break
    
    # Processa corpo do procedimento
    for j in range(posicaoProximoToken, len(tabelaDeTokens)):
        if ultimaPosicaoProcessada >= j:
            continue

        if tabelaDeTokens["Token"][j] == "pontoEVirgula" or tabelaDeTokens["Token"][j] == "abreChave" or tabelaDeTokens["Token"][j] == "fechaChave":
            if tabelaDeTokens["Token"][j] == "abreChave":
                abreChave += 1
            if tabelaDeTokens["Token"][j] == "fechaChave":
                fechaChave += 1
                # Chaves balanceadas = procedimento terminou
                if abreChave <= fechaChave:
                    ultimaPosicaoProcessada = j
                    linha1 = "EndProc;\n"
                    arquivo.write(linha1)
                    linha1 = ""
                    break
            linha += tabelaDeTokens["Lexema"][j] + "\n"
            arquivo.write(linha)
            linha = ""
            ultimaPosicaoProcessada = j
            continue

        elif tabelaDeTokens["Token"][j] == "laco":
            qtdLabel+= 1
            ultimaPosicaoProcessada, qtdLabel = gerarBlocoLaco(arquivo, tabelaDeTokens, j, qtdLabel)
            continue
        
        linha += tabelaDeTokens["Lexema"][j] + " "
    return ultimaPosicaoProcessada, qtdLabel

            
# Gera código intermediário para uma chamada de procedimento
# Similar a chamada de função (sem retorno)
def gerarBlocoChamadaProcedimento(arquivo, tabelaDeTokens, posicao, qtdLabel, linha):
    posicaoInicioArgumentos = posicao + 2  # Pula "procedimento" e "("
    posicaoAposArgumentos = -1
    argumentos = []
    qntParametros = 0
    buffer = linha + "call " + tabelaDeTokens["Lexema"][posicao] + ", "
    
    # Coleta argumentos
    for j in range(posicaoInicioArgumentos, len(tabelaDeTokens)):
        if tabelaDeTokens["Token"][j] == "fechaParentese":
            posicaoAposArgumentos = j + 1
            break
        elif tabelaDeTokens["Token"][j] == "idVariavel":
            argumentos.append(tabelaDeTokens["Lexema"][j])
            qntParametros += 1
    
    # Escreve parâmetros em ordem reversa
    buffer += str(qntParametros) + ";\n"
    for j in range((len(argumentos)-1), -1, -1):
        arquivo.write("param " + argumentos[j] + "\n")
    arquivo.write(buffer)
    linha = ""

    return posicaoAposArgumentos, qtdLabel, linha


# Gera código intermediário para um loop while
# Cria labels e inverte a condição para usar goto (otimização)
# Formato:
#   _L1: if (condicao_invertida) goto _L2
#        corpo do loop
#   goto _L1
#   _L2:
def gerarBlocoLaco(arquivo, tabelaDeTokens, posicao, qtdLabel):
    aux = -1
    label1 = "_L" + str(qtdLabel)  # Label do início do loop
    linha = label1 + ": if "
    condicao = ""
    
    # Coleta a condição do while e inverte-a
    for j in range(posicao + 2, len(tabelaDeTokens)):
        if tabelaDeTokens["Token"][j] == "fechaParentese":
            aux = j + 1
            break

        if tabelaDeTokens["Token"][j] == "operadorRelacional":
            # Inverte operador para sair do loop (!condicao)
            condicao += inverterOperador(tabelaDeTokens["Lexema"][j])
            continue

        condicao += tabelaDeTokens["Lexema"][j] + " "

    # Label para onde ir se condição for verdadeira (saída do loop)
    qtdLabel += 1
    label2 = "_L" + str(qtdLabel)
    condicao += "goto " + label2 + "\n"

    linha += condicao
    arquivo.write(linha)
    linha = ""
    
    abreChave = 1
    fechaChave = 0
    flag = False

    # Processa corpo do loop
    for j in range(aux + 1, len(tabelaDeTokens)):
        if aux >= j:
            continue
        
        if tabelaDeTokens["Token"][j] == "pontoEVirgula" or tabelaDeTokens["Token"][j] == "abreChave" or tabelaDeTokens["Token"][j] == "fechaChave":
            if tabelaDeTokens["Token"][j] == "abreChave":
                abreChave += 1
            if tabelaDeTokens["Token"][j] == "fechaChave":
                fechaChave += 1
                # Chaves balanceadas = loop terminou
                if abreChave <= fechaChave:
                    aux = j
                    flag = True
                    # Volta ao início do loop
                    linha1 = "goto " + label1
                    arquivo.write(linha1)
                    linha1 = ""
                    break
            linha += tabelaDeTokens["Lexema"][j] + "\n"
            arquivo.write(linha)
            linha = ""
            aux = j
            continue
        elif tabelaDeTokens["Token"][j] == "laco":
            qtdLabel+= 1
            aux, qtdLabel = gerarBlocoLaco(arquivo, tabelaDeTokens, j, qtdLabel)
            continue

        elif tabelaDeTokens["Token"][j] == "funcao":
            info = gerarBlocoDeclaracaoFuncao(arquivo, tabelaDeTokens, j, qtdLabel)
            aux = info[0]
            qtdLabel = info[1]
            continue
    
        elif tabelaDeTokens["Token"][j] == "idFuncao":
            info = gerarBlocoChamadaFuncao(arquivo, tabelaDeTokens, j, qtdLabel, linha)
            aux = info[0]
            qtdLabel = info[1]
            linha = info[2]
            continue

        elif tabelaDeTokens["Token"][j] == "procedimento":
            info = gerarBlocoDeclaracaoProcedimento(arquivo, tabelaDeTokens, j, qtdLabel)
            aux = info[0]
            qtdLabel = info[1]
            continue

        elif tabelaDeTokens["Token"][j] == "idProcedimento":
            info = gerarBlocoChamadaProcedimento(arquivo, tabelaDeTokens, j, qtdLabel, linha)
            aux = info[0]
            qtdLabel = info[1]
            linha = info[2]
            continue
        
        linha += tabelaDeTokens["Lexema"][j] + " "

    # Escreve label de saída do loop
    linha = "\n" + label2 + ":"
    arquivo.write(linha)
    linha = ""
    
    if flag:
        return aux, qtdLabel, linha
    else:
        return len(tabelaDeTokens) - 1, qtdLabel, linha


# Inverte um operador relacional para uso em condições invertidas
# Usado para transformar "while (a > b)" em "if (a <= b) goto saída"
def inverterOperador(operador):
    if operador == ">":
        return "<= "  # > se torna <=
    elif operador == "<":
        return ">= "  # < se torna >=
    elif operador == ">=":
        return "< "   # >= se torna <
    elif operador == "<=":
        return "> "   # <= se torna >
    elif operador == "==":
        return "!= "  # == se torna !=
    elif operador == "!=":
        return "== "  # != se torna ==