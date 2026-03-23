class CompileError(Exception):
    pass


class LexicalError(CompileError):
    pass


class ParseError(CompileError):
    pass


class SemanticError(CompileError):
    pass


def format_compiler_error(exc: BaseException) -> str:
    if isinstance(exc, LexicalError):
        return f"[LEXICAL] {exc}"
    if isinstance(exc, ParseError):
        return f"[SYNTAX] {exc}"
    if isinstance(exc, SemanticError):
        return f"[SEMANTIC] {exc}"
    return str(exc)