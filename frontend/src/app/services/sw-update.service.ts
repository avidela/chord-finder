import { Injectable, inject } from '@angular/core';
import { SwUpdate } from '@angular/service-worker';

@Injectable({ providedIn: 'root' })
export class SwUpdateService {
  private sw = inject(SwUpdate, { optional: true });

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
    // Clear any app-specific storage
    localStorage.setItem('force-clear', Date.now().toString());
    window.location.reload();
  }

  /** Check for updates and prompt user. */
  checkForUpdate(): void {
    if (!this.sw?.isEnabled) return;
    this.sw.checkForUpdate().then(() => {
      this.sw?.activateUpdate().then(() => document.location.reload());
    });
  }
}
