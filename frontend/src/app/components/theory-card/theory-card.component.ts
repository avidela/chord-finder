import { Component, Input, signal } from '@angular/core';
import { SongChord } from '../../models/song.model';

@Component({
  selector: 'app-theory-card',
  standalone: true,
  templateUrl: './theory-card.component.html',
  styleUrls: ['./theory-card.component.scss'],
})
export class TheoryCardComponent {
  content = signal<string | null>(null);

  @Input() set chord(value: SongChord | undefined) {
    if (!value || value.type === 'break' || value.type === 'character_change') {
      this.content.set(null);
      return;
    }
    const v = value.voicings[value.selIdx];
    if (!v) { this.content.set(null); return; }

    const ins = v.insights;
    const lines: string[] = [];

    lines.push(`<h3>${value.root} ${value.quality}</h3>`);
    lines.push(`<p class="voicing-name">${v.name}</p>`);

    lines.push('<div class="theory-detail">');

    // Notes actually played
    if (ins?.notes_played?.length) {
      lines.push(`<strong>Notes:</strong> ${ins.notes_played.join(', ')}`);
    }

    // Bass note
    if (ins?.bass_note) {
      const fn = ins.bass_function === 'root' ? 'root position' : `${ins.bass_note} in ${ins.bass_function}`;
      lines.push(`<br><strong>Bass:</strong> ${ins.bass_note} · ${fn}`);
    }

    // CAGED shape
    if (ins?.caged) {
      lines.push(`<br><strong>CAGED:</strong> ${ins.caged} shape`);
    }

    // String count
    if (ins?.string_count) {
      lines.push(`<br><strong>Strings:</strong> ${ins.string_count}/${ins.mute_pattern?.length || 6}`);
    }

    // Mute pattern
    if (ins?.mute_pattern) {
      const muted = ins.mute_pattern.split('').filter(c => c === 'x').length;
      if (muted > 0) {
        lines.push(` · ${muted} muted`);
      }
    }

    lines.push('</div>');

    this.content.set(lines.join('\n'));
  }
}
