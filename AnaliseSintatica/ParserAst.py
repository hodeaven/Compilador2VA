import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Compartilhado.arvore_sintatica import (
    BinaryExpr,
    Block,
    BreakStmt,
    CallExpr,
    ContinueStmt,
    FuncCallStmt,
    FuncDecl,
    IfStmt,
    LiteralExpr,
    NameExpr,
    Param,
    PrintStmt,
    ProcCallStmt,
    ProcDecl,
    Program,
    ReturnStmt,
    VarDecl,
    WhileStmt,
)
from Compartilhado.excecoes import ParseError
from Compartilhado.tipos import normalize_type_name
from Compartilhado.token_record import TokenRecord, eof_token


class ParserAst:
    def __init__(self, tokens: list) -> None:
        self._tokens = list(tokens)
        if not self._tokens or self._tokens[-1].kind != "EOF":
            last = self._tokens[-1] if self._tokens else None
            li = getattr(last, "line", 0) if last else 0
            ci = getattr(last, "column", 0) if last else 0
            ii = (getattr(last, "index", -1) + 1) if last else 0
            self._tokens.append(eof_token(li, ci, ii))
        self._i = 0

    def _current(self) -> TokenRecord:
        return self._tokens[self._i]

    def _advance(self) -> TokenRecord:
        t = self._current()
        if self._i < len(self._tokens) - 1:
            self._i += 1
        return t

    def _expect_kind(self, kind: str) -> TokenRecord:
        t = self._current()
        if t.kind != kind:
            raise ParseError(
                f"sintaxe linha {t.line} coluna {t.column}: esperado {kind}, obtido {t.kind} ({t.lexeme!r})"
            )
        return t

    def _peek(self, offset: int = 1) -> TokenRecord:
        j = self._i + offset
        if j >= len(self._tokens):
            return eof_token()
        return self._tokens[j]

    def parse_program(self) -> Program:
        body = []
        while self._current().kind != "EOF":
            body.append(self._parse_statement())
        return Program(body)

    def _parse_statement(self):
        t = self._current()
        if t.kind == "tipo":
            return self._parse_var_decl()
        if t.kind == "if":
            return self._parse_if()
        if t.kind == "laco":
            return self._parse_while()
        if t.kind == "funcao":
            return self._parse_func_decl()
        if t.kind == "procedimento":
            return self._parse_proc_decl()
        if t.kind == "idProcedimento":
            return self._parse_proc_call_stmt()
        if t.kind == "idFuncao" and self._peek().kind == "abreParentese":
            return self._parse_func_call_stmt()
        if t.kind == "print":
            self._advance()
            e = self._parse_expr_flat()
            self._expect_kind("pontoEVirgula")
            self._advance()
            return PrintStmt(e, t.line, t.column)
        if t.kind == "return":
            return self._parse_return_stmt()
        if t.kind == "auxLaco":
            self._advance()
            self._expect_kind("pontoEVirgula")
            self._advance()
            if t.lexeme == "break":
                return BreakStmt(t.line, t.column)
            if t.lexeme == "continue":
                return ContinueStmt(t.line, t.column)
            raise ParseError(f"sintaxe linha {t.line}: auxLaco invalido {t.lexeme!r}")
        raise ParseError(
            f"sintaxe linha {t.line} coluna {t.column}: comando inesperado {t.kind} ({t.lexeme!r})"
        )

    def _parse_block(self) -> Block:
        self._expect_kind("abreChave")
        self._advance()
        stmts = []
        while self._current().kind != "fechaChave":
            stmts.append(self._parse_statement())
        self._expect_kind("fechaChave")
        self._advance()
        return Block(stmts)

    def _parse_var_decl(self) -> VarDecl:
        tt = self._current()
        self._expect_kind("tipo")
        self._advance()
        type_name = normalize_type_name(tt.lexeme)
        nt = self._current()
        self._expect_kind("idVariavel")
        self._advance()
        self._expect_kind("atribuicao")
        self._advance()
        init = self._parse_expr_flat()
        self._expect_kind("pontoEVirgula")
        self._advance()
        return VarDecl(type_name, nt.lexeme, init, nt.line, nt.column)

    def _parse_func_decl(self) -> FuncDecl:
        ft = self._current()
        self._expect_kind("funcao")
        self._advance()
        rt = self._current()
        self._expect_kind("tipo")
        self._advance()
        return_type = normalize_type_name(rt.lexeme)
        nt = self._current()
        self._expect_kind("idFuncao")
        self._advance()
        self._expect_kind("abreParentese")
        self._advance()
        params = self._parse_param_list()
        self._expect_kind("fechaParentese")
        self._advance()
        if return_type == "void":
            body = self._parse_void_func_body()
        else:
            body = self._parse_func_body()
        return FuncDecl(return_type, nt.lexeme, params, body, nt.line, nt.column)

    def _parse_proc_decl(self) -> ProcDecl:
        pt = self._current()
        self._expect_kind("procedimento")
        self._advance()
        nt = self._current()
        self._expect_kind("idProcedimento")
        self._advance()
        self._expect_kind("abreParentese")
        self._advance()
        params = self._parse_param_list()
        self._expect_kind("fechaParentese")
        self._advance()
        body = self._parse_proc_body()
        return ProcDecl(nt.lexeme, params, body, nt.line, nt.column)

    def _parse_param_list(self) -> list:
        if self._current().kind == "fechaParentese":
            return []
        params = []
        while True:
            tt = self._current()
            self._expect_kind("tipo")
            self._advance()
            pn = self._current()
            self._expect_kind("idVariavel")
            self._advance()
            params.append(
                Param(normalize_type_name(tt.lexeme), pn.lexeme, pn.line, pn.column)
            )
            if self._current().kind == "virgula":
                self._advance()
                continue
            break
        return params

    def _parse_func_body(self) -> list:
        self._expect_kind("abreChave")
        self._advance()
        stmts = []
        while self._current().kind != "fechaChave":
            if self._current().kind == "return":
                stmts.append(self._parse_return_stmt())
                break
            stmts.append(self._parse_statement())
        if self._current().kind != "fechaChave":
            raise ParseError(
                f"sintaxe linha {self._current().line}: esperado }} apos return"
            )
        self._expect_kind("fechaChave")
        self._advance()
        return stmts

    def _parse_void_func_body(self) -> list:
        self._expect_kind("abreChave")
        self._advance()
        stmts = []
        while self._current().kind != "fechaChave":
            stmts.append(self._parse_statement())
        self._expect_kind("fechaChave")
        self._advance()
        return stmts

    def _parse_proc_body(self) -> list:
        self._expect_kind("abreChave")
        self._advance()
        stmts = []
        while self._current().kind != "fechaChave":
            stmts.append(self._parse_statement())
        self._expect_kind("fechaChave")
        self._advance()
        return stmts

    def _parse_return_stmt(self) -> ReturnStmt:
        rt = self._current()
        self._expect_kind("return")
        self._advance()
        val = self._parse_expr_flat()
        self._expect_kind("pontoEVirgula")
        self._advance()
        return ReturnStmt(val, rt.line, rt.column)

    def _parse_if(self) -> IfStmt:
        it = self._current()
        self._expect_kind("if")
        self._advance()
        self._expect_kind("abreParentese")
        self._advance()
        cond = self._parse_expr_flat()
        self._expect_kind("fechaParentese")
        self._advance()
        then_b = self._parse_block()
        else_b = None
        if self._current().kind == "else":
            self._advance()
            else_b = self._parse_block()
        return IfStmt(cond, then_b, else_b, it.line, it.column)

    def _parse_while(self) -> WhileStmt:
        wt = self._current()
        self._expect_kind("laco")
        self._advance()
        self._expect_kind("abreParentese")
        self._advance()
        cond = self._parse_expr_flat()
        self._expect_kind("fechaParentese")
        self._advance()
        body = self._parse_block()
        return WhileStmt(cond, body, wt.line, wt.column)

    def _parse_proc_call_stmt(self) -> ProcCallStmt:
        nt = self._current()
        self._expect_kind("idProcedimento")
        self._advance()
        self._expect_kind("abreParentese")
        self._advance()
        args = self._parse_arg_list()
        self._expect_kind("fechaParentese")
        self._advance()
        self._expect_kind("pontoEVirgula")
        self._advance()
        return ProcCallStmt(nt.lexeme, args, nt.line, nt.column)

    def _parse_func_call_stmt(self) -> FuncCallStmt:
        nt = self._current()
        self._expect_kind("idFuncao")
        self._advance()
        self._expect_kind("abreParentese")
        self._advance()
        args = self._parse_arg_list()
        self._expect_kind("fechaParentese")
        self._advance()
        self._expect_kind("pontoEVirgula")
        self._advance()
        return FuncCallStmt(nt.lexeme, args, nt.line, nt.column)

    def _parse_arg_list(self) -> list:
        if self._current().kind == "fechaParentese":
            return []
        args = []
        while True:
            args.append(self._parse_expr_flat())
            if self._current().kind == "virgula":
                self._advance()
                continue
            break
        return args

    def _parse_expr_flat(self):
        left = self._parse_primary()
        while self._current().kind in ("operadorAritmetico", "operadorRelacional"):
            op_t = self._current()
            self._advance()
            right = self._parse_primary()
            left = BinaryExpr(op_t.lexeme, left, right, left.line, left.column)
        return left

    def _parse_primary(self):
        t = self._current()
        if t.kind == "constante":
            self._advance()
            v = int(t.lexeme)
            return LiteralExpr(v, "integer", t.line, t.column)
        if t.kind == "literalFloat":
            self._advance()
            v = float(t.lexeme)
            return LiteralExpr(v, "float", t.line, t.column)
        if t.kind == "literalChar":
            self._advance()
            inner = t.lexeme[1:-1]
            if len(inner) == 1:
                ch = inner
            elif inner == "\\'":
                ch = "'"
            elif inner == "\\\\":
                ch = "\\"
            else:
                ch = inner[:1] if inner else ""
            return LiteralExpr(ch, "char", t.line, t.column)
        if t.kind == "booleano":
            self._advance()
            v = t.lexeme == "true"
            return LiteralExpr(v, "boolean", t.line, t.column)
        if t.kind == "idVariavel":
            self._advance()
            return NameExpr(t.lexeme, t.line, t.column)
        if t.kind == "idFuncao":
            nt = self._advance()
            self._expect_kind("abreParentese")
            self._advance()
            args = self._parse_arg_list()
            self._expect_kind("fechaParentese")
            self._advance()
            return CallExpr(nt.lexeme, args, nt.line, nt.column)
        raise ParseError(
            f"sintaxe linha {t.line} coluna {t.column}: expressao invalida {t.kind} ({t.lexeme!r})"
        )


def parse_tokens_to_ast(tokens: list):
    p = ParserAst(tokens)
    return p.parse_program()