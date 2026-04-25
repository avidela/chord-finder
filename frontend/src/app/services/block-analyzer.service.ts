import { Injectable } from '@angular/core';
import { SongChord, BlockCharacter } from '../models/song.model';

@Injectable({ providedIn: 'root' })
export class BlockAnalyzerService {

  /** Get chords in the current block (from the end backward). */
  currentBlock(chords: SongChord[]): SongChord[] {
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
  findBlockStart(chords: SongChord[], fromIdx: number): number {
    let start = fromIdx;
    while (start > 0 && chords[start - 1].type !== 'break' && chords[start - 1].type !== 'character_change') {
      start--;
    }
    return start;
  }

  /** Find end index of the block starting at startIdx. */
  findBlockEnd(chords: SongChord[], startIdx: number): number {
    let end = startIdx;
    while (end + 1 < chords.length && chords[end + 1].type !== 'break' && chords[end + 1].type !== 'character_change') {
      end++;
    }
    return end;
  }

  /** Get the character for a block (from the character_change that preceded it, or default). */
  blockCharacter(chords: SongChord[], blockStart: number): BlockCharacter {
    if (blockStart > 0) {
      const prev = chords[blockStart - 1];
      if (prev.type === 'character_change' && prev.character) {
        return prev.character;
      }
    }
    return 'intimate';
  }
}
