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

  createSong(song: LocalSong): Observable<{ song_id: number }> {
    return this.http.post<{ song_id: number }>(`${BASE}/songs`, {
      title: song.title,
      key: song.key,
      progression: song.sections,
      initial_voicing_id: song.initial_voicing_id,
    });
  }

  listSongs(): Observable<{ songs: SongSummary[] }> {
    return this.http.get<{ songs: SongSummary[] }>(`${BASE}/songs`);
  }

  getSong(id: number): Observable<any> {
    return this.http.get<any>(`${BASE}/songs/${id}`);
  }

  updateSong(id: number, song: LocalSong): Observable<any> {
    return this.http.put<any>(`${BASE}/songs/${id}`, {
      title: song.title,
      key: song.key,
      progression: song.sections,
    });
  }

  deleteSong(id: number): Observable<any> {
    return this.http.delete<any>(`${BASE}/songs/${id}`);
  }
}
