# 📐 FORMALISMO DA GRAMÁTICA

> Documento formal que especifica a sintaxe da linguagem de programação compilada pelo compilador.

---

## 1. NOTAÇÃO E CONVENÇÕES

### 1.1 Notação Utilizada

Este documento utiliza **notação Extended Backus-Naur Form (EBNF)** para especificar a gramática:

| Símbolo | Significado | Exemplo |
|---------|-------------|---------|
| `::=` | Definição (regra de produção) | `<bloco> ::= <statement>` |
| `\|` | Alternativa (OU) | `<tipo> ::= "int" \| "float"` |
| `"..."` | Terminal (literal) | `"if"`, `"("`, `";"` |
| `<...>` | Não-terminal (variável) | `<bloco>`, `<expressao>` |
| `ε` | Epsilon (vazio/nada) | `<else> ::= ... \| ε` |
| `+` | Uma ou mais repetições | `<letra>+` = 1 ou mais letras |
| `*` | Zero ou mais repetições | `<item>*` = 0 ou mais itens |
| `?` | Opcional (0 ou 1) | `<expr>?` = 0 ou 1 expressão |

### 1.2 Classificação da Gramática

- **Tipo**: Gramática Livre de Contexto (Context-Free Grammar - CFG)
- **Classe Chomsky**: Tipo 2
- **Parser**: Recursive Descent Parser
- **Associatividade**: Esquerda-associativa para operadores binários

---

## 2. SÍMBOLOS TERMINAIS (TOKENS)

### 2.1 Palavras-Chave

```
"if"           "else"          "while"         "break"         "continue"
"print"        "funcao"        "procedimento"  "return"        "int"
"boolean"      "true"          "false"
```

### 2.2 Operadores

#### Aritméticos
```
"+"    "-"    "*"    "/"
```

#### Relacionais (Lógicos)
```
"=="   "!="   ">"    ">="   "<"    "<="
```

#### Atribuição
```
"="
```

### 2.3 Delimitadores

```
"("    ")"    "{"    "}"    ";"    ","
```

### 2.4 Identificadores

| Tipo | Prefixo | Exemplo | Regra |
|------|---------|---------|-------|
| Variável | `var` | `varX`, `varCount` | `var` + (letra\|dígito)⁺ |
| Função | `func` | `funcSum`, `funcAvg` | `func` + (letra\|dígito)⁺ |
| Procedimento | `proc` | `procPrint`, `procSort` | `proc` + (letra\|dígito)⁺ |

### 2.5 Literais

```
<dígito> ::= "0" | "1" | "2" | ... | "9"
<letra-maiuscula> ::= "A" | "B" | ... | "Z"
<letra-minuscula> ::= "a" | "b" | ... | "z"
<booleano> ::= "true" | "false"
<constante> ::= <dígito>+
<char-literal> ::= "'" <caractere> "'"
```

---

## 3. SÍMBOLOS NÃO-TERMINAIS E PRODUÇÕES

### 3.1 Programa e Blocos

```bnf
<programa> ::= <bloco> EOF

<bloco> ::= <declaracao-variavel>
          | <comando-if>
          | <comando-enquanto>
          | <declaracao-funcao>
          | <declaracao-procedimento>
          | <chamada-procedimento>
          | <comando-impressao>
          | <desvio-incondicional>
```

**Descrição**: Um bloco é uma sequência de statements (declarações, comandos, etc).

### 3.2 Variáveis

```bnf
<declaracao-variavel> ::= <variavel> ";"

<variavel> ::= <especificador-tipo> <identificador-variavel> <atribuicao-variavel>

<especificador-tipo> ::= "int" | "boolean"

<identificador-variavel> ::= "var" (<letra-maiuscula> | <letra-minuscula> | <digito>)+

<atribuicao-variavel> ::= "=" <expressao>
```

**Exemplo**:
```
int varX = 5 ;
boolean varFlag = true ;
```

### 3.3 Controle de Fluxo - Condicional

```bnf
<comando-if> ::= "if" "(" <expressao> ")" "{" <bloco> "}" <else>

<else> ::= "else" "{" <bloco> "}" | ε
```

**Descrição**: Condicional se-senão, onde o "senão" é opcional.

**Exemplo**:
```
if (varX > 5) {
    print varX ;
}
else {
    print "X é menor ou igual a 5" ;
}
```

