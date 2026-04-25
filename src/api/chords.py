"""Chord lookup, theory, and qualities endpoints."""

from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify, request

from domain.fretboard.calculator import FingeringCalculator
from domain.interfaces import (
    ChordService,
    FrettingService,
    TabFormatter,
    TheoryService,
    VoicingNamer,
)
from domain.voicings.insights import compute_insights
from infrastructure.dependency.container import Container

chords = Blueprint("chords", __name__, url_prefix="/api/v1")


def _lowest_fret(frets: list[int]) -> int:
    return min((f for f in frets if isinstance(f, int) and f > 0), default=0)


def _sort_key(voicing: dict) -> tuple:
    return (voicing["_min_fret"], voicing["_string_count"])


@chords.route("/chords/<string:chord_name>")
@inject
def get_chord(
    chord_name: str,
    chord_service: ChordService = Provide[Container.chord_service],
    fretting_service: FrettingService = Provide[Container.fretting_service],
    tab_formatter: TabFormatter = Provide[Container.tab_formatter],
    theory_service: TheoryService = Provide[Container.theory_service],
    fingering_calculator: FingeringCalculator = Provide[Container.fingering_calculator],  # type: ignore[arg-type]
    voicing_namer: VoicingNamer = Provide[Container.voicing_namer],  # type: ignore[arg-type]
):
    try:
        theory = theory_service.get_chord_spelling(chord_name)
        notes = chord_service.get_notes(chord_name)
        fingerings = fretting_service.find_fingerings(notes)

        # Parse filter params
        fret_min = request.args.get("fret_min", type=int)
        fret_max = request.args.get("fret_max", type=int)
        min_strings = request.args.get("min_strings", type=int)
        max_strings = request.args.get("max_strings", type=int)

        voicings = []
        for i, f in enumerate(fingerings):
            frets_list = list(f.frets)
            fingers_list = fingering_calculator.calculate(frets_list)
            if not fingering_calculator.is_valid(frets_list, fingers_list):
                continue

            min_fret = _lowest_fret(frets_list)
            string_count = sum(1 for s in frets_list if isinstance(s, int) and s >= 0)

            # Apply filters
            if fret_min is not None and min_fret < fret_min:
                continue
            if fret_max is not None and min_fret > fret_max:
                continue
            if min_strings is not None and string_count < min_strings:
                continue
            if max_strings is not None and string_count > max_strings:
                continue

            insights = compute_insights(theory["root"], theory["quality"], frets_list)
            voicings.append(
                {
                    "id": -(i + 1),
                    "name": voicing_namer.name(frets_list, fingers_list),
                    "frets": frets_list,
                    "fingers": fingers_list,
                    "formatted_tab": tab_formatter.format(f),
                    "insights": insights,
                    "_min_fret": min_fret,
                    "_string_count": string_count,
                }
            )

        # Sort by lowest fret ascending, then string count ascending
        voicings.sort(key=_sort_key)

        # Strip internal fields
        for v in voicings:
            del v["_min_fret"]
            del v["_string_count"]

        return jsonify(
            {
                "chord": chord_name,
                "root": theory["root"],
                "quality": theory["quality"],
                "notes": theory["notes"],
                "spelling": theory["spelling"],
                "formula": theory["formula"],
                "voicings": voicings,
                "count": len(voicings),
                "filters": {
                    "fret_min": fret_min,
                    "fret_max": fret_max,
                    "min_strings": min_strings,
                    "max_strings": max_strings,
                },
            }
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chords.route("/theory/<string:chord_name>")
@inject
def get_theory(
    chord_name: str,
    theory_service: TheoryService = Provide[Container.theory_service],
):
    try:
        return jsonify(theory_service.get_chord_spelling(chord_name))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@chords.route("/chord-qualities")
@inject
def get_qualities(
    theory_service: TheoryService = Provide[Container.theory_service],
):
    return jsonify({"qualities": theory_service.get_available_qualities()})
