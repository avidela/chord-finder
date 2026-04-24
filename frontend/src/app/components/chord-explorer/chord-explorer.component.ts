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

  lookup(): void {
    const q = this.quality === 'major' ? '' : this.quality;
    this.api.getChord(`${this.root}${q}`).subscribe({
      next: data => {
        this.frets.set(data.voicings[0]?.frets || []);
        this.fingers.set(data.voicings[0]?.fingers || null);
      },
      error: err => this.toast.error(err.error?.error || 'Not found'),
    });
  }
}
