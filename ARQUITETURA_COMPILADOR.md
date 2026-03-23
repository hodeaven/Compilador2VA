# 📋 ARQUITETURA DO COMPILADOR

> Este documento descreve a estrutura e funcionamento do compilador implementado em Python.

## 🎯 Visão Geral

Este é um **compilador didático** completo que implementa as **4 fases principais** de um compilador:

```
Código-Fonte → [Léxica] → Tokens → [Sintática] → AST → [Semântica] → Símbolos → [Intermediária] → Código 3-End.
```

---

## 📂 Estrutura de Arquivos

### 📍 Raiz
- **Main.py** - Orquestrador principal que executa as 4 fases

### 📁 AnaliseLexica/
Implementa a **FASE 1: Análise Léxica (Tokenização)**

- **AnalisadorLexico.py** - Lê código caractere por caractere e agrupa em tokens
- **ManipuladorTabelaToken.py** - Gerencia a tabela de tokens, classifica lexemas
- **VerificadorCaractere.py** - Utilitários para validar caracteres e operadores

**Saída**: Tabela de tokens com tipo, lexema, linha, coluna

---

### 📁 AnaliseSintatica/
Implementa a **FASE 2: Análise Sintática (Parser)**

- **AnalisadorSintatico.py** - Coordena a análise sintática
- **ParserAst.py** - Constrói a Árvore de Sintaxe Abstrata (AST) a partir dos tokens
- **ManipuladorTabelaSimbolos.py** - Gerencia escopos de variáveis
- **UnicidadeDeNomes.py** - Valida nomes únicos de identificadores
- **VerificadorRegras.py** - Valida regras da gramática

**Saída**: AST representando a estrutura hierárquica do programa

---

### 📁 AnaliseSemantica/
Implementa a **FASE 3: Análise Semântica**

- **AnalisadorSemantico.py** - Coordena a análise semântica
- **VerificadorAst.py** - Percorre a AST e valida:
  - ✓ Declaração: identificadores foram declarados?
  - ✓ Tipos: expressões têm tipos compatíveis?
  - ✓ Escopos: identificadores estão no escopo correto?
  - ✓ Funções: argumentos coincidem com parâmetros?
  - ✓ Fluxo de controle: break/continue estão em loops?
- **VerificadorDeRegras.py** - Valida regras semânticas específicas

**Saída**: Tabela de símbolos validada com tipos, escopos e categorias

---

### 📁 CodigoIntermediario/
Implementa a **FASE 4: Geração de Código Intermediário**

- **Gerador.py** - Gera código em forma de **3-endereços** (código intermediário)
- **Tradutor.py** - Traduz tokens em instruções intermediárias
- **TresEnderecos.py** - Define o formato de código de 3 endereços

**Formato do Código de 3 Endereços**:
```
t1 = b + c          # Operação com no máximo 2 operandos
a = t1              # Atribuição simples
label1: if ...      # Labels para fluxo de controle
goto label2         # Desvios (if/while)
call funcao, 2      # Chamadas de função
param arg1          # Passagem de parâmetros
BeginFunc           # Marcadores de funções
EndFunc
```

**Saída**: Arquivo `CodigoIntermediario.txt` com código em 3-endereços

---

### 📁 Compartilhado/
Módulos compartilhados entre as fases

- **token_record.py** - Estrutura `TokenRecord` (kind, lexeme, line, column, value, index)
- **tipos.py** - Normalização de tipos (int→integer, boolean, char, float, void)
- **arvore_sintatica.py** - Classes que compõem a AST (Program, VarDecl, FuncDecl, etc)
- **tabela_escopo.py** - Tabela de símbolos que rastreia escopos
- **excecoes.py** - Exceções customizadas (LexicalError, ParseError, SemanticError)

---

## 🔄 Fluxo de Execução

```python
if __name__ == "__main__":
    # 1. ANÁLISE LÉXICA
    tabela_de_tokens = lex.realizarAnaliseLexica(codigo)
    # Output: Dataframe com tokens
    
    # 2. ANÁLISE SINTÁTICA  
    ast = sint.realizarAnaliseSintatica(tabela_de_tokens)
    # Output: Árvore de sintaxe abstrata
    
    # 3. ANÁLISE SEMÂNTICA
    tabela_de_simbolos = semantico.realizarAnaliseSemantica(ast, tabela_de_tokens)
    # Output: Tabela de símbolos validada
    
    # 4. CÓDIGO INTERMEDIÁRIO
    # (código de 3-endereços é gerado em arquivo)
```

---

