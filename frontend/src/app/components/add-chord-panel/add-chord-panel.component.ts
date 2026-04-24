import { Component, Input, Output, EventEmitter } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { DiatonicChord } from '../../models/key.model';

@Component({
  selector: 'app-add-chord-panel',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './add-chord-panel.component.html',
  styleUrls: ['./add-chord-panel.component.scss'],
})
export class AddChordPanelComponent {
  @Input() key = '';
  @Input() diatonic: DiatonicChord[] = [];
  @Output() add = new EventEmitter<{ root: string; quality: string }>();
  @Output() addBreak = new EventEmitter<void>();

  manualRoot = 'A';
  manualQuality = 'major';
}
