import { Injectable } from '@angular/core';
import { ChordVoicing } from '../models/chord.model';
import { SongChord } from '../models/song.model';

export interface VoicingMetrics {
  handCenter: number;
  strings: number;
  isOpen: boolean;
}

/**
 * Pure voice-leading algorithm.
 * Scores voicings based on local proximity, global anchor distance,
 * string-count style mismatch, and open-string penalty.
 */
@Injectable({ providedIn: 'root' })
export class VoiceLeadingService {
  /** Pick the best voicing index for a new chord given the preceding chords. */
  pickBestVoicing(previousChords: SongChord[], voicings: ChordVoicing[]): number {
    const seq = previousChords.filter(c => c.type !== 'break');
    if (seq.length === 0) return 0;
    const prev = seq[seq.length - 1];
    const anchor = seq[0];
    return this.findBestVoicing(
      prev.voicings[prev.selIdx]?.frets || [],
      anchor.voicings[anchor.selIdx]?.frets || [],
      voicings,
    );
  }

  /** Recalculate selIdx for chords starting at fromIdx, mutating the array in place. */
  recalcVoiceLeading(chords: SongChord[], fromIdx: number): void {
    const seq = chords.filter(c => c.type !== 'break');
    if (seq.length < 2) return;
    const anchorFrets = seq[0].voicings[seq[0].selIdx]?.frets || [];
    let prevFrets = anchorFrets;
    for (const c of seq) {
      const ci = chords.indexOf(c);
      if (ci < fromIdx) {
        prevFrets = c.voicings[c.selIdx]?.frets || [];
        continue;
      }
      c.selIdx = this.findBestVoicing(prevFrets, anchorFrets, c.voicings);
      prevFrets = c.voicings[c.selIdx]?.frets || [];
    }
  }

  /** Score all voicing options and return the index of the best match. */
  private findBestVoicing(
    prevFrets: (number | string)[],
    anchorFrets: (number | string)[],
    options: ChordVoicing[],
  ): number {
    const prev = this.getMetrics(prevFrets);
    const anchor = this.getMetrics(anchorFrets);
    let best = 0;
    let low = Infinity;
    options.forEach((v, i) => {
      const cur = this.getMetrics(v.frets);
      const local = Math.abs(prev.handCenter - cur.handCenter) * 4;
      const global = Math.abs(anchor.handCenter - cur.handCenter) * 2;
      const style = Math.abs(prev.strings - cur.strings) * 1.5;
      const openPenalty = anchor.handCenter > 2 && cur.isOpen ? 20 : 0;
      const total = local + global + style + openPenalty;
      if (total < low) { low = total; best = i; }
    });
    return best;
  }

  /** Extract hand-center, string count and open-ness from a frets array. */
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
