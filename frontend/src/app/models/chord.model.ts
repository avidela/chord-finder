export interface VoicingInsights {
  notes_played: string[];
  bass_note: string | null;
  bass_function: string | null;
  bass_interval: string | null;
  string_count: number;
  mute_pattern: string;
  caged: string | null;
}

export interface ChordVoicing {
  id: number;
  name: string;
  frets: (number | string)[];
  fingers: (number | string)[];
  formatted_tab: string;
  insights?: VoicingInsights;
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
