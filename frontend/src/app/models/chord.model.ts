export interface ChordVoicing {
  id: number;
  name: string;
  frets: (number | string)[];
  fingers: (number | string)[];
  formatted_tab: string;
}

export interface ChordData {
  chord: string;
  root: string;
  quality: string;
  notes: string[];
  spelling: string;
  formula: string;
  voicings: ChordVoicing[];
  count: number;
}

export interface VoiceLedItem {
  chord_name: string;
  voicing_id: number;
  voicing_frets: (number | string)[];
  voicing_fingers: (number | string)[];
  voicing_name: string;
  formatted_tab: string;
}
