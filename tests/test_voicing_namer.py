"""Unit tests for the voicing naming pipeline.

Tests each NamingComponent in isolation and the CompositeNamer integration.
Components have no external dependencies — pure logic over (frets, fingers).
"""

from typing import List, Union

import pytest

from implementations.voicing_namer import (
    CompositeNamer,
    FretDisplayComponent,
    NamingContext,
    NamingComponent,
    PositionComponent,
    StringCountComponent,
)


# ===================================================================
# PositionComponent tests
# ===================================================================


class TestPositionComponent:
    """Tests for the Open / Barre Nfr / Nfr position detection."""

    @pytest.fixture
    def component(self) -> PositionComponent:
        return PositionComponent()

    def _apply(self, component: NamingComponent, frets: List[Union[int, str]]) -> List[str]:
        ctx = NamingContext(frets=frets, fingers=[])
        component.apply(ctx)
        return ctx.parts

    def test_open_position(self, component: PositionComponent) -> None:
        """Standard open A: has open strings, low position -> 'Open'."""
        frets = ["x", 0, 2, 2, 2, 0]
        parts = self._apply(component, frets)
        assert parts == ["Open"]

    def test_open_low_position_has_open(self, component: PositionComponent) -> None:
        """Any chord with open strings at low position."""
        frets = [3, 2, 0, 0, 0, 3]  # G open
        parts = self._apply(component, frets)
        assert parts == ["Open"]

    def test_high_fret_barre(self, component: PositionComponent) -> None:
        """Fret 9 appears 3× -> barre pattern detected."""
        frets = [9, 12, 11, 9, 10, 9]
        parts = self._apply(component, frets)
        assert parts == ["Barre 9fr"]

    def test_barre_shape(self, component: PositionComponent) -> None:
        """A barre at fret 5 (E-form): same fret on multiple strings -> 'Barre 5fr'."""
        frets = [5, 7, 7, 6, 5, 5]
        parts = self._apply(component, frets)
        assert parts == ["Barre 5fr"]

    def test_partial_barre(self, component: PositionComponent) -> None:
        """Partial barre: same fret on 2+ non-adjacent strings, no open strings."""
        frets = [9, 12, 11, 9, 10, 12]
        parts = self._apply(component, frets)
        assert parts == ["Barre 9fr"]

    def test_all_open_strings(self, component: PositionComponent) -> None:
        """All open strings: no fretted notes."""
        frets = [0, 0, 0, 0, 0, 0]
        parts = self._apply(component, frets)
        assert parts == ["All open"]

    def test_all_muted(self, component: PositionComponent) -> None:
        """All muted: no fretted notes."""
        frets = ["x", "x", "x", "x", "x", "x"]
        parts = self._apply(component, frets)
        assert parts == ["All open"]

    def test_open_with_high_open_strings(self, component: PositionComponent) -> None:
        """Open strings but lowest fret > 5: still 'Open' because has_open."""
        frets = [0, 7, 7, 6, 5, 0]  # has open but lowest is 5
        parts = self._apply(component, frets)
        assert parts == ["Open"]

    def test_high_position_barre(self, component: PositionComponent) -> None:
        """Frets 5 and 6, 5 appears twice -> barre pattern."""
        frets = ["x", 5, 5, 6, "x", "x"]
        parts = self._apply(component, frets)
        assert parts == ["Barre 5fr"]


# ===================================================================
# StringCountComponent tests
# ===================================================================


