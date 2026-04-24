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
  templateUrl: './song-library.component.html',
  styleUrls: ['./song-library.component.scss'],
})
export class SongLibraryComponent implements OnInit {
  private api = inject(ApiService);
  private router = inject(Router);
  private toast = inject(ToastService);
  songs = signal<SongSummary[]>([]);

  ngOnInit(): void { this.load(); }

  load(): void {
    this.api.listSongs().subscribe({
      next: data => this.songs.set(data.songs),
      error: () => this.songs.set([]),
    });
  }

  loadSong(id: number): void {
    this.api.getSong(id).subscribe({
      next: song => {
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
