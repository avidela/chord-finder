import { Injectable, inject } from '@angular/core';
import { SwUpdate, VersionReadyEvent } from '@angular/service-worker';
import { ToastService } from './toast.service';
import { filter } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class SwUpdateService {
  private sw = inject(SwUpdate, { optional: true });
  private toast = inject(ToastService);

  constructor() {
    this.sw?.versionUpdates
      .pipe(filter((e): e is VersionReadyEvent => e.type === 'VERSION_READY'))
      .subscribe(() => {
        this.toast.info('🔄 Update available — installing…');
        this.sw?.activateUpdate().then(() => document.location.reload());
      });
  }

  /** Force clear all caches and reload the app. Works for PWA on iPhone. */
  async forceReload(): Promise<void> {
    if ('serviceWorker' in navigator) {
      const registrations = await navigator.serviceWorker.getRegistrations();
      for (const reg of registrations) {
        await reg.unregister();
      }
    }
    if ('caches' in window) {
      const keys = await caches.keys();
      await Promise.all(keys.map(k => caches.delete(k)));
    }
    localStorage.setItem('force-clear', Date.now().toString());
    window.location.reload();
  }
}
