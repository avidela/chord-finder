import { Component, inject, OnInit, signal } from '@angular/core';
import { Router } from '@angular/router';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { ToastService } from '../../services/toast.service';
import { SongSummary } from '../../models/song.model';

@Component({
  selector: 'app-song-library',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="library-page">
      <h2>Saved Arrangements</h2>
      @if (songs().length === 0) {
        <p class="empty">No songs saved yet.</p>
      } @else {
        <div class="song-list">
          @for (s of songs(); track s.id) {
            <div class="song-row card">
              <div class="song-info" (click)="loadSong(s.id!)">
                <strong>{{ s.title }}</strong>
                <span class="meta">Key of {{ s.key }}</span>
              </div>
              <button class="btn btn-danger btn-sm" (click)="deleteSong(s.id!)">🗑</button>
            </div>
          }
        </div>
      }
    </div>
  `,
  styles: [`
    .library-page { max-width: 40rem; margin: 0 auto; }
    h2 { font-size: 1.25rem; font-weight: 800; margin-bottom: 1.5rem; }
    .empty { color: var(--text-muted); font-style: italic; }
    .song-list { display: flex; flex-direction: column; gap: 0.75rem; }
    .song-row { display: flex; justify-content: space-between; align-items: center; }
    .song-info { cursor: pointer; flex: 1; }
    .song-info strong { display: block; font-size: 1rem; }
    .meta { font-size: 0.625rem; color: var(--text-muted); font-weight: 800; text-transform: uppercase; letter-spacing: 0.1em; }
  `],
})
export class SongLibraryComponent implements OnInit {
  private api = inject(ApiService);
  private router = inject(Router);
  private toast = inject(ToastService);
  songs = signal<SongSummary[]>([]);

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.api.listSongs().subscribe({
      next: data => this.songs.set(data.songs),
      error: () => this.songs.set([]),
    });
  }

  loadSong(id: number): void {
    this.api.getSong(id).subscribe({
      next: song => {
        // Store in session and navigate
        sessionStorage.setItem('loaded-song', JSON.stringify(song));
        this.router.navigate(['/']);
      },
      error: err => this.toast.error('Error loading song: ' + (err.error?.message || err.message)),
    });
  }

  deleteSong(id: number): void {
    this.api.deleteSong(id).subscribe({
      next: () => this.load(),
      error: err => this.toast.error('Error: ' + (err.error?.message || err.message)),
    });
  }
}