### 3.4 Controle de Fluxo - Repetição

```bnf
<comando-enquanto> ::= "while" "(" <expressao> ")" "{" <bloco> <desvio-incondicional> "}"

<desvio-incondicional> ::= "break" ";" | "continue" ";" | ε
```

**Descrição**: Loop while com suporte a break e continue opcionais.

**Exemplo**:
```
while (varX < 10) {
    print varX ;
    varX = varX + 1 ;
}
```

### 3.5 Impressão

```bnf
<comando-impressao> ::= "print" (<constante> | <identificador-variavel>) ";"
```

**Descrição**: Imprime uma constante ou o valor de uma variável.

**Exemplo**:
```
print 42 ;
print varX ;
```

### 3.6 Funções

```bnf
<declaracao-funcao> ::= "funcao" <especificador-tipo> <identificador-funcao> 
                        "(" <lista-parametros> ")" 
                        "{" <bloco> "return" <valor-retorno> ";" "}"

<identificador-funcao> ::= "func" (<letra-maiuscula> | <letra-minuscula> | <digito>)+

<valor-retorno> ::= <identificador-variavel> | <constante> | <booleano>
```

**Descrição**: Função tipada que retorna um valor do tipo especificado.

**Exemplo**:
```
funcao int funcSum(int varA, int varB) {
    int varResult = varA + varB ;
    return varResult ;
}
```

### 3.7 Procedimentos

```bnf
<declaracao-procedimento> ::= "procedimento" <identificador-procedimento> 
                              "(" <lista-parametros> ")" 
                              "{" <bloco> "}"

<identificador-procedimento> ::= "proc" (<letra-maiuscula> | <letra-minuscula> | <digito>)+

<chamada-procedimento> ::= <identificador-procedimento> "(" <lista-argumentos> ")" ";"
```

**Descrição**: Procedimento sem retorno (void).

**Exemplo**:
```
procedimento procPrintMessage(int varMsg) {
    print varMsg ;
}

procPrintMessage(42) ;
```

### 3.8 Expressões

#### Expressão Geral

```bnf
<expressao> ::= <expressao-logica>
              | <expressao-aritmetica>
              | <chamada-funcao>
              | <booleano>
              | <identificador-variavel>
              | <constante>
```

#### Expressões Lógicas (Relacionais)

```bnf
<expressao-logica> ::= <termo> <operador-logico> <termo>

<operador-logico> ::= "==" | "!=" | ">" | ">=" | "<" | "<="

<termo> ::= <identificador-variavel> | <constante>
```

**Exemplo**:
```
varX > 5
varY == 10
varFlag != true
```

#### Expressões Aritméticas

```bnf
<expressao-aritmetica> ::= <fator> <operadores-aritmeticos>

<operadores-aritmeticos> ::= <operador-aritmetico> <fator> <operadores-aritmeticos> | ε

<operador-aritmetico> ::= "+" | "-" | "*" | "/"

<fator> ::= <identificador-variavel> | <constante> | "(" <expressao> ")"
```

**Exemplo**:
```
varX + 5
varY * 2 + 3
(varA + varB) * varC
```

#### Chamada de Função

```bnf
<chamada-funcao> ::= <identificador-funcao> "(" <lista-argumentos> ")"

<lista-argumentos> ::= <expressao> <outros-argumentos> | ε

<outros-argumentos> ::= "," <lista-argumentos> | ε
```

**Exemplo**:
```
funcSum(varX, 5)
funcSum(funcSum(2, 3), 4)
```

### 3.9 Parâmetros

```bnf
<lista-parametros> ::= <declaracao-parametro> <outros-parametros> | ε

<declaracao-parametro> ::= <especificador-tipo> <identificador-variavel>

<outros-parametros> ::= "," <lista-parametros> | ε
```

**Exemplo**:
```
funcao int funcSum(int varA, int varB) { ... }
procedimento procPrint(int varX, boolean varFlag) { ... }
```

---

## 4. HIERARQUIA DE PRECEDÊNCIA DE OPERADORES

### 4.1 Precedência (do maior para menor)

