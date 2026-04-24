import { Component, inject } from '@angular/core';
import { ToastService } from '../services/toast.service';

@Component({
  selector: 'app-toast',
  standalone: true,
  imports: [],
  template: `
    <div class="toast-container" aria-live="polite">
      @for (t of toast.toasts(); track t.id) {
        <div class="toast toast-{{ t.type }}">
          <span class="toast-msg">{{ t.message }}</span>
          <button class="toast-close" (click)="toast.dismiss(t.id)" aria-label="Dismiss">✕</button>
        </div>
      }
    </div>
  `,
  styles: [`
    .toast-container {
      position: fixed;
      top: 1rem;
      right: 1rem;
      z-index: 9999;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
      pointer-events: none;
      max-width: 360px;
    }

    .toast {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      padding: 0.75rem 1rem;
      border-radius: var(--radius);
      box-shadow: var(--shadow-lg);
      font-size: 0.8125rem;
      font-weight: 600;
      line-height: 1.4;
      pointer-events: auto;
      animation: toast-in 0.25s ease-out;
    }

    .toast-msg { flex: 1; min-width: 0; word-break: break-word; }

    .toast-close {
      flex-shrink: 0;
      background: transparent;
      border: none;
      cursor: pointer;
      font-size: 1rem;
      line-height: 1;
      padding: 0.125rem 0.25rem;
      border-radius: 4px;
      opacity: 0.6;
      transition: opacity 0.15s;
    }
    .toast-close:hover { opacity: 1; }

    .toast-success {
      background: var(--accent-light);
      color: var(--accent);
      border: 1px solid var(--accent);
    }
    .toast-success .toast-close { color: var(--accent); }

    .toast-error {
      background: #fef2f2;
      color: var(--danger);
      border: 1px solid var(--danger);
    }
    .toast-error .toast-close { color: var(--danger); }

    .toast-info {
      background: var(--primary-light);
      color: var(--primary);
      border: 1px solid var(--primary);
    }
    .toast-info .toast-close { color: var(--primary); }

    [data-theme='dark'] .toast-error {
      background: #450a0a;
    }

    @keyframes toast-in {
      from { opacity: 0; transform: translateY(-0.5rem); }
      to   { opacity: 1; transform: translateY(0); }
    }
  `],
})
export class ToastComponent {
  toast = inject(ToastService);
}
