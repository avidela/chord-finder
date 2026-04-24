import { Component, inject, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { ThemeService } from '../../services/theme.service';
import { SongEditorState } from '../../services/song-editor-state.service';
import { ChordTileComponent } from '../../components/chord-tile/chord-tile.component';
import { AddChordPanelComponent } from '../../components/add-chord-panel/add-chord-panel.component';
import { ChordExplorerComponent } from '../../components/chord-explorer/chord-explorer.component';
import { TheoryCardComponent } from '../../components/theory-card/theory-card.component';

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

  title = this.state.title;
  selectedKey = this.state.selectedKey;
  sections = this.state.sections;
  diatonic = this.state.diatonic;
  selectedChord = this.state.selectedChord;

  ngOnInit(): void { this.state.init(); }

  loadKey = (key: string) => this.state.loadKey(key);
  addSection = () => this.state.addSection();
  removeSection = (id: string) => this.state.removeSection(id);
  updateSectionName = (id: string, name: string) => this.state.updateSectionName(id, name);
  addChord = (sectionId: string, root: string, quality: string) => this.state.addChord(sectionId, root, quality);
  addBreak = (sectionId: string) => this.state.addBreak(sectionId);
  removeChord = (sectionId: string, chordId: string) => this.state.removeChord(sectionId, chordId);
  onVoicingChange = (sectionId: string, chordId: string, idx: number) => this.state.onVoicingChange(sectionId, chordId, idx);
  selectChord = (sectionId: string, chordId: string) => this.state.selectChord(sectionId, chordId);
  saveSong = () => this.state.saveSong();
}
