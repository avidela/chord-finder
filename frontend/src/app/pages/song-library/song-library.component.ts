import { Component, inject, OnInit, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { ToastService } from '../../services/toast.service';
import { SongSummary } from '../../models/song.model';

@Component({
  selector: 'app-song-library',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './song-library.component.html',
  styleUrls: ['./song-library.component.scss'],
})
export class SongLibraryComponent implements OnInit {
  private api = inject(ApiService);
  private router = inject(Router);
  private toast = inject(ToastService);

  tab = signal<'songs' | 'setlists'>('songs');
  songs = signal<SongSummary[]>([]);
  songbooks = signal<{ id: number; name: string; song_count: number }[]>([]);
  selectedSongbook = signal<{ id: number; name: string; songs: { id: number; title: string; key: string }[] } | null>(null);
  newBookName = signal('');

  ngOnInit(): void { this.loadSongs(); this.loadSongbooks(); }

  loadSongs(): void {
    this.api.listSongs().subscribe({
      next: data => this.songs.set(data.songs),
      error: () => this.songs.set([]),
    });
  }

  loadSongbooks(): void {
    this.api.listSongbooks().subscribe({
      next: data => this.songbooks.set(data.songbooks),
    });
  }

  loadSong(id: number): void {
    this.api.getSong(id).subscribe({
      next: song => {
        sessionStorage.setItem('loaded-song', JSON.stringify(song));
        this.router.navigate(['/editor']);
      },
      error: err => this.toast.error('Error: ' + (err.error?.message || err.message)),
    });
  }

  deleteSong(id: number): void {
    this.api.deleteSong(id).subscribe({ next: () => this.loadSongs() });
  }

  createSongbook(): void {
    const name = this.newBookName().trim();
    if (!name) return;
    this.api.createSongbook(name).subscribe({
      next: () => { this.newBookName.set(''); this.loadSongbooks(); },
      error: err => this.toast.error(err.error?.message || 'Error'),
    });
  }

  deleteSongbook(id: number): void {
    this.api.deleteSongbook(id).subscribe({
      next: () => { this.selectedSongbook.set(null); this.loadSongbooks(); },
    });
  }

  viewSongbook(id: number): void {
    this.api.getSongbook(id).subscribe({
      next: sb => this.selectedSongbook.set(sb),
    });
  }

  addToSongbook(songbookId: number, songId: number): void {
    this.api.addSongToSongbook(songbookId, songId).subscribe({
      next: () => { this.toast.success('Added!'); this.viewSongbook(songbookId); },
      error: err => this.toast.error(err.error?.message || 'Error'),
    });
  }

  removeFromSongbook(songbookId: number, songId: number): void {
    this.api.removeSongFromSongbook(songbookId, songId).subscribe({
      next: () => this.viewSongbook(songbookId),
    });
  }

  backToSetlists(): void {
    this.selectedSongbook.set(null);
    this.loadSongbooks();
  }
}