| Precedência | Operador | Tipo | Associatividade |
|-------------|----------|------|-----------------|
| 1 (máxima) | `( )` | Parênteses | N/A |
| 2 | `*` `/` | Multiplicativo | Esquerda |
| 3 | `+` `-` | Aditivo | Esquerda |
| 4 | `<` `<=` `>` `>=` | Relacional | Esquerda |
| 5 | `==` `!=` | Igualdade | Esquerda |
| 6 (mínima) | `=` | Atribuição | Direita |

### 4.2 Exemplos de Precedência

```
2 + 3 * 4       = 2 + (3 * 4) = 14
a > b == c      = (a > b) == c
x = y = 5       = x = (y = 5)
(a + b) * c     força precedência com parênteses
```

---

## 5. EXEMPLOS DE DERIVAÇÃO

### 5.1 Derivação: Atribuição Simples

```
<programa>
  → <bloco>
  → <declaracao-variavel>
  → <variavel> ";"
  → <especificador-tipo> <identificador-variavel> "=" <expressao> ";"
  → "int" "varX" "=" <constante> ";"
  → "int" "varX" "=" "5" ";"

Resultado: int varX = 5 ;
```

### 5.2 Derivação: Expressão Aritmética

```
<expressao-aritmetica>
  → <fator> <operadores-aritmeticos>
  → "varX" <operador-aritmetico> <fator> <operadores-aritmeticos>
  → "varX" "+" <constante> <operador-aritmetico> <fator> <operadores-aritmeticos>
  → "varX" "+" "3" "*" <constante> ε
  → "varX" "+" "3" "*" "2"

Resultado: varX + 3 * 2
Avaliação: varX + (3 * 2)  [precedência]
```

### 5.3 Derivação: Instrução If

```
<comando-if>
  → "if" "(" <expressao> ")" "{" <bloco> "}" <else>
  → "if" "(" <expressao-logica> ")" "{" <comando-impressao> "}" "else" "{" <comando-impressao> "}"
  → "if" "(" "varX" ">" "5" ")" "{" "print" "10" ";" "}" "else" "{" "print" "0" ";" "}"

Resultado:
if (varX > 5) {
    print 10 ;
}
else {
    print 0 ;
}
```

### 5.4 Derivação: Declaração de Função

```
<declaracao-funcao>
  → "funcao" <especificador-tipo> <identificador-funcao> "(" <lista-parametros> ")" 
    "{" <bloco> "return" <valor-retorno> ";" "}"
  → "funcao" "int" "funcSum" "(" <declaracao-parametro> "," <declaracao-parametro> ")"
    "{" <declaracao-variavel> "return" <valor-retorno> ";" "}"
  → "funcao" "int" "funcSum" "(" "int" "varA" "," "int" "varB" ")"
    "{" "int" "varResult" "=" <expressao> ";" "return" "varResult" ";" "}"

Resultado:
funcao int funcSum(int varA, int varB) {
    int varResult = varA + varB ;
    return varResult ;
}
```

---

## 6. ANÁLISE DA GRAMÁTICA

### 6.1 Tipo de Gramática

- **LL(1)**: Não é LL(1) devido a ambiguidades em algumas produções
- **LR(1)**: Sim, pode ser reconhecida por parser LR(1)
- **Tipo Chomsky**: Tipo 2 (Livre de Contexto)

### 6.2 Ambiguidades Detectadas

#### Problema 1: Ambiguidade de "else"

```cpp
if (a > 0) {
    if (b < 5) {
        print 1 ;
    }
}
else {
    print 2 ;
}
```

**Questão**: O `else` pertence ao primeiro ou segundo `if`?

**Resolução**: Aplicar regra **"else-matching"** (else mais próximo)
- O `else` sempre se liga ao `if` mais próximo não-emparelhado
- Neste caso, o `else` pertence ao **primeiro `if`** (pois o segundo já tem bloco sem else)

#### Problema 2: Ambiguidade de Expressões Aritméticas

```
2 + 3 * 4
```

**Questão**: `(2 + 3) * 4 = 20` ou `2 + (3 * 4) = 14`?

**Resolução**: 
- Definir tabela de precedência clara
- `*` e `/` têm precedência sobre `+` e `-`
- Resultado correto: `2 + (3 * 4) = 14`

#### Problema 3: Ambiguidade de Booleanos em Expressão

```
expressao = true
```

**Questão**: É uma atribuição de booleano ou uma expressão lógica?

