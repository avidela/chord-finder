import { Component, Input, inject, signal } from '@angular/core';
import { ApiService } from '../../services/api.service';
import { SongChord } from '../../models/song.model';

@Component({
  selector: 'app-theory-card',
  standalone: true,
  templateUrl: './theory-card.component.html',
  styleUrls: ['./theory-card.component.scss'],
})
export class TheoryCardComponent {
  private api = inject(ApiService);
  content = signal<string | null>(null);

  @Input() set chord(value: SongChord | undefined) {
    if (!value || value.type === 'break') { this.content.set(null); return; }
    const v = value.voicings[value.selIdx];
    const q = value.quality === 'major' ? '' : value.quality;
    this.api.getTheory(`${value.root}${q}`).subscribe({
      next: t => this.content.set(`<h3>${value.root} ${value.quality}</h3>
        <p class="voicing-name">${v?.name || 'Voicing'}</p>
        <div class="theory-detail"><strong>Notes:</strong> ${t.spelling}<br><strong>Formula:</strong> ${t.formula}</div>`),
      error: () => this.content.set(`<h3>${value.root} ${value.quality}</h3>
        <p class="voicing-name">${v?.name || 'Voicing'}</p>`),
    });
  }
}
