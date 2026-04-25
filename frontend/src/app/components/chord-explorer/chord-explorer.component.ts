import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { ToastService } from '../../services/toast.service';
import { TabRendererComponent } from '../tab-renderer/tab-renderer.component';

@Component({
  selector: 'app-chord-explorer',
  standalone: true,
  imports: [FormsModule, TabRendererComponent],
  templateUrl: './chord-explorer.component.html',
  styleUrls: ['./chord-explorer.component.scss'],
})
export class ChordExplorerComponent {
  private api = inject(ApiService);
  private toast = inject(ToastService);

  root = 'A';
  quality = 'major';
  frets = signal<(number | string)[] | null>(null);
  fingers = signal<(number | string)[] | null>(null);

  private chordName(root: string, quality: string): string {
    const q = quality.toLowerCase();
    if (q === 'major' || q === '') return root;
    if (q === 'minor') return root + 'm';
    if (q === 'diminished') return root + 'dim';
    return root + q;
  }

  lookup(): void {
    this.api.getChord(this.chordName(this.root, this.quality)).subscribe({
      next: data => {
        this.frets.set(data.voicings[0]?.frets || []);
        this.fingers.set(data.voicings[0]?.fingers || null);
      },
      error: err => this.toast.error(err.error?.error || 'Not found'),
    });
  }
}
