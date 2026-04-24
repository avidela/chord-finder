import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { ThemeService } from '../../services/theme.service';
import { ToastService } from '../../services/toast.service';
import { TabRendererComponent } from '../../components/tab-renderer.component';
import { DiatonicChord, ProgressionTemplate } from '../../models/key.model';
import { ChordVoicing } from '../../models/chord.model';
import { SongSection, SongChord } from '../../models/song.model';

@Component({
  selector: 'app-song-editor',
  standalone: true,
  imports: [CommonModule, FormsModule, TabRendererComponent],
  templateUrl: './song-editor.component.html',
  styleUrls: ['./song-editor.component.scss'],
})
export class SongEditorComponent implements OnInit {
  private api = inject(ApiService);
  theme = inject(ThemeService);
  private toast = inject(ToastService);

  title = 'New Arrangement';
  selectedKey = signal('C');
  sections = signal<SongSection[]>([this.newSection('Verse 1')]);
  diatonic = signal<DiatonicChord[]>([]);
  progressions = signal<ProgressionTemplate[]>([]);
  theoryContent = signal('<p class="hint">Click a chord to see insights…</p>');

  // Explorer
  explorerRoot = 'A';
  explorerQuality = 'major';
  explorerTab = signal('');
  showExplorer = signal(false);

  // Manual add inputs per section (keyed by section id)
  manualRoot: Record<string, string> = {};
  manualQuality: Record<string, string> = {};

  chordsInKey = signal<Record<string, [string, string]>>({});

  ngOnInit(): void {
    this.loadKey(this.selectedKey());
    this.loadSongFromSession();
  }

  loadSongFromSession(): void {
    const raw = sessionStorage.getItem('loaded-song');
    if (!raw) return;
    sessionStorage.removeItem('loaded-song');
    try {
      const song = JSON.parse(raw);
      this.title = song.title || 'New Arrangement';
      this.selectedKey.set(song.key || 'C');
      this.loadKey(this.selectedKey());
      if (song.progression && Array.isArray(song.progression)) {
        this.sections.set(song.progression);
      }
    } catch { /* ignore */ }
  }

  loadKey(key: string): void {
    this.selectedKey.set(key);
    this.api.getKey(key).subscribe({
      next: data => {
        this.diatonic.set(data.diatonic_chords);
        this.progressions.set(data.common_progressions);
        const map: Record<string, [string, string]> = {};
        for (const c of data.diatonic_chords) {
          map[c.numeral] = [c.root, c.quality];
        }
        this.chordsInKey.set(map);
      },
      error: () => this.diatonic.set([]),
    });
  }

  // ── Sections ──────────────────────────────────────

  newSection(name: string): SongSection {
    return { id: crypto.randomUUID(), name, chords: [] };
  }

  addSection(): void {
    this.sections.update(s => [...s, this.newSection('New Section')]);
  }

  removeSection(id: string): void {
    this.sections.update(s => s.filter(sec => sec.id !== id));
  }

  updateSectionName(id: string, name: string): void {
    this.sections.update(s => s.map(sec => sec.id === id ? { ...sec, name } : sec));
  }

  // ── Chords ────────────────────────────────────────

  addChord(sectionId: string, root: string, quality: string): void {
    this.api.getChord(`${root}${quality === 'major' ? '' : quality}`).subscribe({
      next: data => {
        this.sections.update(s => s.map(sec => {
          if (sec.id !== sectionId) return sec;
          const chords = [...sec.chords, {
            id: crypto.randomUUID(),
            root, quality,
            voicings: data.voicings,
            selIdx: this.pickBestVoicing(sec.chords, data.voicings),
          }];
          return { ...sec, chords };
        }));
      },
      error: err => this.toast.error(`Chord ${root} ${quality} not found: ${err.error?.error || err.message}`),
    });
  }

  addBreak(sectionId: string): void {
    this.sections.update(s => s.map(sec => {
      if (sec.id !== sectionId) return sec;
      return { ...sec, chords: [...sec.chords, { id: crypto.randomUUID(), root: '', quality: '', voicings: [], selIdx: 0, type: 'break' as const }] };
    }));
  }

  removeBreak(sectionId: string, chordId: string): void {
    this.removeChord(sectionId, chordId);
  }

  removeChord(sectionId: string, chordId: string): void {
    this.sections.update(s => s.map(sec => {
      if (sec.id !== sectionId) return sec;
      const idx = sec.chords.findIndex(c => c.id === chordId);
      const chords = sec.chords.filter(c => c.id !== chordId);
      // Recalculate voice leading from removal point
      this.recalcVoiceLeading(chords, idx);
      return { ...sec, chords };
    }));
  }

  onVoicingChange(sectionId: string, chordId: string, selIdx: number): void {
    this.sections.update(s => s.map(sec => {
      if (sec.id !== sectionId) return sec;
      const chords = sec.chords.map(c => c.id === chordId ? { ...c, selIdx } : c);
      const idx = sec.chords.findIndex(c => c.id === chordId);
      this.recalcVoiceLeading(chords, idx + 1);
      return { ...sec, chords };
    }));
  }