## 🏗️ Exemplo de Transformação

### Código-Fonte
```python
int varX = 5;
int varY = varX + 3;
```

### Fase 1: Análise Léxica
```
| Token         | Lexema | Linha | Coluna | 
|---|---|---|---|
| tipo          | int    | 1     | 1      |
| idVariavel    | varX   | 1     | 5      |
| atribuicao    | =      | 1     | 10     |
| constante     | 5      | 1     | 12     |
| pontoEVirgula | ;      | 1     | 13     |
| ... (resto)   |        |       |        |
```

### Fase 2: Análise Sintática (AST)
```
Program
  └─ VarDecl
      ├─ type: "integer"
      ├─ name: "varX"
      └─ init: LiteralExpr(5)
  
  └─ VarDecl
      ├─ type: "integer"
      ├─ name: "varY"
      └─ init: BinaryExpr("+")
          ├─ left: NameExpr("varX")
          └─ right: LiteralExpr(3)
```

### Fase 3: Análise Semântica
```
| Lexema | Categoria      | Tipo      | Escopo | Linha | Coluna |
|---|---|---|---|---|---|
| varX   | idVariavel     | integer   | global | 1     | 5      |
| varY   | idVariavel     | integer   | global | 2     | 5      |
```

### Fase 4: Código Intermediário
```
int varX = 5 ;
int varY = varX + 3 ;
```

---

## 🔐 Tipos Suportados

| Tipo     | Nome Canônico | Sinônimos | Descrição                |
|---|---|---|---|
| integer  | integer       | int       | Números inteiros         |
| float    | float         | -         | Números com ponto flutuant|
| boolean  | boolean       | -         | Verdadeiro/Falso         |
| char     | char          | -         | Caractere simples        |
| void     | void          | -         | Sem retorno              |

---

## 🎲 Palavras-Chave da Linguagem

| Palabra     | Uso                      |
|---|---|
| `int`, `float`, `boolean`, `char` | Declaração de tipo |
| `void`      | Função sem retorno       |
| `funcao`    | Declaração de função     |
| `procedimento` | Declaração de procedimento (sem retorno) |
| `return`    | Retornar valor           |
| `if`        | Condicional              |
| `else`      | Alternativa              |
| `while`     | Loop                     |
| `break`     | Sair de loop             |
| `continue`  | Próxima iteração         |
| `print`     | Imprimir na saída        |

---

## ⚡ Operadores

### Aritméticos
`+`, `-`, `*`, `/`

### Relacionais
`>`, `<`, `>=`, `<=`, `==`, `!=`

### Atribuição
`=`

### Delimitadores
`(`, `)`, `{`, `}`, `;`, `,`

---

## 📊 Tratamento de Erros

Cada fase pode gerar específicas:

1. **LexicalError** - Caractere inválido, literal malformado, etc
2. **ParseError** - Sintaxe inválida, token inesperado, etc
3. **SemanticError** - Tipo incompatível, variável não declarada, etc

---

## 🧪 Como Executar

```bash
# Executa a compilação completa
python Main.py

# Entrada esperada: CodigoDeExemplo.txt
# Saída: 
#   1. Exibição de todas as fases (console)
#   2. Arquivo CodigoIntermediario.txt (código 3-endereços)
```

---

## 📚 Algoritmos Principais

### Análise Léxica
- **Autômato de estados** para reconhecer tokens
- Leitura caractere por caractere com lookahead
- Tratamento de operadores multi-caractere (>=, <=, ==, !=)

### Análise Sintática
- **Parser descendente recursivo** (Recursive Descent Parser)
- Reconhecimento de gramática livre de contexto
- Construção bottom-up da AST

### Análise Semântica
- **Travessia em profundidade (DFS)** da AST
- Tabela de símbolos com escopos aninhados
- Verificação de tipos contextual

### Geração de Código
- Mapeamento 1:1 de construtos para instruções 3-endereços
- Geração de **labels e gotos** para fluxo de controle
- **Inversão de condições** para otimização (while → if invertido + goto)

---

## 🎓 Aprendizado

Este compilador implementa conceitos fundamentais:

- ✅ Análise léxica e tokenização
- ✅ Parsing e AST
- ✅ Tabelas de símbolos e escopos
- ✅ Verificação semântica e de tipos
- ✅ Código intermediário
- ✅ Tratamento de erros com localização (linha/coluna)

---

## 📖 Referências

- Dragon Book: "Compilers: Principles, Techniques, and Tools"
- Engineering a Compiler (Cooper & Torczon)
- Crafting Interpreters (Nystrom)