**Resolução**: Contexto determina:
- Em `<atribuicao-variavel>`: é um valor a atribuir
- Em `<expressao>`: é uma expressão booleana

### 6.3 Resolução de Conflitos

| Conflito | Resolução |
|----------|-----------|
| **Shift/Reduce** | Usar precedência de operadores |
| **Reduce/Reduce** | Rearranjar produções para eliminar ambiguidade |
| **Else-Matching** | Else liga-se ao if mais próximo |
| **Parênteses** | Forçam agrupamento de subexpressões |

---

## 7. ESTRUTURA DE UM PROGRAMA VÁLIDO

### 7.1 Formato Geral

```
<programa> ::= <bloco> EOF
```

Um programa consiste em um ou mais statements (blocos), encerrado por EOF.

### 7.2 Programa Exemplo Completo

```java
// Variáveis globais
int varX = 10 ;
int varY = 20 ;
boolean varFlag = true ;

// Função
funcao int funcSum(int varA, int varB) {
    int varResult = varA + varB ;
    return varResult ;
}

// Procedimento
procedimento procPrint(int varMsg) {
    print varMsg ;
}

// Corpo principal - sequência de statements
int varSum = funcSum(varX, varY) ;
print varSum ;

if (varSum > 25) {
    print 1 ;
}
else {
    print 0 ;
}

while (varX < 100) {
    varX = varX + 1 ;
    if (varX == 50) {
        break ;
    }
}

procPrint(varX) ;
```

### 7.3 Restrições Semânticas (Verificadas na Análise Semântica)

1. **Declaração**: Toda variável usada deve ser declarada
2. **Tipos**: Operações devem ser compatíveis com tipos
3. **Escopo**: Variáveis acessáveis apenas em seu escopo
4. **Funções**: Número/tipo de argumentos deve coincidir com parâmetros
5. **Retorno**: Função deve retornar valor do tipo correto
6. **Fluxo**: `break` e `continue` apenas dentro de loops

---

## 8. MAPA DE NÃO-TERMINAIS

```
Hierarquia de Parsing:

<programa>
├── <bloco>
│   ├── <declaracao-variavel>
│   ├── <comando-if>
│   │   └── <expressao>
│   ├── <comando-enquanto>
│   │   └── <expressao>
│   ├── <declaracao-funcao>
│   │   └── <bloco>
│   │       └── <return>
│   ├── <declaracao-procedimento>
│   │   └── <bloco>
│   └── <comando-impressao>
│
└── <expressao>
    ├── <expressao-logica>
    ├── <expressao-aritmetica>
    ├── <chamada-funcao>
    └── <booleano>
```

---

## 9. REGRAS IMPORTANTES

### 9.1 Identificadores

```
variável:      var + (letra | dígito)+     Exemplo: varX, varCount
função:        func + (letra | dígito)+    Exemplo: funcSum, funcAvg
procedimento:  proc + (letra | dígito)+    Exemplo: procPrint, procSort
```

### 9.2 Tipos Suportados

```
int                 Inteiro (32-bit)
boolean             Booleano (true/false)
```

### 9.3 Palavras-Chave Reservadas

```
if, else, while, break, continue, print, 
funcao, procedimento, return, int, boolean, 
true, false, var, func, proc
```

---

## 10. VALIDAÇÃO E CONFORMIDADE

### 10.1 Checklist de Conformidade

- [ ] Programa começa com um `<bloco>`
- [ ] Todas as variáveis usadas foram declaradas
- [ ] Tipos em expressões são compatíveis
- [ ] Funções retornam tipo correto
- [ ] Parâmetros de chamadas coincidem com definições
- [ ] `break` e `continue` estão em loops
- [ ] Identificadores seguem convenção (var, func, proc)
- [ ] Delimitadores estão balanceados: `()`, `{}`, `;;`

### 10.2 Mensagens de Erro Esperadas

| Erro | Mensagem |
|------|----------|
| Caractere inválido | `line X column Y: undefined character` |
| Syntax inválida | `sintaxe linha X coluna Y: comando inesperado` |
| Variável não declarada | `semantic error: undefined variable` |
| Tipo incompatível | `semantic error: type mismatch` |
| Função não existe | `semantic error: undefined function` |

---

## 11. EXTENSÕES FUTURAS POSSÍVEIS

### 11.1 Operadores Adicionais