class TestStringCountComponent:
    """Tests for the string-count suffix detection."""

    @pytest.fixture
    def component(self) -> StringCountComponent:
        return StringCountComponent()

    def _apply(self, component: NamingComponent, frets: List[Union[int, str]]) -> List[str]:
        ctx = NamingContext(frets=frets, fingers=[])
        component.apply(ctx)
        return ctx.parts

    def test_triad_three_strings(self, component: StringCountComponent) -> None:
        """Three strings played -> 'Triad'."""
        frets = ["x", "x", 2, 2, 2, "x"]
        parts = self._apply(component, frets)
        assert parts == ["Triad"]

    def test_four_strings(self, component: StringCountComponent) -> None:
        """Four strings played -> '4-str'."""
        frets = ["x", 0, 2, 2, 2, "x"]
        parts = self._apply(component, frets)
        assert parts == ["4-str"]

    def test_five_strings(self, component: StringCountComponent) -> None:
        """Five strings played -> '5-str'."""
        frets = [5, 7, 7, 6, 5, "x"]
        parts = self._apply(component, frets)
        assert parts == ["5-str"]

    def test_six_strings_no_suffix(self, component: StringCountComponent) -> None:
        """Six strings played -> no suffix (full chord)."""
        frets = [5, 7, 7, 6, 5, 5]
        parts = self._apply(component, frets)
        assert parts == []

    def test_two_strings_no_label(self, component: StringCountComponent) -> None:
        """Two strings played -> no label (only 3+ get labels)."""
        frets = [5, 5, "x", "x", "x", "x"]
        parts = self._apply(component, frets)
        assert parts == []

    def test_one_string_no_label(self, component: StringCountComponent) -> None:
        """Single string -> no label."""
        frets = [5, "x", "x", "x", "x", "x"]
        parts = self._apply(component, frets)
        assert parts == []

    def test_all_muted_no_non_muted(self, component: StringCountComponent) -> None:
        """All muted -> 0 strings -> no label."""
        frets = ["x", "x", "x", "x", "x", "x"]
        parts = self._apply(component, frets)
        assert parts == []


# ===================================================================
# FretDisplayComponent tests
# ===================================================================


class TestFretDisplayComponent:
    """Tests for the fret-pattern display component."""

    @pytest.fixture
    def component(self) -> FretDisplayComponent:
        return FretDisplayComponent()

    def _apply(self, component: NamingComponent, frets: List[Union[int, str]]) -> List[str]:
        ctx = NamingContext(frets=frets, fingers=[])
        component.apply(ctx)
        return ctx.parts

    def test_standard_open_a(self, component: FretDisplayComponent) -> None:
        """Open A chord: muted strings are excluded from display."""
        frets = ["x", 0, 2, 2, 2, 0]
        parts = self._apply(component, frets)
        assert parts == ["(02220)"]

    def test_with_muted_strings(self, component: FretDisplayComponent) -> None:
        """Chord with muted strings: only non-muted strings shown."""
        frets = [5, "x", "x", 6, 5, "x"]
        parts = self._apply(component, frets)
        assert parts == ["(565)"]

    def test_all_muted(self, component: FretDisplayComponent) -> None:
        """All muted -> empty parentheses."""
        frets = ["x", "x", "x", "x", "x", "x"]
        parts = self._apply(component, frets)
        assert parts == ["()"]

    def test_all_open(self, component: FretDisplayComponent) -> None:
        """All open -> just 0s."""
        frets = [0, 0, 0, 0, 0, 0]
        parts = self._apply(component, frets)
        assert parts == ["(000000)"]

    def test_high_frets(self, component: FretDisplayComponent) -> None:
        """High fret numbers."""
        frets = [12, 12, 11, 9, 10, 12]
        parts = self._apply(component, frets)
        assert parts == ["(12121191012)"]


# ===================================================================
# CompositeNamer integration tests
# ===================================================================


@pytest.fixture
def default_namer() -> CompositeNamer:
    """The same component pipeline used in production."""
    return CompositeNamer(
        components=[
            PositionComponent(),
            StringCountComponent(),
            FretDisplayComponent(),
        ]
    )


