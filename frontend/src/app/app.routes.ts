import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () => import('./pages/public-songs/public-songs.component').then(m => m.PublicSongsComponent),
  },
  {
    path: 'song/:id',
    loadComponent: () => import('./pages/public-song-view/public-song-view.component').then(m => m.PublicSongViewComponent),
  },
  {
    path: 'editor',
    loadComponent: () => import('./pages/song-editor/song-editor.component').then(m => m.SongEditorComponent),
  },
  {
    path: 'library',
    loadComponent: () => import('./pages/song-library/song-library.component').then(m => m.SongLibraryComponent),
  },
  {
    path: 'login',
    loadComponent: () => import('./pages/login/login.component').then(m => m.LoginComponent),
  },
  {
    path: 'register',
    loadComponent: () => import('./pages/login/login.component').then(m => m.LoginComponent),
  },
];
