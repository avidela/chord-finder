import { Component, Input, Output, EventEmitter } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { KeyValuePipe } from '@angular/common';
import { DiatonicChord } from '../../models/key.model';
import { BlockCharacter } from '../../models/song.model';

const CHARACTER_LABELS: Record<BlockCharacter, { label: string; desc: string }> = {
  intimate: { label: 'Intimate', desc: 'Sparse · 3-4 strings · mid register' },
  building: { label: 'Building', desc: 'Growing · 3-5 strings · mid-high' },
  open: { label: 'Open', desc: 'Full · any strings · any register' },
};

@Component({
  selector: 'app-add-chord-panel',
  standalone: true,
  imports: [FormsModule, KeyValuePipe],
  templateUrl: './add-chord-panel.component.html',
  styleUrls: ['./add-chord-panel.component.scss'],
})
export class AddChordPanelComponent {
  @Input() key = '';
  @Input() diatonic: DiatonicChord[] = [];
  @Output() add = new EventEmitter<{ root: string; quality: string }>();
  @Output() addBreak = new EventEmitter<void>();
  @Output() addCharacterChange = new EventEmitter<BlockCharacter>();

  manualRoot = 'A';
  manualQuality = 'major';
  shiftChar: BlockCharacter = 'building';
  charLabels = CHARACTER_LABELS;

  emitCharacterChange(): void {
    this.addCharacterChange.emit(this.shiftChar);
  }
}
