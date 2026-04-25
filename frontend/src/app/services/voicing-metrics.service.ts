import { Injectable } from '@angular/core';
import { ChordVoicing } from '../models/chord.model';

export interface VoicingMetrics {
  handCenter: number;
  strings: number;
  isOpen: boolean;
}

@Injectable({ providedIn: 'root' })
export class VoicingMetricsService {

  compute(frets: (number | string)[]): VoicingMetrics {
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

  /**
   * Per-string fret distance with asymmetric string-change costs:
   * - Muted → played: +1 (place a finger)
   * - Played → muted: 0 (free — just lift)
   * - Both played: fret difference
   * This matches the physical reality of guitar.
   */
  fretDistance(a: (number | string)[], b: (number | string)[]): number {
    let dist = 0;
    for (let i = 0; i < 6; i++) {
      const af = a[i];
      const bf = b[i];
      const aOn = af !== 'x' && af !== 'X';
      const bOn = bf !== 'x' && bf !== 'X';
      if (aOn && bOn) {
        dist += Math.abs(Number(af) - Number(bf));
      } else if (!aOn && bOn) {
        dist += 1; // muted → played: place a finger
      }
      // played → muted: free
    }
    return dist;
  }

  /** Get the chord's voicing frets at its selected index. */
  fretsOf(chord: { voicings: ChordVoicing[]; selIdx: number }): (number | string)[] {
    return chord.voicings[chord.selIdx]?.frets || [];
  }
}
