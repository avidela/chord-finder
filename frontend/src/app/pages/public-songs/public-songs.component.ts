import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../services/api.service';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-public-songs',
  standalone: true,
  imports: [RouterLink],
  template: `
    <nav class="nav">
      <span class="logo">Chord Finder</span>
      <div class="nav-links">
        @if (auth.isLoggedIn) {
          <a class="nav-link" routerLink="/editor">Editor</a>
          <a class="nav-link" routerLink="/library">Library</a>
          <a class="nav-link" (click)="auth.logout()" style="cursor:pointer">Logout</a>
        } @else {
          <a class="nav-link" routerLink="/login">Sign in</a>
        }
      </div>
    </nav>

    <div class="container">
      <h1>Browse Public Songs</h1>
      <p class="subtitle">Chord arrangements shared by the community</p>

      @if (!auth.isLoggedIn) {
        <div class="actions">
          <a class="btn btn-outline" routerLink="/login">Sign in to create your own</a>
        </div>
      }

      <div class="song-list">
        @for (s of songs(); track s.id) {
          <a class="song-card" [routerLink]="['/song', s.id]">
            <strong>{{ s.title }}</strong>
            <span class="meta">Key of {{ s.key }}</span>
          </a>
        } @empty {
          <p class="empty">No public songs yet. Be the first to publish one!</p>
        }
      </div>
    </div>
  `,
  styles: [`
    .nav { display: flex; justify-content: space-between; align-items: center; padding: 1rem 2rem; border-bottom: 1px solid var(--border); }
    .logo { font-weight: 800; font-size: 1.125rem; }
    .nav-links { display: flex; gap: 1rem; }
    .nav-link { font-size: 0.875rem; color: var(--text-muted); text-decoration: none; font-weight: 600; }
    .nav-link:hover { color: var(--text); }
    .container { max-width: 600px; margin: 3rem auto; padding: 0 1rem; }
    h1 { font-size: 1.5rem; margin-bottom: 0.25rem; }
    .subtitle { color: var(--text-muted); margin-bottom: 1.5rem; }
    .actions { margin-bottom: 2rem; }
    .song-list { display: flex; flex-direction: column; gap: 0.75rem; }
    .song-card {
      display: flex; justify-content: space-between; align-items: center;
      padding: 1rem 1.25rem; border-radius: var(--radius);
      border: 2px solid var(--border);
      text-decoration: none; color: inherit;
      transition: border-color 0.15s;
    }
    .song-card:hover { border-color: var(--primary); }
    .meta { font-size: 0.75rem; color: var(--text-muted); font-weight: 600; }
    .empty { color: var(--text-muted); font-style: italic; text-align: center; padding: 3rem 0; }
  `],
})
export class PublicSongsComponent {
  private api = inject(ApiService);
  auth = inject(AuthService);
  songs = signal<{ id: number; title: string; key: string }[]>([]);

  ngOnInit(): void {
    this.api.getPublicSongs().subscribe(data => this.songs.set(data.songs));
  }
}
