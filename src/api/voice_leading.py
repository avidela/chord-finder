"""Voice leading endpoints — pick best voicing and recalc progression."""

from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify, request

from domain.fretboard.models import Fingering
from domain.interfaces import TabFormatter, VoiceLeadingService
from domain.voicings.selector import VoicingSelector
from infrastructure.dependency.container import Container

voice_leading = Blueprint("voice_leading", __name__, url_prefix="/api/v1")


@voice_leading.route("/voice-leading", methods=["POST"])
@inject
def voice_lead(
    voice_leading_service: VoiceLeadingService = Provide[
        Container.voice_leading_service
    ],
    tab_formatter: TabFormatter = Provide[Container.tab_formatter],
):
    data = request.get_json()
    chord_names = data.get("chord_names")
    initial_id = data.get("initial_voicing_id")

    if not isinstance(chord_names, list) or not chord_names:
        return jsonify({"error": "'chord_names' list required."}), 400

    try:
        progression = voice_leading_service.find_voice_led_progression(
            chord_names, initial_id
        )
        for item in progression:
            f = Fingering(frets=tuple(item["voicing_frets"]))
            item["formatted_tab"] = tab_formatter.format(f)
        return jsonify({"progression": progression})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def _block_chords(previous_chords: list) -> list:
    """Extract chords in the current character block (stop at character_change)."""
    block = []
    for c in reversed(previous_chords):
        if c.get("type") == "character_change":
            break
        if c.get("type") == "break":
            continue
        block.insert(0, c)
    return block


def _block_character(previous_chords: list) -> str:
    for c in reversed(previous_chords):
        if c.get("type") == "character_change" and c.get("character"):
            return c["character"]
    return "intimate"


@voice_leading.route("/voice-leading/pick", methods=["POST"])
def pick_voicing():
    """Pick the best voicing index given previous chord context.

    Body:
        previous_chords: list of { frets, root, quality, type?, character? }
            for all chords before the new one (across sections).
        options: list of { id, frets } for the new chord.
        character: optional override (default inferred from block).

    Returns: { best_index: int }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    try:
        previous_chords = data.get("previous_chords", [])

        # Build block context (ignoring breaks, stopping at character_change)
        block = _block_chords(previous_chords)
        character = data.get("character") or _block_character(previous_chords)

        # First chord ever → return 0
        if not block:
            return jsonify({"best_index": 0})

        last = block[-1]
        anchor = block[0] if block else last

        prev_frets = last.get("frets", last.get("voicing_frets", []))
        anchor_frets = anchor.get("frets", anchor.get("voicing_frets", []))

        # Memory: find previous occurrence of the same chord in the block
        memory_voicing_id = None
        if last:
            last_key = f"{last.get('root', '')}|{last.get('quality', '')}"
            for c in reversed(block[:-1]):
                if f"{c.get('root', '')}|{c.get('quality', '')}" == last_key:
                    sel_idx = c.get("selIdx", c.get("sel_idx"))
                    if sel_idx is not None and c.get("voicings"):
                        memory_voicing_id = c["voicings"][sel_idx].get("id")
                    elif sel_idx is not None:
                        memory_voicing_id = sel_idx
                    break

        options = data.get("options", [])
        if not options:
            return jsonify({"best_index": 0})

        selector = VoicingSelector()
        best_id = selector.select_best(
            {"frets": prev_frets, "id": -1},
            {"frets": anchor_frets, "id": -2},
            options,
            character=character,
            memory_voicing_id=memory_voicing_id,
        )

        best_index = next(
            (i for i, v in enumerate(options) if v.get("id") == best_id),
            0,
        )
        return jsonify({"best_index": best_index})

    except (KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400


@voice_leading.route("/voice-leading/recalc", methods=["POST"])
def recalc_voice_leading():
    """Recalculate voice leading for all chords in a section.

    Body:
        chords: list of { frets, root, quality, voicings: [{ id, frets }] }
        from_idx: index to start recalculation from.

    Returns: { indices: [int, ...] } for each chord (from from_idx).
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    try:
        chords = data.get("chords", [])
        from_idx = data.get("from_idx", 0)

        if len(chords) < 2:
            return jsonify({"indices": []})

        selector = VoicingSelector()
        result_indices = []

        block_start = from_idx
        while (
            block_start > 0
            and chords[block_start - 1].get("type") != "character_change"
        ):
            block_start -= 1

        block_end = block_start
        while (
            block_end + 1 < len(chords)
            and chords[block_end + 1].get("type") != "character_change"
        ):
            block_end += 1

        while block_start < len(chords):
            blk = [
                c
                for c in chords[block_start : block_end + 1]
                if c.get("type") not in ("break", "character_change")
            ]

            if len(blk) >= 2:
                anchor_frets = blk[0].get("frets", [])
                prev_frets = anchor_frets
                for c in blk:
                    ci = chords.index(c)
                    if ci < from_idx:
                        prev_frets = c.get("frets", [])
                        continue
                    voicings = c.get("voicings", [])
                    if not voicings:
                        result_indices.append(0)
                        continue
                    # Memory
                    memory_id = None
                    chord_key = f"{c.get('root', '')}|{c.get('quality', '')}"
                    for p in blk:
                        pi = chords.index(p)
                        if (
                            pi < ci
                            and f"{p.get('root', '')}|{p.get('quality', '')}"
                            == chord_key
                        ):
                            sel_idx = p.get("selIdx", p.get("sel_idx", 0))
                            if sel_idx is not None and p.get("voicings"):
                                memory_id = p["voicings"][sel_idx].get("id")
                            break
                    best_id = selector.select_best(
                        {"frets": prev_frets, "id": -1},
                        {"frets": anchor_frets, "id": -2},
                        voicings,
                        character="intimate",
                        memory_voicing_id=memory_id,
                    )
                    idx = next(
                        (i for i, v in enumerate(voicings) if v.get("id") == best_id),
                        0,
                    )
                    result_indices.append(idx)
                    prev_frets = c.get("frets", voicings[idx]["frets"])
            else:
                for c in blk:
                    ci = chords.index(c)
                    if ci >= from_idx:
                        result_indices.append(0)

            block_start = block_end + 1
            if block_start < len(chords):
                block_end = block_start
                while (
                    block_end + 1 < len(chords)
                    and chords[block_end + 1].get("type") != "character_change"
                ):
                    block_end += 1

        return jsonify({"indices": result_indices})

    except (KeyError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
