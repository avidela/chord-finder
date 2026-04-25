import { Injectable, inject } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { ApiService } from './api.service';
import { SongChord, BlockCharacter } from '../models/song.model';

export interface PickResult {
  best_index: number;
  best_id?: number | null;
  voicings?: { id: number; frets: (number | string)[]; name?: string; fingers?: any; insights?: any }[];
}

@Injectable({ providedIn: 'root' })
export class VoiceLeadingService {
  private api = inject(ApiService);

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

  async pickBestVoicing(
    root: string,
    quality: string,
    previousChords: SongChord[],
    allSections?: SongChord[][],
    character?: BlockCharacter,
    filters?: { fretMin?: number | null; fretMax?: number | null; minStrings?: number; maxStrings?: number },
    songKey?: string,
  ): Promise<PickResult> {
    const prevCtx: any[] = [];
    const source = allSections ? allSections.flat() : previousChords;
    for (const c of source) {
      if (c.type === 'break' || c.type === 'character_change') {
        prevCtx.push({ type: c.type, character: c.character });
        continue;
      }
      const idx = c.selIdx;
      if (idx === undefined || !c.voicings?.[idx]) continue;
      prevCtx.push({
        frets: c.voicings[idx].frets,
        root: c.root,
        quality: c.quality,
      });
    }

    try {
      const result = await firstValueFrom(
        this.api.pickVoicing({
          previous_chords: prevCtx,
          root,
          quality,
          character: character || 'intimate',
          key: songKey || null,
          filters: {
            fretMin: filters?.fretMin ?? null,
            fretMax: filters?.fretMax ?? null,
            minStrings: filters?.minStrings ?? 0,
            maxStrings: filters?.maxStrings ?? 6,
          },
        })
      );
      return result;
    } catch {
      return { best_index: 0, best_id: null, voicings: [] };
    }
  }
}
