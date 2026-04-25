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
  templateUrl: './public-song-view.component.html',
  styleUrls: ['./public-song-view.component.scss'],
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
