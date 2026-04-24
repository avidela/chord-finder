# Product Vision — Chord Finder

## Target user

An electric guitarist playing in a band context (Sunday service, cover band, jam).
There is already an acoustic guitarist, a bassist, and a pianist/keyboardist covering
the harmonic foundation. The electric player needs voicings that sit **in the mix**,
not compete with it.

## Musical context

| Instrument | Covers | Electric should… |
|---|---|---|
| Acoustic guitar | Open chords, full strums, capo | Avoid the same open register |
| Bass guitar | Root notes, low end | Stay above fret 5 to avoid mud |
| Piano/Keys | Full harmonic padding | Use triads, not full voicings |
| Electric guitar | Texture, colour, dynamics | Mid-high register, 3–5 strings |

## Voicing philosophy for electric

- **Avoid open strings** — they ring too long and clash with acoustic/piano
- **Prefer 3–5 string voicings** — triads and quartal shapes cut through
- **Mid-high register (frets 5–12)** — sits above bass, beside acoustic
- **Barre and partial barre are fine** — controlled sustain, easy to mute
- **Cowboy chords (frets 0–3)** are reserved for moments of intentional fullness
  (e.g. a section that needs to "open up" dynamically)

## Character blocks

A section divides into **character blocks** separated by `character_change`
markers. Each block has a **character** that influences voicing recommendations.
Blocks are the unit of voicing memory — chords in one block do not share
memory with chords in another.

v1 ships with 3 characters — enough for a dynamic arc without complexity:

| Character | Register | Strings | Open allowed | Feel |
|---|---|---|---|---|
| Intimate | Mid (5–8) | 3–4 | No | Sparse, controlled |
| Building | Mid–high (5–12) | 4 | No | Growing energy |
| Open | Any | 5–6 | Yes | Full, room-filling |

The user can insert a `character_change` element between chords to mark
a shift. The UI shows it as a small tag (e.g. `▸ Building`) that can be
clicked to cycle through the 3 characters.

When a `character_change` is inserted:
- **Voicing memory resets** — chords after the change have no memory of
  chords before it
- **New anchor is set** — the first chord after the change becomes the
  new register anchor for scoring
- **Bias shifts** — the scoring algorithm changes its preference for
  register, string count, and open strings

Section names imply a default character for their first block:

| Section name | Default character |
|---|---|
| Verse | Intimate |
| Chorus | Open |
| Bridge | Building |
| Tag / Outro | Intimate (with Decay feel) |

The default only applies to the first block; subsequent blocks are
placed manually by the user.

## Voicing memory

Within a character block, when the same chord appears again, the system
remembers the voicing that was used before and biases toward it.

- **Per-block memory**: C in block 1 keeps its block 1 voicing even if
  it appeared in a previous block with a different voicing.
- **Anchor chord**: The first chord of each block sets the anchor register
  for scoring within that block.
- **User override**: Always allowed. When the user picks a different voicing,
  it becomes the new "memory" for that chord in that block.

## Recommendation philosophy

1. **Default should be good** — the first pick requires no thought
2. **User always wins** — one click to change, and the system adapts
3. **Consistency within a character block** — returning to a chord feels like returning
   home; crossing a character change resets memory
4. **Context-aware** — electric bias, character block personality

## Future (v2+) considerations

### Public song library
- Songs can be marked public (read-only)
- Non-logged-in users can browse and view public songs
- A logged-in user can copy a public song to their own songbook

### Songbooks / Setlists
- Users can create multiple collections (setlists) with custom names
- A song can belong to multiple setlists
- Useful for organising by service date, gig, or key

## Non-goals (v1)

- Not a general-purpose chord dictionary (there are plenty)
- Not a music theory tutor
- Not optimized for solo acoustic guitar
