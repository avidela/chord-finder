import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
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
];
