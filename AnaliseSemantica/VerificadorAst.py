import os
import sys
from typing import List, Optional

import pandas as pd

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Compartilhado.arvore_sintatica import (
    BinaryExpr,
    BreakStmt,
    CallExpr,
    ContinueStmt,
    FuncCallStmt,
    FuncDecl,
    IfStmt,
    LiteralExpr,
    NameExpr,
    PrintStmt,
    ProcCallStmt,
    ProcDecl,
    Program,
    ReturnStmt,
    VarDecl,
    WhileStmt,
)
from Compartilhado.excecoes import SemanticError
from Compartilhado.tabela_escopo import Simbolo, TabelaDeSimbolos
from Compartilhado.tipos import CANONICAL_TYPES, display_type_name


class VerificadorAst:
    ARITH = frozenset({"+", "-", "*", "/"})
    REL = frozenset({">", "<", ">=", "<="})
    EQ = frozenset({"==", "!="})

    def __init__(self, lexical_symbol_table: Optional[pd.DataFrame] = None) -> None:
        self.tab = TabelaDeSimbolos()
        self._loop_depth = 0
        self._escopo_nome = "Global"
        self._pilha_escopo: List[str] = []
        self._linhas_tabela: List[dict] = []
        self._refs_lexicas: List[dict] = []
        self._lexical_symbol_table = lexical_symbol_table

    def definir_refs_lexicas(self, refs: List[dict]) -> None:
        self._refs_lexicas = list(refs)

    def _lexical_occurrence_hint(self, name: str) -> str:
        df = self._lexical_symbol_table
        if df is None or df.empty or "Lexema" not in df.columns:
            return ""
        rows = df[df["Lexema"] == name]
        if rows.empty:
            return ""
        lines = sorted({int(x) for x in rows["Linha"].tolist()})
        return f"; Encontrado na tabela de símbolos léxica nas linhas {lines}"

    def analisar(self, program: Program) -> pd.DataFrame:
        for st in program.body:
            self._visit_stmt_toplevel(st)
        return self._montar_dataframe()

    def _montar_dataframe(self) -> pd.DataFrame:
        cols = [
            "Token",
            "Lexema",
            "Tipo",
            "Linha",
            "Valor",
            "QtdParametros",
            "Variaveis",
            "TiposVariaveis",
            "Escopo",
        ]
        if not self._linhas_tabela:
            return pd.DataFrame(columns=cols)
        return pd.DataFrame(self._linhas_tabela)

    def _registrar_linha(
        self,
        token: str,
        lexema: str,
        tipo: str,
        linha: int,
        valor: str,
        qtd: int,
        variaveis: list,
        tipos_vars: list,
        escopo: str,
    ) -> None:
        self._linhas_tabela.append(
            {
                "Token": token,
                "Lexema": lexema,
                "Tipo": tipo,
                "Linha": linha,
                "Valor": valor,
                "QtdParametros": qtd,
                "Variaveis": variaveis,
                "TiposVariaveis": tipos_vars,
                "Escopo": escopo,
            }
        )

    def _visit_stmt_toplevel(self, st) -> None:
        if isinstance(st, VarDecl):
            self._visit_var_decl(st, self._escopo_nome)
        elif isinstance(st, FuncDecl):
            self._visit_func_decl(st)
        elif isinstance(st, ProcDecl):
            self._visit_proc_decl(st)
        elif isinstance(st, IfStmt):
            self._visit_if(st)
        elif isinstance(st, WhileStmt):
            self._visit_while(st)
        elif isinstance(st, PrintStmt):
            self._visit_print(st)
        elif isinstance(st, ProcCallStmt):
            self._visit_proc_call_stmt(st)
        elif isinstance(st, FuncCallStmt):
            self._visit_func_call_stmt(st)
        else:
            raise SemanticError(
                f"semantica linha {getattr(st, 'line', 0)}: comando invalido no escopo global"
            )

    def _visit_stmt(self, st, loop_depth: int) -> None:
        if isinstance(st, VarDecl):
            self._visit_var_decl(st, self._escopo_nome)
        elif isinstance(st, FuncDecl):
            self._visit_func_decl(st)
        elif isinstance(st, ProcDecl):
            self._visit_proc_decl(st)
        elif isinstance(st, IfStmt):
            self._visit_if(st)
        elif isinstance(st, WhileStmt):
            self._visit_while(st)
        elif isinstance(st, PrintStmt):
            self._visit_print(st)
        elif isinstance(st, ProcCallStmt):
            self._visit_proc_call_stmt(st)
        elif isinstance(st, FuncCallStmt):
            self._visit_func_call_stmt(st)
        elif isinstance(st, ReturnStmt):
            raise SemanticError(
                f"semantica linha {st.line}: return fora de funcao"
            )
        elif isinstance(st, BreakStmt):
            if loop_depth == 0:
                raise SemanticError(f"semantica linha {st.line}: break fora de laco")
        elif isinstance(st, ContinueStmt):
            if loop_depth == 0:
                raise SemanticError(
                    f"semantica linha {st.line}: continue fora de laco"
                )
        else:
            raise SemanticError(
                f"semantica linha {getattr(st, 'line', 0)}: comando nao suportado"
            )

    def _visit_var_decl(self, node: VarDecl, escopo: str) -> None:
        if node.type_name == "void":
            raise SemanticError(
                f"semantica linha {node.line}: variavel {node.name} nao pode ser void"
            )
        t_init = self._tipo_expr(node.initializer)
        if t_init != node.type_name:
            raise SemanticError(
                f"line {node.line}: type error: initializer has type {t_init}, "
                f"variable {node.name} is declared as {node.type_name}"
            )
        try:
            self.tab.definir(
                Simbolo(
                    node.name,
                    "variable",
                    node.type_name,
                    node.line,
                    node.column,
                )
            )
        except KeyError:
            raise SemanticError(
                f"semantica linha {node.line}: redefinicao de {node.name} no mesmo escopo"
            )
        valor = self._expr_para_texto(node.initializer)
        self._registrar_linha(
            "idVariavel",
            node.name,
            display_type_name(node.type_name),
            node.line,
            valor,
            0,
            [],
            [],
            escopo,
        )

    def _visit_func_decl(self, node: FuncDecl) -> None:
        if node.return_type not in CANONICAL_TYPES:
            raise SemanticError(
                f"semantica linha {node.line}: tipo de retorno invalido"
            )
        nomes_p = [p.name for p in node.params]
        if len(nomes_p) != len(set(nomes_p)):
            raise SemanticError(
                f"semantica linha {node.line}: parametros duplicados em {node.name}"
            )
        try:
            self.tab.definir(
                Simbolo(
                    node.name,
                    "function",
                    None,
                    node.line,
                    node.column,
                    return_type=node.return_type,
                    param_types=[p.type_name for p in node.params],
                    param_names=nomes_p,
                )
            )
        except KeyError:
            raise SemanticError(
                f"semantica linha {node.line}: redefinicao de {node.name} no mesmo escopo"
            )
        self._registrar_linha(
            "funcao",
            node.name,
            display_type_name(node.return_type),
            node.line,
            "NA",
            len(node.params),
            nomes_p,
            [display_type_name(p.type_name) for p in node.params],
            "NA",
        )
        self._pilha_escopo.append(node.name)
        self._escopo_nome = node.name
        self.tab.entrar_escopo()
        for p in node.params:
            try:
                self.tab.definir(
                    Simbolo(
                        p.name,
                        "param",
                        p.type_name,
                        p.line,
                        p.column,
                    )
                )
            except KeyError:
                raise SemanticError(
                    f"semantica linha {p.line}: redefinicao de parametro {p.name}"
                )
        if node.return_type == "void":
            for st in node.body:
                if isinstance(st, ReturnStmt):
                    raise SemanticError(
                        f"semantica linha {st.line}: return nao permitido em funcao void"
                    )
                self._visit_stmt(st, 0)
        else:
            for st in node.body:
                if isinstance(st, ReturnStmt):
                    tr = self._tipo_expr(st.value)
                    if tr != node.return_type:
                        raise SemanticError(
                            f"semantica linha {st.line}: retorno {tr} incompativel com {node.return_type}"
                        )
                else:
                    self._visit_stmt(st, 0)
        self.tab.sair_escopo()
        self._pilha_escopo.pop()
        self._escopo_nome = (
            self._pilha_escopo[-1] if self._pilha_escopo else "Global"
        )

    def _visit_proc_decl(self, node: ProcDecl) -> None:
        nomes_p = [p.name for p in node.params]
        if len(nomes_p) != len(set(nomes_p)):
            raise SemanticError(
                f"semantica linha {node.line}: parametros duplicados em {node.name}"
            )
        try:
            self.tab.definir(
                Simbolo(
                    node.name,
                    "procedure",
                    "void",
                    node.line,
                    node.column,
                    return_type="void",
                    param_types=[p.type_name for p in node.params],
                    param_names=nomes_p,
                )
            )
        except KeyError:
            raise SemanticError(
                f"semantica linha {node.line}: redefinicao de {node.name} no mesmo escopo"
            )
        self._registrar_linha(
            "procedimento",
            node.name,
            "NA",
            node.line,
            "NA",
            len(node.params),
            nomes_p,
            [display_type_name(p.type_name) for p in node.params],
            "NA",
        )
        self._pilha_escopo.append(node.name)
        self._escopo_nome = node.name
        self.tab.entrar_escopo()
        for p in node.params:
            try:
                self.tab.definir(
                    Simbolo(
                        p.name,
                        "param",
                        p.type_name,
                        p.line,
                        p.column,
                    )
                )
            except KeyError:
                raise SemanticError(
                    f"semantica linha {p.line}: redefinicao de parametro {p.name}"
                )
        for st in node.body:
            if isinstance(st, ReturnStmt):
                raise SemanticError(
                    f"semantica linha {st.line}: return em procedimento {node.name}"
                )
            self._visit_stmt(st, 0)
        self.tab.sair_escopo()
        self._pilha_escopo.pop()
        self._escopo_nome = (
            self._pilha_escopo[-1] if self._pilha_escopo else "Global"
        )

    def _visit_if(self, node: IfStmt) -> None:
        tc = self._tipo_expr(node.condition)
        if tc != "boolean":
            raise SemanticError(
                f"semantica linha {node.line}: condicao if deve ser boolean, obtido {tc}"
            )
        self.tab.entrar_escopo()
        for st in node.then_branch.statements:
            self._visit_stmt(st, self._loop_depth)
        self.tab.sair_escopo()
        if node.else_branch:
            self.tab.entrar_escopo()
            for st in node.else_branch.statements:
                self._visit_stmt(st, self._loop_depth)
            self.tab.sair_escopo()

    def _visit_while(self, node: WhileStmt) -> None:
        tc = self._tipo_expr(node.condition)
        if tc != "boolean":
            raise SemanticError(
                f"semantica linha {node.line}: condicao while deve ser boolean, obtido {tc}"
            )
        self._loop_depth += 1
        self.tab.entrar_escopo()
        for st in node.body.statements:
            self._visit_stmt(st, self._loop_depth)
        self.tab.sair_escopo()
        self._loop_depth -= 1

    def _visit_print(self, node: PrintStmt) -> None:
        t = self._tipo_expr(node.expr)
        if t not in ("integer", "boolean", "float", "char"):
            raise SemanticError(
                f"semantica linha {node.line}: print com tipo nao imprimivel {t}"
            )

    def _visit_proc_call_stmt(self, node: ProcCallStmt) -> None:
        alvo = self.tab.resolver(node.name)
        if alvo is None:
            raise SemanticError(
                f"semantica linha {node.line}: procedimento {node.name} nao declarado"
            )
        if alvo.kind != "procedure":
            raise SemanticError(
                f"semantica linha {node.line}: {node.name} nao e procedimento"
            )
        self._checar_chamada(alvo, node.args, node.line)
        vars_nomes = self._args_nomes(node.args)
        tipos = self._args_tipos(node.args)
        self._registrar_linha(
            "idProcedimento",
            node.name,
            "NA",
            node.line,
            "NA",
            len(node.args),
            vars_nomes,
            [display_type_name(x) for x in tipos],
            self._escopo_nome,
        )

    def _visit_func_call_stmt(self, node: FuncCallStmt) -> None:
        alvo = self.tab.resolver(node.name)
        if alvo is None:
            raise SemanticError(
                f"semantica linha {node.line}: funcao {node.name} nao declarada"
            )
        if alvo.kind != "function":
            raise SemanticError(
                f"semantica linha {node.line}: {node.name} nao e funcao"
            )
        if alvo.return_type != "void":
            raise SemanticError(
                f"semantica linha {node.line}: chamada de {node.name} com retorno deve ser usada em expressao"
            )
        self._checar_chamada(alvo, node.args, node.line)
        vars_nomes = self._args_nomes(node.args)
        tipos = self._args_tipos(node.args)
        self._registrar_linha(
            "idFuncao",
            node.name,
            "NA",
            node.line,
            "NA",
            len(node.args),
            vars_nomes,
            [display_type_name(x) for x in tipos],
            self._escopo_nome,
        )

    def _checar_chamada(self, alvo: Simbolo, args, linha: int) -> None:
        esp = alvo.param_types or []
        if len(args) != len(esp):
            raise SemanticError(
                f"semantica linha {linha}: numero de argumentos invalido para {alvo.name}"
            )
        for i, e in enumerate(args):
            ta = self._tipo_expr(e)
            if ta != esp[i]:
                raise SemanticError(
                    f"semantica linha {linha}: argumento {i + 1} tipo {ta}, esperado {esp[i]}"
                )

    def _tipo_expr(self, e):
        if isinstance(e, LiteralExpr):
            if e.type_name not in CANONICAL_TYPES:
                raise SemanticError(
                    f"semantica linha {e.line}: literal com tipo invalido"
                )
            return e.type_name
        if isinstance(e, NameExpr):
            s = self.tab.resolver(e.name)
            if s is None:
                hint = self._lexical_occurrence_hint(e.name)
                raise SemanticError(
                    f"line {e.line}: undeclared identifier {e.name!r}{hint}"
                )
            if s.kind not in ("variable", "param"):
                raise SemanticError(
                    f"line {e.line}: {e.name!r} is not a variable in this context"
                )
            return s.type_name
        if isinstance(e, CallExpr):
            s = self.tab.resolver(e.name)
            if s is None:
                raise SemanticError(
                    f"semantica linha {e.line}: funcao {e.name} nao declarada"
                )
            if s.kind != "function":
                raise SemanticError(
                    f"semantica linha {e.line}: {e.name} nao e funcao"
                )
            self._checar_chamada(s, e.args, e.line)
            if s.return_type == "void":
                raise SemanticError(
                    f"semantica linha {e.line}: funcao void {e.name} nao pode ser usada em expressao"
                )
            return s.return_type
        if isinstance(e, BinaryExpr):
            return self._tipo_binario(e)
        raise SemanticError(f"semantica: expressao desconhecida")

    def _tipo_binario(self, e: BinaryExpr) -> str:
        tl = self._tipo_expr(e.left)
        tr = self._tipo_expr(e.right)
        if e.op in self.ARITH:
            if tl != tr:
                raise SemanticError(
                    f"line {e.line}: type error: incompatible operands for {e.op!r}: "
                    f"{display_type_name(tl)} and {display_type_name(tr)}"
                )
            if tl not in ("integer", "float"):
                raise SemanticError(
                    f"line {e.line}: type error: operator {e.op!r} is not defined for {display_type_name(tl)}"
                )
            return tl
        if e.op in self.REL:
            if tl != tr:
                raise SemanticError(
                    f"line {e.line}: type error: cannot compare {display_type_name(tl)} "
                    f"and {display_type_name(tr)} with {e.op!r}"
                )
            if tl not in ("integer", "float"):
                raise SemanticError(
                    f"line {e.line}: type error: relational operator {e.op!r} is not defined for {display_type_name(tl)}"
                )
            return "boolean"
        if e.op in self.EQ:
            if tl != tr:
                raise SemanticError(
                    f"line {e.line}: type error: equality {e.op!r} requires the same type, "
                    f"got {display_type_name(tl)} and {display_type_name(tr)}"
                )
            if tl == "void":
                raise SemanticError(
                    f"line {e.line}: type error: void is not allowed in equality"
                )
            return "boolean"
        raise SemanticError(f"semantica linha {e.line}: operador {e.op} desconhecido")

    def _expr_para_texto(self, e) -> str:
        if isinstance(e, LiteralExpr):
            if e.type_name == "char":
                return "'" + str(e.value) + "'"
            return str(e.value)
        if isinstance(e, NameExpr):
            return e.name
        if isinstance(e, CallExpr):
            partes = [self._expr_para_texto(a) for a in e.args]
            return e.name + "(" + ",".join(partes) + ")"
        if isinstance(e, BinaryExpr):
            return (
                self._expr_para_texto(e.left)
                + e.op
                + self._expr_para_texto(e.right)
            )
        return ""

    def _args_nomes(self, args) -> list:
        out = []
        for a in args:
            if isinstance(a, NameExpr):
                out.append(a.name)
            elif isinstance(a, LiteralExpr):
                out.append(str(a.value))
            else:
                out.append(self._expr_para_texto(a))
        return out

    def _args_tipos(self, args) -> list:
        return [self._tipo_expr(a) for a in args]


def analisar_ast(
    program: Program,
    refs_lexicas: Optional[List[dict]] = None,
    lexical_symbol_table: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    v = VerificadorAst(lexical_symbol_table=lexical_symbol_table)
    if refs_lexicas is not None:
        v.definir_refs_lexicas(refs_lexicas)
    return v.analisar(program)