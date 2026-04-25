import { Component, Input, Output, EventEmitter, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { SongChord } from '../../models/song.model';
import { ChordVoicing } from '../../models/chord.model';
import { SongEditorState } from '../../services/song-editor-state.service';
import { TabRendererComponent } from '../tab-renderer/tab-renderer.component';

@Component({
  selector: 'app-chord-tile',
  standalone: true,
  imports: [FormsModule, TabRendererComponent],
  templateUrl: './chord-tile.component.html',
  styleUrls: ['./chord-tile.component.scss'],
})
export class ChordTileComponent {
  state = inject(SongEditorState);

  @Input() chord!: SongChord;
  @Input() isAnchor = false;
  @Input() hideControls = false;
  @Output() remove = new EventEmitter<void>();
  @Output() voicingChange = new EventEmitter<number>();
  @Output() theoryClick = new EventEmitter<void>();

  showVoicingDropdown = signal(false);

  prevVoicing(filtered: ChordVoicing[]): void {
    if (filtered.length < 2) return;
    const currentIdx = filtered.indexOf(this.chord.voicings[this.chord.selIdx]);
    const prevIdx = currentIdx <= 0 ? filtered.length - 1 : currentIdx - 1;
    const actualIdx = this.chord.voicings.indexOf(filtered[prevIdx]);
    if (actualIdx >= 0) this.voicingChange.emit(actualIdx);
  }

  nextVoicing(filtered: ChordVoicing[]): void {
    if (filtered.length < 2) return;
    const currentIdx = filtered.indexOf(this.chord.voicings[this.chord.selIdx]);
    const nextIdx = currentIdx >= filtered.length - 1 ? 0 : currentIdx + 1;
    const actualIdx = this.chord.voicings.indexOf(filtered[nextIdx]);
    if (actualIdx >= 0) this.voicingChange.emit(actualIdx);
  }

  jumpToVoicing(idx: number): void {
    this.voicingChange.emit(idx);
  }
}
