import { Component, Input, Output, EventEmitter } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { SongChord } from '../../models/song.model';
import { TabRendererComponent } from '../tab-renderer/tab-renderer.component';

@Component({
  selector: 'app-chord-tile',
  standalone: true,
  imports: [FormsModule, TabRendererComponent],
  templateUrl: './chord-tile.component.html',
  styleUrls: ['./chord-tile.component.scss'],
})
export class ChordTileComponent {
  @Input() chord!: SongChord;
  @Input() isAnchor = false;
  @Output() remove = new EventEmitter<void>();
  @Output() voicingChange = new EventEmitter<number>();
  @Output() theoryClick = new EventEmitter<void>();

  get selected() {
    return this.chord.voicings?.[this.chord.selIdx];
  }
}
