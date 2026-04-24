import { ChordVoicing } from './chord.model';

export type ChordType = 'break' | 'character_change' | undefined;
export type BlockCharacter = 'intimate' | 'building' | 'open';

export interface SongChord {
  id: string;
  root: string;
  quality: string;
  voicings: ChordVoicing[];
  selIdx: number;
  type?: ChordType;
  character?: BlockCharacter;
}

export interface SongSection {
  id: string;
  name: string;
  chords: SongChord[];
}

export interface Song {
  id?: number;
  title: string;
  key: string;
  sections: SongSection[];
  initial_voicing_id?: number;
}

export interface SongSummary {
  id: number;
  title: string;
  key: string;
}
