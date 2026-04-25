import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../../services/api.service';
import { TabRendererComponent } from '../../components/tab-renderer/tab-renderer.component';
import { AuthService } from '../../services/auth.service';
import { ToastService } from '../../services/toast.service';

@Component({
  selector: 'app-public-song-view',
  standalone: true,
  imports: [RouterLink, TabRendererComponent],
  template: `
    <nav class="nav">
      <span class="logo"><a routerLink="/" style="text-decoration:none;color:inherit">Chord Finder</a></span>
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
      <a class="back" routerLink="/">← Browse</a>

      @if (song(); as s) {
        <h1>{{ s.title }}</h1>
        <p class="meta">Key of {{ s.key }} · by {{ s.author }}</p>

        @if (auth.isLoggedIn) {
          <button class="btn btn-primary" (click)="copySong()" [disabled]="copied()">
            {{ copied() ? '✓ Copied!' : 'Copy to My Songbook' }}
          </button>
        } @else {
          <a class="btn btn-outline" routerLink="/login">Sign in to save</a>
        }

        <div class="progression">
          @for (section of s.progression; track section.id) {
            <div class="section-block">
              <h3>{{ section.name }}</h3>
              <div class="chord-row">
                @for (ch of section.chords; track ch.id) {
                  @if (ch.type === 'break') {
                    <span class="brk"></span>
                  } @else if (ch.type === 'character_change') {
                    <span class="char-badge">{{ ch.character }}</span>
                  } @else {
                    <div class="chord-card">
                      <strong>{{ ch.root }} {{ ch.quality }}</strong>
                      <app-tab-renderer
                        [frets]="ch.voicings?.[ch.selIdx]?.frets || []"
                        [fingers]="ch.voicings?.[ch.selIdx]?.fingers"
                        [compact]="true" />
                      <small>{{ ch.voicings?.[ch.selIdx]?.name }}</small>
                    </div>
                  }
                }
              </div>
            </div>
          }
        </div>
      } @else {
        <p>Loading…</p>
      }
    </div>
  `,
  styles: [`
    .nav { display: flex; justify-content: space-between; align-items: center; padding: 1rem 2rem; border-bottom: 1px solid var(--border); }
    .logo { font-weight: 800; font-size: 1.125rem; }
    .nav-links { display: flex; gap: 1rem; }
    .nav-link { font-size: 0.875rem; color: var(--text-muted); text-decoration: none; font-weight: 600; }
    .nav-link:hover { color: var(--text); }
    .container { max-width: 800px; margin: 2rem auto; padding: 0 1rem; }
    .back { font-size: 0.875rem; color: var(--text-muted); text-decoration: none; }
    h1 { font-size: 1.75rem; margin: 0.5rem 0 0.25rem; }
    .meta { color: var(--text-muted); margin-bottom: 1.5rem; }
    .section-block { margin-bottom: 2rem; }
    .section-block h3 { font-size: 1.125rem; margin-bottom: 0.75rem; }
    .chord-row { display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: center; }
    .chord-card {
      background: var(--bg-muted); border-radius: var(--radius);
      padding: 0.75rem; min-width: 160px;
      border: 1px solid var(--border);
    }
    .chord-card strong { display: block; margin-bottom: 0.5rem; font-size: 0.875rem; }
    .chord-card small { display: block; margin-top: 0.5rem; font-size: 0.625rem; color: var(--text-muted); }
    .brk { width: 100%; height: 1px; }
    .char-badge {
      font-size: 0.625rem; font-weight: 800; text-transform: uppercase;
      padding: 0.125rem 0.5rem; border-radius: 999px;
      background: var(--bg-muted); color: var(--text-muted);
    }
  `],
})
export class PublicSongViewComponent {
  private api = inject(ApiService);
  private route = inject(ActivatedRoute);
  auth = inject(AuthService);
  private toast = inject(ToastService);

  song = signal<any>(null);
  copied = signal(false);

  ngOnInit(): void {
    const id = this.route.snapshot.params['id'];
    this.api.getPublicSong(id).subscribe({
      next: s => this.song.set(s),
      error: () => this.toast.error('Song not found'),
    });
  }

  copySong(): void {
    const id = this.route.snapshot.params['id'];
    this.api.copySong(id).subscribe({
      next: () => { this.copied.set(true); this.toast.success('Copied to your library!'); },
      error: err => this.toast.error(err.error?.message || 'Failed to copy'),
    });
  }
}
