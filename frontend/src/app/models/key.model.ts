export interface DiatonicChord {
  numeral: string;
  root: string;
  quality: string;
  name: string;
}

export interface ProgressionTemplate {
  name: string;
  numerals: string[];
  desc: string;
}

export interface KeyData {
  key: string;
  type: string;
  diatonic_chords: DiatonicChord[];
  common_progressions: ProgressionTemplate[];
}