class TestCompositeNamer:
    """Integration tests for the full naming pipeline."""

    def test_open_a_major(self, default_namer: CompositeNamer) -> None:
        """Standard open A major: x02220 — 5 strings, no muted in display."""
        name = default_namer.name(["x", 0, 2, 2, 2, 0], [])
        assert name == "Open 5-str (02220)"

    def test_open_g_major(self, default_namer: CompositeNamer) -> None:
        """Standard open G major: 320003."""
        name = default_namer.name([3, 2, 0, 0, 0, 3], [])
        assert name == "Open (320003)"

    def test_barre_e_form_a(self, default_namer: CompositeNamer) -> None:
        """A major barre at fret 5, E-form: 577655."""
        name = default_namer.name([5, 7, 7, 6, 5, 5], [])
        assert name == "Barre 5fr (577655)"

    def test_partial_barre_high(self, default_namer: CompositeNamer) -> None:
        """High voicing with partial barre (voicing 730 from A major)."""
        name = default_namer.name([9, 12, 11, 9, 10, 9], [])
        assert name == "Barre 9fr (912119109)"

    def test_triad_mid(self, default_namer: CompositeNamer) -> None:
        """Triad in middle position: xx222x — fret 2 appears 3× -> barre."""
        name = default_namer.name(["x", "x", 2, 2, 2, "x"], [])
        assert name == "Barre 2fr Triad (222)"

    def test_triad_high(self, default_namer: CompositeNamer) -> None:
        """Triad at 9th fret: xxx 9 10 9 — fret 9 appears 2× -> barre."""
        name = default_namer.name(["x", "x", "x", 9, 10, 9], [])
        assert name == "Barre 9fr Triad (9109)"

    def test_four_string_barre(self, default_namer: CompositeNamer) -> None:
        """4-string barre voicing."""
        name = default_namer.name([5, 7, 7, "x", "x", 5], [])
        assert name == "Barre 5fr 4-str (5775)"

    def test_high_position_barre_triad(self, default_namer: CompositeNamer) -> None:
        """Voicing at fret 7, 3 strings, fret 7 appears 2× -> barre triad."""
        name = default_namer.name(["x", 7, 7, 6, "x", "x"], [])
        assert name == "Barre 7fr Triad (776)"

    def test_all_muted(self, default_namer: CompositeNamer) -> None:
        """All muted -> 'All open ()'."""
        name = default_namer.name(["x", "x", "x", "x", "x", "x"], [])
        assert name == "All open ()"

    def test_all_open_strings(self, default_namer: CompositeNamer) -> None:
        """All open -> 'All open (000000)'."""
        name = default_namer.name([0, 0, 0, 0, 0, 0], [])
        assert name == "All open (000000)"


# ===================================================================
# Extensibility: registering a custom component at runtime
# ===================================================================


class FakeShapeComponent(NamingComponent):
    """Fake component for testing the register() hook."""

    def apply(self, ctx: NamingContext) -> None:
        ctx.parts.append("E-form")


class TestExtensibility:
    """Verifies that new components can be registered at runtime (Open/Closed)."""

    def test_register_runtime_component(self) -> None:
        namer = CompositeNamer(components=[PositionComponent(), FretDisplayComponent()])
        namer.register(FakeShapeComponent())
        name = namer.name([5, 7, 7, 6, 5, 5], [])
        assert "E-form" in name
        assert "Barre 5fr" in name
        assert "(577655)" in name


# ===================================================================
# Edge cases
# ===================================================================


class TestEdgeCases:
    """Various edge cases to ensure robustness."""

    def test_all_muted_but_one_open(self, default_namer: CompositeNamer) -> None:
        """Single open string, rest muted -> no fretted notes = 'All open'."""
        name = default_namer.name(["x", "x", "x", "x", 0, "x"], [])
        assert name == "All open (0)"

    def test_single_fretted_string(self, default_namer: CompositeNamer) -> None:
        """Single fretted note -> no string-count label (only 3+ get labels)."""
        name = default_namer.name(["x", "x", "x", "x", 5, "x"], [])
        assert name == "5fr (5)"

    def test_open_mixed_with_high_frets(self, default_namer: CompositeNamer) -> None:
        """Open strings + high frets: lowest_fret=12, no barre, has_open but lowest_fret > 5."""
        name = default_namer.name([0, 12, "x", "x", "x", 0], [])
        assert name == "12fr Triad (0120)"

    def test_open_strings_high_fret(self, default_namer: CompositeNamer) -> None:
        """Open strings + lowest fret > 5: not 'Open' (lowest fret 7 -> '7fr')."""
        name = default_namer.name(["x", 0, 7, 7, 7, 0], [])
        assert name == "7fr 5-str (07770)"

    def test_fingers_parameter_is_ignored(self) -> None:
        """The namer only looks at frets, fingers are accepted but not used."""
        namer = CompositeNamer(components=[FretDisplayComponent()])
        name_with = namer.name([5, 7, 7, 6, 5, 5], [1, 2, 3, 4, 1, 1])
        name_without = namer.name([5, 7, 7, 6, 5, 5], [])
        assert name_with == name_without
