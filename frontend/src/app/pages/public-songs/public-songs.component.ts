import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-public-songs',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './public-songs.component.html',
  styleUrls: ['./public-songs.component.scss'],
})
export class PublicSongsComponent {
  private api = inject(ApiService);
  songs = signal<{ id: number; title: string; key: string }[]>([]);

  ngOnInit(): void {
    this.api.getPublicSongs().subscribe(data => this.songs.set(data.songs));
  }
}
