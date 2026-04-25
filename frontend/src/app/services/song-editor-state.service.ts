import { Injectable, inject, signal } from '@angular/core';
import { ApiService } from './api.service';
import { ToastService } from './toast.service';
import { VoiceLeadingService } from './voice-leading.service';
import { DiatonicChord, ProgressionTemplate } from '../models/key.model';
import { SongSection, SongChord, BlockCharacter } from '../models/song.model';

@Injectable()
export class SongEditorState {
  private api = inject(ApiService);
  private toast = inject(ToastService);
  private vl = inject(VoiceLeadingService);

  readonly title = signal('New Arrangement');
  readonly selectedKey = signal('C');
  readonly sections = signal<SongSection[]>([]);
  readonly isPublic = signal(false);
  readonly diatonic = signal<DiatonicChord[]>([]);
  readonly progressions = signal<ProgressionTemplate[]>([]);
  readonly selectedChord = signal<SongChord | undefined>(undefined);

  // Global voicing filters
  readonly showFilters = signal(false);
  readonly fretMin = signal<number | null>(null);
  readonly fretMax = signal<number | null>(null);
  readonly minStrings = signal<number>(3);
  readonly maxStrings = signal<number>(4);

  filteredVoicingsForChord(chord: SongChord) {
    const fMin = this.fretMin();
    const fMax = this.fretMax();
    const minStr = this.minStrings();
    const maxStr = this.maxStrings();
    return chord.voicings.filter(v => {
      const frets: number[] = v.frets.map(n => (typeof n === 'string' ? -1 : n));
      const stringCount = v.frets.filter(n => typeof n === 'number' && n >= 0).length;
      const fretted = frets.filter(n => n > 0);
      if (fMin !== null && fretted.length > 0 && Math.min(...fretted) < fMin) return false;
      if (fMax !== null && fretted.length > 0 && Math.max(...fretted) > fMax) return false;
      if (stringCount < minStr) return false;
      if (stringCount > maxStr) return false;
      return true;
    });
  }

  resetFilters(): void {
    this.fretMin.set(null);
    this.fretMax.set(null);
    this.minStrings.set(0);
    this.maxStrings.set(6);
  }

  init(): void {
    this.sections.set([this.emptySection('Verse 1')]);
    this.loadKey(this.selectedKey());
    const raw = sessionStorage.getItem('loaded-song');
    if (!raw) return;
    sessionStorage.removeItem('loaded-song');
    try {
      const song = JSON.parse(raw);
      this.title.set(song.title || 'New Arrangement');
      this.selectedKey.set(song.key || 'C');
      this.loadKey(song.key || 'C');
      if (song.progression && Array.isArray(song.progression))
        this.sections.set(song.progression);
    } catch { /* ignore */ }
  }

  loadKey(key: string): void {
    this.selectedKey.set(key);
    this.api.getKey(key).subscribe({
      next: data => { this.diatonic.set(data.diatonic_chords); this.progressions.set(data.common_progressions); },
      error: () => this.diatonic.set([]),
    });
  }

  addSection(): void { this.sections.update(s => [...s, this.emptySection('New Section')]); }
  removeSection(id: string): void { this.sections.update(s => s.filter(sec => sec.id !== id)); }
  updateSectionName(id: string, name: string): void { this.sections.update(s => s.map(sec => sec.id === id ? { ...sec, name } : sec)); }

  /** Map friendly quality names to standard chord suffixes. */
  private chordName(root: string, quality: string): string {
    const q = quality.toLowerCase();
    if (q === 'major' || q === '') return root;
    if (q === 'minor') return root + 'm';
    if (q === 'diminished') return root + 'dim';
    if (q === 'augmented') return root + 'aug';
    return root + q;
  }

  addChord(sectionId: string, root: string, quality: string): void {
    const chordName = this.chordName(root, quality);
    this.api.getChord(chordName).subscribe({
      next: async data => {
        const allSections = this.sections();
        const secIdx = allSections.findIndex(s => s.id === sectionId);
        if (secIdx < 0) return;

        const sec = allSections[secIdx];
        const character = this.blockCharacter(sec.chords);

        // Context: current section chords + preceding section's last chord
        const allChords = this.allChordsInOrder(allSections, sectionId);
        const allChordArrays = allSections.map(s => s.chords);
        const idx = await this.vl.pickBestVoicing(
          sec.chords, data.voicings, character, allChordArrays,
        );

        // Ensure selected passes filter
        let finalIdx = idx;
        const proxy = { voicings: data.voicings } as SongChord;
        const filtered = this.filteredVoicingsForChord(proxy);
        if (filtered.length > 0 && !filtered.includes(data.voicings[idx])) {
          finalIdx = data.voicings.indexOf(filtered[0]);
        }

        const c = this.newChord(root, quality, data.voicings, finalIdx);
        this.sections.update(s => s.map(sec2 =>
          sec2.id === sectionId ? { ...sec2, chords: [...sec2.chords, c] } : sec2,
        ));
      },
      error: err => this.toast.error(`Chord ${chordName} not found: ${err.error?.error || err.message}`),
    });
  }

