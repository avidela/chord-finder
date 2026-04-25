import { Injectable, inject } from '@angular/core';
import { ChordVoicing } from '../models/chord.model';
import { SongChord, BlockCharacter } from '../models/song.model';
import { VoicingMetricsService } from './voicing-metrics.service';
import { BlockAnalyzerService } from './block-analyzer.service';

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
 * Delegates block analysis and scoring to separate services.
 */
@Injectable({ providedIn: 'root' })
export class VoiceLeadingService {
  private metrics = inject(VoicingMetricsService);
  private blocks = inject(BlockAnalyzerService);

  /** Pick the best voicing index for a new chord. */
  pickBestVoicing(
    previousChords: SongChord[],
    voicings: ChordVoicing[],
    character: BlockCharacter = 'intimate',
  ): number {
    const block = this.blocks.currentBlock(previousChords);
    if (block.length === 0) return 0;

    const last = block[block.length - 1];
    const anchor = block[0];

    const lastChord = previousChords[previousChords.length - 1];
    const chordKey = lastChord ? `${lastChord.root}|${lastChord.quality}` : null;
    const prevOccurrence = chordKey
      ? block.find(
          (c: SongChord) =>
            c.id !== lastChord.id && `${c.root}|${c.quality}` === chordKey,
        )
      : null;

    return this.score(voicings, {
      prevFrets: this.metrics.fretsOf(last),
      anchorFrets: this.metrics.fretsOf(anchor),
      character,
      memoryIdx: prevOccurrence?.selIdx,
    });
  }

  /** Recalculate voice leading for chords from fromIdx, mutating in place. */
  recalcVoiceLeading(chords: SongChord[], fromIdx: number): void {
    if (chords.length < 2) return;

    let blockStart = this.blocks.findBlockStart(chords, fromIdx);
    let blockEnd = this.blocks.findBlockEnd(chords, blockStart);

    while (blockStart < chords.length) {
      const block = chords
        .slice(blockStart, blockEnd + 1)
        .filter((c) => c.type !== 'break' && c.type !== 'character_change');

      if (block.length >= 2) {
        const char = this.blocks.blockCharacter(chords, blockStart);
        const anchorFrets = this.metrics.fretsOf(block[0]);
        let prevFrets = anchorFrets;

        for (const c of block) {
          const ci = chords.indexOf(c);
          if (ci < fromIdx) {
            prevFrets = this.metrics.fretsOf(c);
            continue;
          }
          const chordKey = `${c.root}|${c.quality}`;
          const prevOccurrence = block.find(
            (p: SongChord) =>
              chords.indexOf(p) < ci &&
              `${p.root}|${p.quality}` === chordKey,
          );
          c.selIdx = this.score(c.voicings, {
            prevFrets,
            anchorFrets,
            character: char,
            memoryIdx: prevOccurrence?.selIdx,
          });
          prevFrets = this.metrics.fretsOf(c);
        }
      }

      blockStart = blockEnd + 1;
      if (blockStart < chords.length) {
        blockEnd = this.blocks.findBlockEnd(chords, blockStart);
      }
    }
  }

  // ── Private scoring ────────────────────────────────────────

  private score(
    options: ChordVoicing[],
    ctx: {
      prevFrets: (number | string)[];
      anchorFrets: (number | string)[];
      character: BlockCharacter;
      memoryIdx?: number;
    },
  ): number {
    const prevMetrics = this.metrics.compute(ctx.prevFrets);
    const anchorMetrics = this.metrics.compute(ctx.anchorFrets);
    const bias = CHARACTER_BIAS[ctx.character];

    let best = 0;
    let low = Infinity;

    options.forEach((v, i) => {
      const cur = this.metrics.compute(v.frets);

      const local = this.metrics.fretDistance(ctx.prevFrets, v.frets) * 4;
      const global = this.metrics.fretDistance(ctx.anchorFrets, v.frets) * 2;
      const style = Math.abs(prevMetrics.strings - cur.strings) * 1.5;

      const openPenalty = cur.isOpen ? bias.openPenalty : 0;
      const lowFretPenalty =
        cur.handCenter > 0 && cur.handCenter < 4 ? bias.lowFretPenalty : 0;
      const stringPenalty =
        cur.strings < bias.minStrings || cur.strings > bias.maxStrings
          ? 10
          : 0;
      const memoryBonus =
        ctx.memoryIdx !== undefined && i === ctx.memoryIdx ? -30 : 0;

      const total =
        local + global + style + openPenalty + lowFretPenalty + stringPenalty + memoryBonus;
      if (total < low) {
        low = total;
        best = i;
      }
    });
    return best;
  }
}
