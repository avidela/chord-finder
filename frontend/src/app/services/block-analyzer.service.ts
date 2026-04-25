import { Injectable } from '@angular/core';
import { SongChord, BlockCharacter } from '../models/song.model';

/**
 * Character blocks are separated only by `character_change` elements.
 * `break` elements are just pauses — they keep the same character block
 * so voice leading continues naturally across line breaks.
 */
@Injectable({ providedIn: 'root' })
export class BlockAnalyzerService {

  /** Get chords in the current character block (from the end backward). */
  currentBlock(chords: SongChord[]): SongChord[] {
    const block: SongChord[] = [];
    for (let i = chords.length - 1; i >= 0; i--) {
      if (chords[i].type === 'character_change') break;
      if (chords[i].type === 'break') continue;
      block.unshift(chords[i]);
    }
    return block;
  }

  /** Find start of the character block containing fromIdx. */
  findBlockStart(chords: SongChord[], fromIdx: number): number {
    let start = fromIdx;
    while (start > 0 && chords[start - 1].type !== 'character_change') {
      start--;
    }
    return start;
  }

  /** Find end of the character block starting at startIdx. */
  findBlockEnd(chords: SongChord[], startIdx: number): number {
    let end = startIdx;
    while (end + 1 < chords.length && chords[end + 1].type !== 'character_change') {
      end++;
    }
    return end;
  }

  /** Get the character for a block. */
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