  showTheory(sectionId: string, chordId: string): void {
    const sec = this.sections().find(s => s.id === sectionId);
    const chord = sec?.chords.find(c => c.id === chordId);
    if (!chord || chord.type === 'break') return;
    const v = chord.voicings[chord.selIdx];
    this.api.getTheory(`${chord.root}${chord.quality === 'major' ? '' : chord.quality}`).subscribe({
      next: t => {
        this.theoryContent.set(`
          <h3>${chord.root} ${chord.quality}</h3>
          <p class="voicing-name">${v?.name || 'Voicing'}</p>
          <div class="theory-detail">
            <strong>Notes:</strong> ${t.spelling}<br>
            <strong>Formula:</strong> ${t.formula}
          </div>`);
      },
      error: () => {
        this.theoryContent.set(`
          <h3>${chord.root} ${chord.quality}</h3>
          <p class="voicing-name">${v?.name || 'Voicing'}</p>`);
      },
    });
  }

  // ── Explorer ──────────────────────────────────────

  exploreChord(): void {
    const q = this.explorerQuality;
    const name = `${this.explorerRoot}${q === 'major' ? '' : q}`;
    this.api.getChord(name).subscribe({
      next: data => {
        const f = data.voicings[0]?.frets || [];
        this.explorerTab.set(this.renderCompact(f));
        this.showExplorer.set(true);
      },
      error: err => this.toast.error(err.error?.error || 'Not found'),
    });
  }

  // ── Save ──────────────────────────────────────────

  saveSong(): void {
    const song = {
      title: this.title,
      key: this.selectedKey(),
      sections: this.sections(),
    };
    this.api.createSong(song).subscribe({
      next: () => this.toast.success('✓ Saved!'),
      error: err => this.toast.error('Error: ' + (err.error?.message || err.message)),
    });
  }

  // ── Voice Leading Helpers ─────────────────────────

  private pickBestVoicing(chords: SongChord[], voicings: ChordVoicing[]): number {
    const seq = chords.filter(c => c.type !== 'break');
    if (seq.length === 0) return 0;
    const prev = seq[seq.length - 1];
    const anchor = seq[0];
    return this.findBestVoicing(prev.voicings[prev.selIdx]?.frets || [], anchor.voicings[anchor.selIdx]?.frets || [], voicings);
  }

  private recalcVoiceLeading(chords: SongChord[], fromIdx: number): void {
    const seq = chords.filter(c => c.type !== 'break');
    if (seq.length < 2) return;
    const anchorFrets = seq[0].voicings[seq[0].selIdx]?.frets || [];
    let prevFrets = anchorFrets;
    for (const c of seq) {
      const ci = chords.indexOf(c);
      if (ci < fromIdx) {
        prevFrets = c.voicings[c.selIdx]?.frets || [];
        continue;
      }
      c.selIdx = this.findBestVoicing(prevFrets, anchorFrets, c.voicings);
      prevFrets = c.voicings[c.selIdx]?.frets || [];
    }
  }

  private findBestVoicing(prevFrets: (number | string)[], anchorFrets: (number | string)[], options: ChordVoicing[]): number {
    const prev = this.getChars(prevFrets);
    const anchor = this.getChars(anchorFrets);
    let best = 0;
    let low = Infinity;
    options.forEach((v, i) => {
      const cur = this.getChars(v.frets);
      const localDiff = Math.abs(prev.handCenter - cur.handCenter) * 4;
      const globalDiff = Math.abs(anchor.handCenter - cur.handCenter) * 2;
      const styleDiff = Math.abs(prev.strings - cur.strings) * 1.5;
      const openPenalty = anchor.handCenter > 2 && cur.isOpen ? 20 : 0;
      const total = localDiff + globalDiff + styleDiff + openPenalty;
      if (total < low) { low = total; best = i; }
    });
    return best;
  }

  private getChars(frets: (number | string)[]) {
    let sum = 0, count = 0, strings = 0, min = 99, max = 0;
    for (const f of frets) {
      if (f !== 'x' && f !== 'X') {
        strings++;
        const v = Number(f);
        if (v > 0) { sum += v; count++; if (v < min) min = v; if (v > max) max = v; }
        else if (v === 0) min = 0;
      }
    }
    return {
      handCenter: min === 0 ? 0 : (count > 0 ? (min + max) / 2 : 0),
      strings,
      isOpen: min === 0 && strings > 0,
    };
  }

  private renderCompact(frets: (number | string)[]): string {
    // Quick compact render for explorer
    const strings = ['e', 'B', 'G', 'D', 'A', 'E'];
    let max = 0; let min = 99; let hasO = false;
    for (const f of frets) {
      if (f !== 'x' && f !== 'X') {
        const v = Number(f);
        if (v === 0) hasO = true;
        if (v > 0 && v < min) min = v;
        if (v > max) max = v;
      }
    }
    if (min === 99) min = 1;
    const start = (hasO && min > 3) ? min - 1 : (!hasO && min > 2 ? min : 1);
    const end = Math.max(start + 2, max);
    let out = '    ';
    for (let f = start; f <= end; f++) out += f < 10 ? `${f}  ` : `${f} `;
    out += '\n';
    for (let i = 0; i < 6; i++) {
      const fVal = frets[5 - i];
      const muted = fVal === 'x' || fVal === 'X';
      const nF = muted ? 0 : Number(fVal);
      out += strings[i] + (muted ? ' x|' : nF === 0 ? ' 0|' : '  |');
      for (let f = start; f <= end; f++) {
        if (!muted && f === nF) out += '-•-|';
        else out += '---|';
      }
      out += '\n';
    }
    return out;
  }
}