```
&&    Lógico AND
||    Lógico OR
!     Lógico NOT
%     Módulo
```

### 11.2 Estruturas de Dados

```
array           Vetores/Arrays
struct          Estruturas de dados
```

### 11.3 Controle de Fluxo Avançado

```
switch-case     Seleção múltipla
do-while        Loop com teste no final
for             Loop tradicional
```

### 11.4 Tipos Adicionais

```
float           Números decimais
double          Dupla precisão
char            Caractere único
string          Strings/Textos
```

---

## 12. REFERÊNCIAS

- **Livro Base**: "Compilers: Principles, Techniques, and Tools" (Dragon Book)
- **Notação**: Extended Backus-Naur Form (EBNF)
- **Parser Type**: Recursive Descent
- **Gramática**: Livre de Contexto (Type 2 Chomsky)

---

## APÊNDICE A: BNF Formal Completo

```bnf
<programa> ::= <bloco> EOF

<bloco> ::= <declara cao-variavel>
          | <comando-if>
          | <comando-enquanto>
          | <declaracao-funcao>
          | <declaracao-procedimento>
          | <chamada-procedimento>
          | <comando-impressao>
          | <desvio-incondicional>

<declaracao-variavel> ::= <variavel> ";"
<variavel> ::= <especificador-tipo> <identificador-variavel> "=" <expressao>
<especificador-tipo> ::= "int" | "boolean"
<identificador-variavel> ::= "var" (<letra-maiuscula> | <letra-minuscula> | <digito>)+
<atribuicao-variavel> ::= "=" <expressao>

<comando-if> ::= "if" "(" <expressao> ")" "{" <bloco> "}" <else>
<else> ::= "else" "{" <bloco> "}" | ε

<comando-enquanto> ::= "while" "(" <expressao> ")" "{" <bloco> <desvio-incondicional> "}"
<desvio-incondicional> ::= "break" ";" | "continue" ";" | ε

<comando-impressao> ::= "print" (<constante> | <identificador-variavel>) ";"

<declaracao-funcao> ::= "funcao" <especificador-tipo> <identificador-funcao> 
                        "(" <lista-parametros> ")" 
                        "{" <bloco> "return" <valor-retorno> ";" "}"
<identificador-funcao> ::= "func" (<letra-maiuscula> | <letra-minuscula> | <digito>)+
<valor-retorno> ::= <identificador-variavel> | <constante> | <booleano>

<declaracao-procedimento> ::= "procedimento" <identificador-procedimento> 
                              "(" <lista-parametros> ")" 
                              "{" <bloco> "}"
<identificador-procedimento> ::= "proc" (<letra-maiuscula> | <letra-minuscula> | <digito>)+
<chamada-procedimento> ::= <identificador-procedimento> "(" <lista-argumentos> ")" ";"

<expressao> ::= <expressao-logica> | <expressao-aritmetica> | <chamada-funcao> 
              | <booleano> | <identificador-variavel> | <constante>
<expressao-logica> ::= <termo> <operador-logico> <termo>
<termo> ::= <identificador-variavel> | <constante>
<operador-logico> ::= "==" | "!=" | ">" | ">=" | "<" | "<="

<expressao-aritmetica> ::= <fator> <operadores-aritmeticos>
<operadores-aritmeticos> ::= <operador-aritmetico> <fator> <operadores-aritmeticos> | ε
<operador-aritmetico> ::= "+" | "-" | "*" | "/"
<fator> ::= <identificador-variavel> | <constante> | "(" <expressao> ")"

<chamada-funcao> ::= <identificador-funcao> "(" <lista-argumentos> ")"
<lista-argumentos> ::= <expressao> <outros-argumentos> | ε
<outros-argumentos> ::= "," <lista-argumentos> | ε

<lista-parametros> ::= <declaracao-parametro> <outros-parametros> | ε
<declaracao-parametro> ::= <especificador-tipo> <identificador-variavel>
<outros-parametros> ::= "," <lista-parametros> | ε

<booleano> ::= "true" | "false"
<constante> ::= <digito>+
<digito> ::= "0" | "1" | ... | "9"
<letra-maiuscula> ::= "A" | "B" | ... | "Z"
<letra-minuscula> ::= "a" | "b" | ... | "z"
```

---

**Documento versão 1.0 - Março 2026**
