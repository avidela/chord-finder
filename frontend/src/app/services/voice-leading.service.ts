import { Injectable } from '@angular/core';
import { ChordVoicing } from '../models/chord.model';
import { SongChord, BlockCharacter } from '../models/song.model';

export interface VoicingMetrics {
  handCenter: number;
  strings: number;
  isOpen: boolean;
}

/** Character-based bias configuration. */
const CHARACTER_BIAS: Record<BlockCharacter, {
  minStrings: number;
  maxStrings: number;
  openPenalty: number;
  lowFretPenalty: number;
}> = {
  intimate: { minStrings: 3, maxStrings: 4, openPenalty: 30, lowFretPenalty: 15 },
  building: { minStrings: 3, maxStrings: 5, openPenalty: 20, lowFretPenalty: 8 },
  open:     { minStrings: 3, maxStrings: 6, openPenalty: 0,  lowFretPenalty: 0 },
};

/**
 * Voice-leading algorithm with voicing memory and character awareness.
 *
 * - Chords in a character block remember their voicing index
 * - Returning to an earlier chord biases toward its previous voicing
 * - `character_change` and `break` elements reset memory
 * - Character bias (intimate / building / open) affects scoring
 */
@Injectable({ providedIn: 'root' })
export class VoiceLeadingService {

  /** Pick the best voicing index for a new chord. */
  pickBestVoicing(
    previousChords: SongChord[],
    voicings: ChordVoicing[],
    character: BlockCharacter = 'intimate',
  ): number {
    const block = this.currentBlock(previousChords);
    if (block.length === 0) return 0;

    const last = block[block.length - 1];
    const anchor = block[0];

    // Check if this chord (root+quality) appeared before in the block
    const lastChord = previousChords[previousChords.length - 1];
    const chordKey = lastChord ? `${lastChord.root}|${lastChord.quality}` : null;
    const prevOccurrence = chordKey
      ? block.find(c => c.id !== lastChord.id && `${c.root}|${c.quality}` === chordKey)
      : null;

    return this.findBestVoicing(
      last.voicings[last.selIdx]?.frets || [],
      anchor.voicings[anchor.selIdx]?.frets || [],
      voicings,
      character,
      prevOccurrence?.selIdx,
    );
  }

  /** Recalculate voice leading for chords from fromIdx, mutating in place. */
  recalcVoiceLeading(chords: SongChord[], fromIdx: number): void {
    if (chords.length < 2) return;

    // Process each character block independently starting from fromIdx
    let blockStart = this.findBlockStart(chords, fromIdx);
    let blockEnd = this.findBlockEnd(chords, blockStart);

    while (blockStart < chords.length) {
      const block = chords.slice(blockStart, blockEnd + 1).filter(c => c.type !== 'break' && c.type !== 'character_change');
      if (block.length >= 2) {
        const char = this.blockCharacter(chords, blockStart);
        const anchorFrets = block[0].voicings[block[0].selIdx]?.frets || [];
        let prevFrets = anchorFrets;
        for (const c of block) {
          const ci = chords.indexOf(c);
          if (ci < fromIdx) {
            prevFrets = c.voicings[c.selIdx]?.frets || [];
            continue;
          }
          const chordKey = `${c.root}|${c.quality}`;
          const prevOccurrence = block.find(
            p => chords.indexOf(p) < ci && `${p.root}|${p.quality}` === chordKey
          );
          c.selIdx = this.findBestVoicing(prevFrets, anchorFrets, c.voicings, char, prevOccurrence?.selIdx);
          prevFrets = c.voicings[c.selIdx]?.frets || [];
        }
      }
      blockStart = blockEnd + 1;
      if (blockStart < chords.length) {
        blockEnd = this.findBlockEnd(chords, blockStart);
      }
    }
  }

  /** Score all voicing options. */
  private findBestVoicing(
    prevFrets: (number | string)[],
    anchorFrets: (number | string)[],
    options: ChordVoicing[],
    character: BlockCharacter = 'intimate',
    memoryIdx?: number,
  ): number {
    const prev = this.getMetrics(prevFrets);
    const anchor = this.getMetrics(anchorFrets);
    const bias = CHARACTER_BIAS[character];

    let best = 0;
    let low = Infinity;

    options.forEach((v, i) => {
      const cur = this.getMetrics(v.frets);

      // Hand movement
      const local = Math.abs(prev.handCenter - cur.handCenter) * 4;
      const global = Math.abs(anchor.handCenter - cur.handCenter) * 2;
      const style = Math.abs(prev.strings - cur.strings) * 1.5;

      // Character-based penalties
      const openPenalty = cur.isOpen ? bias.openPenalty : 0;
      const lowFretPenalty = cur.handCenter > 0 && cur.handCenter < 4 ? bias.lowFretPenalty : 0;
      const stringPenalty = cur.strings < bias.minStrings || cur.strings > bias.maxStrings ? 10 : 0;

      // Memory bonus: strongly prefer previously used voicing
      const memoryBonus = (memoryIdx !== undefined && i === memoryIdx) ? -30 : 0;

      const total = local + global + style + openPenalty + lowFretPenalty + stringPenalty + memoryBonus;
      if (total < low) { low = total; best = i; }
    });
    return best;
  }

  // ── Block boundary helpers ─────────────────────────────────

  /** Get chords in the current block (from the end backward). */
  private currentBlock(chords: SongChord[]): SongChord[] {
    const block: SongChord[] = [];
    for (let i = chords.length - 1; i >= 0; i--) {
      if (chords[i].type === 'break' || chords[i].type === 'character_change') break;
      if (chords[i].type !== 'break' && chords[i].type !== 'character_change') {
        block.unshift(chords[i]);
      }
    }
    return block;
  }

  /** Find start index of the block containing fromIdx. */
  private findBlockStart(chords: SongChord[], fromIdx: number): number {
    let start = fromIdx;
    while (start > 0 && chords[start - 1].type !== 'break' && chords[start - 1].type !== 'character_change') {
      start--;
    }
    return start;
  }

  /** Find end index of the block starting at startIdx. */
  private findBlockEnd(chords: SongChord[], startIdx: number): number {
    let end = startIdx;
    while (end + 1 < chords.length && chords[end + 1].type !== 'break' && chords[end + 1].type !== 'character_change') {
      end++;
    }
    return end;
  }

  /** Get the character for a block (from the character_change that preceded it, or default). */
  private blockCharacter(chords: SongChord[], blockStart: number): BlockCharacter {
    if (blockStart > 0) {
      const prev = chords[blockStart - 1];
      if (prev.type === 'character_change' && prev.character) {
        return prev.character;
      }
    }
    return 'intimate';
  }

  // ── Metrics ────────────────────────────────────────────────

  private getMetrics(frets: (number | string)[]): VoicingMetrics {
    let strings = 0, count = 0, min = 99, max = 0;
    for (const f of frets) {
      if (f === 'x' || f === 'X') continue;
      strings++;
      const v = Number(f);
      if (v > 0) { count++; if (v < min) min = v; if (v > max) max = v; }
      else if (v === 0) min = 0;
    }
    return {
      handCenter: min === 0 ? 0 : (count > 0 ? (min + max) / 2 : 0),
      strings,
      isOpen: min === 0 && strings > 0,
    };
  }
}
