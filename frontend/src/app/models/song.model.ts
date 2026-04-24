import { ChordVoicing } from './chord.model';

export interface SongChord {
  id: string;
  root: string;
  quality: string;
  voicings: ChordVoicing[];
  selIdx: number;
  type?: 'break';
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
