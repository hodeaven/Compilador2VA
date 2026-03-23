from dataclasses import dataclass, field
from typing import List, Optional, Union


@dataclass
class Program:
    body: List["Statement"]


@dataclass
class Block:
    statements: List["Statement"]


@dataclass
class Param:
    type_name: str
    name: str
    line: int
    column: int


@dataclass
class VarDecl:
    type_name: str
    name: str
    initializer: "Expr"
    line: int
    column: int


@dataclass
class FuncDecl:
    return_type: str
    name: str
    params: List[Param]
    body: List["Statement"]
    line: int
    column: int


@dataclass
class ProcDecl:
    name: str
    params: List[Param]
    body: List["Statement"]
    line: int
    column: int


@dataclass
class IfStmt:
    condition: "Expr"
    then_branch: Block
    else_branch: Optional[Block]
    line: int
    column: int


@dataclass
class WhileStmt:
    condition: "Expr"
    body: Block
    line: int
    column: int


@dataclass
class PrintStmt:
    expr: "Expr"
    line: int
    column: int


@dataclass
class ProcCallStmt:
    name: str
    args: List["Expr"]
    line: int
    column: int


@dataclass
class FuncCallStmt:
    name: str
    args: List["Expr"]
    line: int
    column: int


@dataclass
class ReturnStmt:
    value: "Expr"
    line: int
    column: int


@dataclass
class BreakStmt:
    line: int
    column: int


@dataclass
class ContinueStmt:
    line: int
    column: int


@dataclass
class BinaryExpr:
    op: str
    left: "Expr"
    right: "Expr"
    line: int
    column: int


@dataclass
class CallExpr:
    name: str
    args: List["Expr"]
    line: int
    column: int


@dataclass
class NameExpr:
    name: str
    line: int
    column: int


@dataclass
class LiteralExpr:
    value: object
    type_name: str
    line: int
    column: int


Expr = Union[BinaryExpr, CallExpr, NameExpr, LiteralExpr]

Statement = Union[
    VarDecl,
    FuncDecl,
    ProcDecl,
    IfStmt,
    WhileStmt,
    PrintStmt,
    ProcCallStmt,
    FuncCallStmt,
    ReturnStmt,
    BreakStmt,
    ContinueStmt,
]