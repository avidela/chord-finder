import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { ToastService } from '../../services/toast.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  template: `
    <div class="login-page">
      <div class="card login-card">
        <h2>{{ isRegister ? 'Register' : 'Login' }}</h2>
        <div class="field">
          <label class="label">Username</label>
          <input class="input" [(ngModel)]="username" />
        </div>
        <div class="field">
          <label class="label">Password</label>
          <input class="input" type="password" [(ngModel)]="password" />
        </div>
        <button class="btn btn-primary" style="width:100%;justify-content:center" (click)="submit()">
          {{ isRegister ? 'Register' : 'Login' }}
        </button>
        <p class="toggle" (click)="isRegister = !isRegister">
          {{ isRegister ? 'Have an account? Login' : 'New? Register' }}
        </p>
      </div>
    </div>
  `,
  styles: [`
    .login-page { display: flex; justify-content: center; padding-top: 4rem; }
    .login-card { width: 100%; max-width: 320px; }
    h2 { font-size: 1.25rem; font-weight: 800; margin-bottom: 1.25rem; }
    .field { margin-bottom: 1rem; }
    .toggle { text-align: center; font-size: 0.75rem; color: var(--primary); cursor: pointer; margin-top: 1rem; }
  `],
})
export class LoginComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  private toast = inject(ToastService);

  username = '';
  password = '';
  isRegister = false;

  submit(): void {
    const req = this.isRegister
      ? this.auth.register(this.username, this.password)
      : this.auth.login(this.username, this.password);
    req.subscribe({
      next: () => this.router.navigate(['/']),
      error: err => this.toast.error(err.error?.message || 'Error'),
    });
  }
}
