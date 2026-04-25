import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { ChordData, VoiceLedItem } from '../models/chord.model';
import { KeyData } from '../models/key.model';
import { Song as LocalSong, SongSummary } from '../models/song.model';

const BASE = '/api/v1';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  getChord(name: string): Observable<ChordData> {
    return this.http.get<ChordData>(`${BASE}/chords/${name}`);
  }

  getKey(key: string): Observable<KeyData> {
    return this.http.get<KeyData>(`${BASE}/keys/${key}`);
  }

  getTheory(chord: string): Observable<{ root: string; quality: string; notes: string[]; spelling: string; formula: string }> {
    return this.http.get<any>(`${BASE}/theory/${chord}`);
  }

  getQualities(): Observable<{ qualities: string[] }> {
    return this.http.get<{ qualities: string[] }>(`${BASE}/chord-qualities`);
  }

  voiceLeading(chordNames: string[], initialVoicingId?: number): Observable<{ progression: VoiceLedItem[] }> {
    return this.http.post<{ progression: VoiceLedItem[] }>(`${BASE}/voice-leading`, {
      chord_names: chordNames,
      initial_voicing_id: initialVoicingId,
    });
  }

  // ── Public songs ──────────────────────────────────────

  getPublicSongs(): Observable<{ songs: { id: number; title: string; key: string }[] }> {
    return this.http.get<any>(`${BASE}/songs/public`);
  }

  getPublicSong(id: number): Observable<any> {
    return this.http.get<any>(`${BASE}/songs/public/${id}`);
  }

  copySong(id: number): Observable<any> {
    return this.http.post<any>(`${BASE}/songs/${id}/copy`, {});
  }

  // ── Auth-guarded CRUD ─────────────────────────────────

  createSong(song: LocalSong): Observable<{ song_id: number }> {
    const body: any = {
      title: song.title,
      key: song.key,
      progression: song.sections,
      initial_voicing_id: song.initial_voicing_id,
    };
    if ('is_public' in song) body.is_public = (song as any).is_public;
    return this.http.post<{ song_id: number }>(`${BASE}/songs`, body);
  }

  listSongs(): Observable<{ songs: SongSummary[] }> {
    return this.http.get<{ songs: SongSummary[] }>(`${BASE}/songs`);
  }

  getSong(id: number): Observable<any> {
    return this.http.get<any>(`${BASE}/songs/${id}`);
  }

  updateSong(id: number, song: LocalSong & { is_public?: boolean }): Observable<any> {
    const body: any = {
      title: song.title,
      key: song.key,
      progression: song.sections,
    };
    if ('is_public' in song) body.is_public = song.is_public;
    return this.http.put<any>(`${BASE}/songs/${id}`, body);
  }

  deleteSong(id: number): Observable<any> {
    return this.http.delete<any>(`${BASE}/songs/${id}`);
  }

  // ── Songbooks ────────────────────────────────────────

  listSongbooks(): Observable<{ songbooks: { id: number; name: string; song_count: number }[] }> {
    return this.http.get<any>(`${BASE}/songbooks`);
  }

  createSongbook(name: string): Observable<{ songbook_id: number }> {
    return this.http.post<any>(`${BASE}/songbooks`, { name });
  }

  getSongbook(id: number): Observable<{ id: number; name: string; songs: { id: number; title: string; key: string }[] }> {
    return this.http.get<any>(`${BASE}/songbooks/${id}`);
  }

  deleteSongbook(id: number): Observable<any> {
    return this.http.delete<any>(`${BASE}/songbooks/${id}`);
  }

  addSongToSongbook(songbookId: number, songId: number): Observable<any> {
    return this.http.post<any>(`${BASE}/songbooks/${songbookId}/songs`, { song_id: songId });
  }

  removeSongFromSongbook(songbookId: number, songId: number): Observable<any> {
    return this.http.delete<any>(`${BASE}/songbooks/${songbookId}/songs/${songId}`);
  }

  /** Voice leading: pick best voicing. */
  pickVoicing(body: any): Observable<{ best_index: number; best_id?: number | null; voicings?: any[] }> {
    return this.http.post<any>(`${BASE}/voice-leading/pick`, body);
  }

  /** Voice leading: recalc progression. */
  recalcVoiceLeading(body: any): Observable<{ indices: number[] }> {
    return this.http.post<any>(`${BASE}/voice-leading/recalc`, body);
  }
}
