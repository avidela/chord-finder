import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { ThemeService } from '../../services/theme.service';
import { SongEditorState } from '../../services/song-editor-state.service';
import { ChordTileComponent } from '../../components/chord-tile/chord-tile.component';
import { AddChordPanelComponent } from '../../components/add-chord-panel/add-chord-panel.component';
import { ChordExplorerComponent } from '../../components/chord-explorer/chord-explorer.component';
import { TheoryCardComponent } from '../../components/theory-card/theory-card.component';
import { BlockCharacter } from '../../models/song.model';

@Component({
  selector: 'app-song-editor',
  standalone: true,
  imports: [CommonModule, FormsModule, ChordTileComponent, AddChordPanelComponent, ChordExplorerComponent, TheoryCardComponent],
  providers: [SongEditorState],
  templateUrl: './song-editor.component.html',
  styleUrls: ['./song-editor.component.scss'],
})
export class SongEditorComponent implements OnInit {
  theme = inject(ThemeService);
  readonly state = inject(SongEditorState);

  readonly viewMode = signal<'edit' | 'perform'>('edit');

  title = this.state.title;
  selectedKey = this.state.selectedKey;
  sections = this.state.sections;
  diatonic = this.state.diatonic;
  selectedChord = this.state.selectedChord;
  isPublic = this.state.isPublic;

  // Filter state (exposed from state)
  showFilters = this.state.showFilters;
  fretMin = this.state.fretMin;
  fretMax = this.state.fretMax;
  minStrings = this.state.minStrings;
  maxStrings = this.state.maxStrings;
  resetFilters = () => this.state.resetFilters();

  ngOnInit(): void { this.state.init(); }

  loadKey = (key: string) => this.state.loadKey(key);
  addSection = () => this.state.addSection();
  removeSection = (id: string) => this.state.removeSection(id);
  updateSectionName = (id: string, name: string) => this.state.updateSectionName(id, name);
  addChord = (sectionId: string, root: string, quality: string) => this.state.addChord(sectionId, root, quality);
  addBreak = (sectionId: string) => this.state.addBreak(sectionId);
  addCharacterChange = (sectionId: string, character: BlockCharacter) => this.state.addCharacterChange(sectionId, character);
  updateCharacter = (sectionId: string, chordId: string, character: BlockCharacter) => this.state.updateCharacter(sectionId, chordId, character);
  removeChord = (sectionId: string, chordId: string) => this.state.removeChord(sectionId, chordId);
  onVoicingChange = (sectionId: string, chordId: string, idx: number) => this.state.onVoicingChange(sectionId, chordId, idx);
  selectChord = (sectionId: string, chordId: string) => this.state.selectChord(sectionId, chordId);
  saveSong = () => this.state.saveSong();

  onFretChange(key: 'fretMin' | 'fretMax', value: string): void {
    const num = value === '' ? null : parseInt(value, 10);
    if (num !== null && (isNaN(num) || num < 0)) return;
    (this.state[key] as any).set(num);
  }

  characterLabel(char: BlockCharacter): string {
    return { intimate: 'Intimate', building: 'Building', open: 'Open' }[char] || char;
  }

  cycleChar(sectionId: string, chordId: string, current?: BlockCharacter): void {
    const chars: BlockCharacter[] = ['intimate', 'building', 'open'];
    const idx = chars.indexOf(current || 'intimate');
    const next = chars[(idx + 1) % chars.length];
    this.updateCharacter(sectionId, chordId, next);
  }
}
