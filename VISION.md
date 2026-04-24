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

## Section personality model

A song is composed of sections (verse, chorus, bridge, tag, etc.).
Each section has a **character** that influences voicing recommendations:

| Character | Register | Strings | Open allowed | Feel |
|---|---|---|---|---|
| Intimate | Mid (5–8) | 3–4 | No | Sparse, controlled |
| Building | Mid–high (5–12) | 4 | No | Growing energy |
| Open | Any | 5–6 | Yes | Full, room-filling |
| Full roar | Any | 5–6 | Yes | Climax, all in |
| Decay | Mid (5–8) | 3 | No | Winding down |

The user sets the section name; the system infers the character from it
(e.g. "Verse" → Intimate, "Chorus" → Open, "Bridge" → Building, "Outro" → Decay)
with an option to override.

## Voicing memory

When the same chord appears multiple times in a section, the system
remembers the voicing that was used before and biases toward it.
This makes progressions sound intentional rather than wandering.

- **Per-section memory**: C in Verse 1 keeps its Verse 1 voicing.
  C in Chorus 1 can have a completely different voicing.
- **Anchor chord**: The first chord of a section sets the anchor register.
  Subsequent chords are chosen to minimise hand movement from the anchor.
- **User override**: Always allowed. When the user picks a different voicing,
  it becomes the new "memory" for that chord in that section.

## Recommendation philosophy

1. **Default should be good** — the first pick requires no thought
2. **User always wins** — one click to change, and the system adapts
3. **Consistency within section** — returning to a chord feels like returning home
4. **Context-aware** — electric vs full mix bias, section personality

## Non-goals

- Not a general-purpose chord dictionary (there are plenty)
- Not a music theory tutor
- Not optimized for solo acoustic guitar
