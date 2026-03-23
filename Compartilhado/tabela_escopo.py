from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Simbolo:
    name: str
    kind: str
    type_name: Optional[str]
    line: int
    column: int
    return_type: Optional[str] = None
    param_types: Optional[List[str]] = None
    param_names: Optional[List[str]] = None


class TabelaDeSimbolos:
    def __init__(self) -> None:
        self._pilha: List[Dict[str, Simbolo]] = [{}]

    def entrar_escopo(self) -> None:
        self._pilha.append({})

    def sair_escopo(self) -> None:
        if len(self._pilha) <= 1:
            raise RuntimeError("escopo global")
        self._pilha.pop()

    def definir(self, sim: Simbolo) -> None:
        topo = self._pilha[-1]
        if sim.name in topo:
            raise KeyError(sim.name)
        topo[sim.name] = sim

    def resolver(self, name: str) -> Optional[Simbolo]:
        for escopo in reversed(self._pilha):
            if name in escopo:
                return escopo[name]
        return None

    def definir_global(self, sim: Simbolo) -> None:
        if sim.name in self._pilha[0]:
            raise KeyError(sim.name)
        self._pilha[0][sim.name] = sim

    def obter_global(self, name: str) -> Optional[Simbolo]:
        return self._pilha[0].get(name)