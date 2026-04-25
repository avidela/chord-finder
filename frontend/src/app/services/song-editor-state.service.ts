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

  addChord(sectionId: string, root: string, quality: string): void {
    const q = quality === 'major' ? '' : quality;
    this.api.getChord(`${root}${q}`).subscribe({
      next: data => this.sections.update(s => s.map(sec => {
        if (sec.id !== sectionId) return sec;
        const char = this.blockCharacter(sec.chords);
        const c = this.newChord(root, quality, data.voicings, this.vl.pickBestVoicing(sec.chords, data.voicings, char));
        return { ...sec, chords: [...sec.chords, c] };
      })),
      error: err => this.toast.error(`Chord ${root}${q} not found: ${err.error?.error || err.message}`),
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
      this.vl.recalcVoiceLeading(chords, idx);
      return { ...sec, chords };
    }));
  }

  onVoicingChange(sectionId: string, chordId: string, selIdx: number): void {
    this.sections.update(s => s.map(sec => {
      if (sec.id !== sectionId) return sec;
      const chords = sec.chords.map(c => c.id === chordId ? { ...c, selIdx } : c);
      this.vl.recalcVoiceLeading(chords, sec.chords.findIndex(c => c.id === chordId) + 1);
      return { ...sec, chords };
    }));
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

  /** Get character for the current block (trailing character_change, or 'intimate'). */
  private blockCharacter(chords: SongChord[]): BlockCharacter {
    for (let i = chords.length - 1; i >= 0; i--) {
      const c = chords[i];
      if (c.type === 'character_change' && c.character) return c.character;
      if (c.type === 'break') break;
    }
    return 'intimate';
  }
}
