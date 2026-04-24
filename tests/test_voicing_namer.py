"""Unit tests for the voicing naming pipeline."""

from typing import List, Union

import pytest

from domain.voicings.namer import (
    CompositeNamer,
    FretDisplayComponent,
    NamingComponent,
    NamingContext,
    PositionComponent,
    StringCountComponent,
)


class TestPositionComponent:
    @pytest.fixture
    def component(self) -> PositionComponent:
        return PositionComponent()

    def _apply(
        self, component: NamingComponent, frets: List[Union[int, str]]
    ) -> List[str]:
        ctx = NamingContext(frets=frets, fingers=[])
        component.apply(ctx)
        return ctx.parts

    def test_open_position(self, component: PositionComponent) -> None:
        assert self._apply(component, ["x", 0, 2, 2, 2, 0]) == ["Open"]

    def test_open_low_position_has_open(self, component: PositionComponent) -> None:
        assert self._apply(component, [3, 2, 0, 0, 0, 3]) == ["Open"]

    def test_high_fret_barre(self, component: PositionComponent) -> None:
        assert self._apply(component, [9, 12, 11, 9, 10, 9]) == ["Barre 9fr"]

    def test_barre_shape(self, component: PositionComponent) -> None:
        assert self._apply(component, [5, 7, 7, 6, 5, 5]) == ["Barre 5fr"]

    def test_partial_barre(self, component: PositionComponent) -> None:
        assert self._apply(component, [9, 12, 11, 9, 10, 12]) == ["Barre 9fr"]

    def test_all_open_strings(self, component: PositionComponent) -> None:
        assert self._apply(component, [0, 0, 0, 0, 0, 0]) == ["All open"]

    def test_all_muted(self, component: PositionComponent) -> None:
        assert self._apply(component, ["x", "x", "x", "x", "x", "x"]) == ["All open"]

    def test_open_with_high_open_strings(self, component: PositionComponent) -> None:
        assert self._apply(component, [0, 7, 7, 6, 5, 0]) == ["Open"]

    def test_high_position_barre(self, component: PositionComponent) -> None:
        assert self._apply(component, ["x", 5, 5, 6, "x", "x"]) == ["Barre 5fr"]


class TestStringCountComponent:
    @pytest.fixture
    def component(self) -> StringCountComponent:
        return StringCountComponent()

    def _apply(
        self, component: NamingComponent, frets: List[Union[int, str]]
    ) -> List[str]:
        ctx = NamingContext(frets=frets, fingers=[])
        component.apply(ctx)
        return ctx.parts

    def test_triad_three_strings(self, component: StringCountComponent) -> None:
        assert self._apply(component, ["x", "x", 2, 2, 2, "x"]) == ["Triad"]

    def test_four_strings(self, component: StringCountComponent) -> None:
        assert self._apply(component, ["x", 0, 2, 2, 2, "x"]) == ["4-str"]

    def test_five_strings(self, component: StringCountComponent) -> None:
        assert self._apply(component, [5, 7, 7, 6, 5, "x"]) == ["5-str"]

    def test_six_strings_no_suffix(self, component: StringCountComponent) -> None:
        assert self._apply(component, [5, 7, 7, 6, 5, 5]) == []

    def test_two_strings_no_label(self, component: StringCountComponent) -> None:
        assert self._apply(component, [5, 5, "x", "x", "x", "x"]) == []

    def test_one_string_no_label(self, component: StringCountComponent) -> None:
        assert self._apply(component, [5, "x", "x", "x", "x", "x"]) == []

    def test_all_muted_no_non_muted(self, component: StringCountComponent) -> None:
        assert self._apply(component, ["x", "x", "x", "x", "x", "x"]) == []


