import { Injectable, inject } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { ApiService } from './api.service';
import { ChordVoicing } from '../models/chord.model';
import { SongChord, BlockCharacter } from '../models/song.model';

/**
 * Voice leading — delegates ALL scoring to the backend.
 * Frontend only sends context and receives the best index.
 */
@Injectable({ providedIn: 'root' })
export class VoiceLeadingService {
  private api = inject(ApiService);

  /** Pick the best voicing index for a new chord. */
  async pickBestVoicing(
    previousChords: SongChord[],
    voicings: ChordVoicing[],
    character: BlockCharacter = 'intimate',
    allSections?: SongChord[][],
  ): Promise<number> {
    // Build previous chord contexts across sections
    const prevCtx: any[] = [];
    if (allSections) {
      for (const sec of allSections) {
        for (const c of sec) {
          if (c.type === 'break' || c.type === 'character_change') {
            prevCtx.push({ type: c.type, character: c.character });
          } else {
            const idx = c.selIdx;
            prevCtx.push({
              frets: c.voicings[idx]?.frets || [],
              root: c.root,
              quality: c.quality,
              selIdx: idx,
              voicings: c.voicings.map(v => ({ id: v.id, frets: v.frets })),
            });
          }
        }
      }
    } else {
      for (const c of previousChords) {
        if (c.type === 'break' || c.type === 'character_change') {
          prevCtx.push({ type: c.type, character: c.character });
        } else {
          const idx = c.selIdx;
          prevCtx.push({
            frets: c.voicings[idx]?.frets || [],
            root: c.root,
            quality: c.quality,
            selIdx: idx,
            voicings: c.voicings.map(v => ({ id: v.id, frets: v.frets })),
          });
        }
      }
    }

    try {
      const result = await firstValueFrom(
        this.api.pickVoicing({
          previous_chords: prevCtx,
          options: voicings.map(v => ({ id: v.id, frets: v.frets })),
          character,
        })
      );
      return result.best_index;
    } catch {
      return 0;
    }
  }

  /** Recalculate voice leading for chords from fromIdx. */
  async recalcVoiceLeading(
    chords: SongChord[],
    fromIdx: number,
  ): Promise<number[]> {
    const chordData = chords.map(c => {
      if (c.type === 'break' || c.type === 'character_change') {
        return { type: c.type, character: c.character, root: '', quality: '', frets: [], voicings: [] };
      }
      return {
        frets: c.voicings[c.selIdx]?.frets || [],
        root: c.root,
        quality: c.quality,
        selIdx: c.selIdx,
        voicings: c.voicings.map(v => ({ id: v.id, frets: v.frets })),
      };
    });

    try {
      const result = await firstValueFrom(
        this.api.recalcVoiceLeading({ chords: chordData, from_idx: fromIdx })
      );
      return result.indices;
    } catch {
      return [];
    }
  }
}
