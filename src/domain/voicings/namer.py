"""Voicing naming pipeline — chain-of-strategies pattern."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Union

from domain.interfaces import VoicingNamer


@dataclass
class NamingContext:
    frets: List[Union[int, str]]
    fingers: List[Union[int, str]]
    parts: List[str] = field(default_factory=list)
    _non_muted: Union[List, None] = field(default=None, repr=False)
    _fretted: Union[List, None] = field(default=None, repr=False)
    _fret_counts: Union[Dict[int, int], None] = field(default=None, repr=False)

    @property
    def non_muted(self) -> List:
        if self._non_muted is None:
            self._non_muted = [(i, f) for i, f in enumerate(self.frets) if f != "x"]
        return self._non_muted

    @property
    def fretted(self) -> List[int]:
        if self._fretted is None:
            self._fretted = [
                f for _, f in self.non_muted if isinstance(f, int) and f > 0
            ]
        return self._fretted

    @property
    def open_count(self) -> int:
        return sum(1 for _, f in self.non_muted if f == 0)

    @property
    def string_count(self) -> int:
        return len(self.non_muted)

    @property
    def lowest_fret(self) -> int:
        return min(self.fretted) if self.fretted else 0

    @property
    def has_open(self) -> bool:
        return self.open_count > 0

    @property
    def fret_counts(self) -> Dict[int, int]:
        if self._fret_counts is None:
            self._fret_counts = {}
            for f in self.fretted:
                self._fret_counts[f] = self._fret_counts.get(f, 0) + 1
        return self._fret_counts


class NamingComponent(ABC):
    @abstractmethod
    def apply(self, ctx: NamingContext) -> None:
        pass


class PositionComponent(NamingComponent):
    def apply(self, ctx: NamingContext) -> None:
        if not ctx.fretted:
            ctx.parts.append("All open")
            return
        if ctx.has_open and ctx.lowest_fret <= 5:
            ctx.parts.append("Open")
        elif any(c >= 2 for c in ctx.fret_counts.values()) and not ctx.has_open:
            main_fret = max(ctx.fret_counts, key=ctx.fret_counts.get)
            ctx.parts.append(f"Barre {main_fret}fr")
        else:
            ctx.parts.append(f"{ctx.lowest_fret}fr")


class StringCountComponent(NamingComponent):
    _LABELS = {3: "Triad", 4: "4-str", 5: "5-str"}

    def apply(self, ctx: NamingContext) -> None:
        label = self._LABELS.get(ctx.string_count)
        if label:
            ctx.parts.append(label)


class FretDisplayComponent(NamingComponent):
    def apply(self, ctx: NamingContext) -> None:
        labels = [str(f) for _, f in ctx.non_muted]
        ctx.parts.append(f"({''.join(labels)})")


class CompositeNamer(VoicingNamer):
    def __init__(self, components: List[NamingComponent]) -> None:
        self._components = list(components)

    def name(self, frets: List[Union[int, str]], fingers: List[Union[int, str]]) -> str:
        ctx = NamingContext(frets=frets, fingers=fingers)
        for component in self._components:
            component.apply(ctx)
        return " ".join(ctx.parts)

    def register(self, component: NamingComponent) -> None:
        self._components.append(component)