class TestFretDisplayComponent:
    @pytest.fixture
    def component(self) -> FretDisplayComponent:
        return FretDisplayComponent()

    def _apply(
        self, component: NamingComponent, frets: List[Union[int, str]]
    ) -> List[str]:
        ctx = NamingContext(frets=frets, fingers=[])
        component.apply(ctx)
        return ctx.parts

    def test_standard_open_a(self, component: FretDisplayComponent) -> None:
        assert self._apply(component, ["x", 0, 2, 2, 2, 0]) == ["(02220)"]

    def test_with_muted_strings(self, component: FretDisplayComponent) -> None:
        assert self._apply(component, [5, "x", "x", 6, 5, "x"]) == ["(565)"]

    def test_all_muted(self, component: FretDisplayComponent) -> None:
        assert self._apply(component, ["x", "x", "x", "x", "x", "x"]) == ["()"]

    def test_all_open(self, component: FretDisplayComponent) -> None:
        assert self._apply(component, [0, 0, 0, 0, 0, 0]) == ["(000000)"]

    def test_high_frets(self, component: FretDisplayComponent) -> None:
        assert self._apply(component, [12, 12, 11, 9, 10, 12]) == ["(12121191012)"]


@pytest.fixture
def default_namer() -> CompositeNamer:
    return CompositeNamer(
        components=[
            PositionComponent(),
            StringCountComponent(),
            FretDisplayComponent(),
        ]
    )


class TestCompositeNamer:
    def test_open_a_major(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name(["x", 0, 2, 2, 2, 0], []) == "Open 5-str (02220)"

    def test_open_g_major(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name([3, 2, 0, 0, 0, 3], []) == "Open (320003)"

    def test_barre_e_form_a(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name([5, 7, 7, 6, 5, 5], []) == "Barre 5fr (577655)"

    def test_partial_barre_high(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name([9, 12, 11, 9, 10, 9], []) == "Barre 9fr (912119109)"

    def test_triad_mid(self, default_namer: CompositeNamer) -> None:
        assert (
            default_namer.name(["x", "x", 2, 2, 2, "x"], []) == "Barre 2fr Triad (222)"
        )

    def test_triad_high(self, default_namer: CompositeNamer) -> None:
        assert (
            default_namer.name(["x", "x", "x", 9, 10, 9], [])
            == "Barre 9fr Triad (9109)"
        )

    def test_four_string_barre(self, default_namer: CompositeNamer) -> None:
        assert (
            default_namer.name([5, 7, 7, "x", "x", 5], []) == "Barre 5fr 4-str (5775)"
        )

    def test_high_position_barre_triad(self, default_namer: CompositeNamer) -> None:
        assert (
            default_namer.name(["x", 7, 7, 6, "x", "x"], []) == "Barre 7fr Triad (776)"
        )

    def test_all_muted(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name(["x", "x", "x", "x", "x", "x"], []) == "All open ()"

    def test_all_open_strings(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name([0, 0, 0, 0, 0, 0], []) == "All open (000000)"


class FakeShapeComponent(NamingComponent):
    def apply(self, ctx: NamingContext) -> None:
        ctx.parts.append("E-form")


class TestExtensibility:
    def test_register_runtime_component(self) -> None:
        namer = CompositeNamer(components=[PositionComponent(), FretDisplayComponent()])
        namer.register(FakeShapeComponent())
        name = namer.name([5, 7, 7, 6, 5, 5], [])
        assert "E-form" in name
        assert "Barre 5fr" in name


class TestEdgeCases:
    def test_all_muted_but_one_open(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name(["x", "x", "x", "x", 0, "x"], []) == "All open (0)"

    def test_single_fretted_string(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name(["x", "x", "x", "x", 5, "x"], []) == "5fr (5)"

    def test_open_mixed_with_high_frets(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name([0, 12, "x", "x", "x", 0], []) == "12fr Triad (0120)"

    def test_open_strings_high_fret(self, default_namer: CompositeNamer) -> None:
        assert default_namer.name(["x", 0, 7, 7, 7, 0], []) == "7fr 5-str (07770)"

    def test_fingers_parameter_is_ignored(self) -> None:
        namer = CompositeNamer(components=[FretDisplayComponent()])
        assert namer.name([5, 7, 7, 6, 5, 5], [1, 2, 3, 4, 1, 1]) == namer.name(
            [5, 7, 7, 6, 5, 5], []
        )