  addBreak(sid: string): void {
    const brk = this.breakChord();
    this.sections.update(s => s.map(sec => sec.id !== sid ? sec : { ...sec, chords: [...sec.chords, brk] }));
  }

  addCharacterChange(sid: string, character: BlockCharacter = 'building'): void {
    const cc = this.characterChangeChord(character);
    this.sections.update(s => s.map(sec => sec.id !== sid ? sec : { ...sec, chords: [...sec.chords, cc] }));
  }

  updateCharacter(sectionId: string, chordId: string, character: BlockCharacter): void {
    this.sections.update(s => s.map(sec => sec.id !== sectionId ? sec : {
      ...sec,
      chords: sec.chords.map(c => c.id === chordId ? { ...c, character } : c),
    }));
  }

  removeChord(sectionId: string, chordId: string): void {
    this.sections.update(s => s.map(sec => {
      if (sec.id !== sectionId) return sec;
      const idx = sec.chords.findIndex(c => c.id === chordId);
      const chords = sec.chords.filter(c => c.id !== chordId);
      this.recalcAfter(chords, idx);
      return { ...sec, chords };
    }));
  }

  onVoicingChange(sectionId: string, chordId: string, selIdx: number): void {
    this.sections.update(s => s.map(sec => {
      if (sec.id !== sectionId) return sec;
      const chords = sec.chords.map(c => c.id === chordId ? { ...c, selIdx } : c);
      this.recalcAfter(chords, sec.chords.findIndex(c => c.id === chordId) + 1);
      return { ...sec, chords };
    }));
  }

  /** Async recalc after a voicing change or removal. */
  private async recalcAfter(chords: SongChord[], fromIdx: number): Promise<void> {
    if (fromIdx >= chords.length) return;
    const newIndices = await this.vl.recalcVoiceLeading(chords, fromIdx);
    if (newIndices.length === 0) return;
    // Apply new indices to in-memory chords array (mutates in place)
    for (let i = 0; i < newIndices.length; i++) {
      const ci = fromIdx + i;
      if (ci < chords.length && chords[ci].type !== 'break' && chords[ci].type !== 'character_change') {
        chords[ci].selIdx = newIndices[i];
      }
    }
  }

  selectChord(sid: string, cid: string): void {
    const sec = this.sections().find(s => s.id === sid);
    this.selectedChord.set(sec?.chords.find(c => c.id === cid));
  }

  saveSong(): void {
    this.api.createSong({
      title: this.title(),
      key: this.selectedKey(),
      sections: this.sections(),
      is_public: this.isPublic(),
    } as any).subscribe({
      next: () => this.toast.success('✓ Saved!'),
      error: err => this.toast.error('Error: ' + (err.error?.message || err.message)),
    });
  }

  private newChord(r: string, q: string, v: any[], i: number): SongChord {
    return { id: crypto.randomUUID(), root: r, quality: q, voicings: v, selIdx: i };
  }
  private emptySection(name: string): SongSection { return { id: crypto.randomUUID(), name, chords: [] }; }
  private breakChord(): SongChord {
    return { id: crypto.randomUUID(), root: '', quality: '', voicings: [], selIdx: 0, type: 'break' };
  }
  private characterChangeChord(character: BlockCharacter): SongChord {
    return { id: crypto.randomUUID(), root: '', quality: '', voicings: [], selIdx: 0, type: 'character_change', character };
  }

  private blockCharacter(chords: SongChord[]): BlockCharacter {
    for (let i = chords.length - 1; i >= 0; i--) {
      const c = chords[i];
      if (c.type === 'character_change' && c.character) return c.character;
    }
    return 'intimate';
  }

  /** All chords across all sections in order, flattened. */
  private allChordsInOrder(sections: SongSection[], currentId: string): SongChord[] {
    const all: SongChord[] = [];
    for (const sec of sections) {
      all.push(...sec.chords);
      if (sec.id === currentId) break;
    }
    return all;
  }
}
