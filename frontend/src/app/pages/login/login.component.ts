import { Component, computed, inject, signal } from '@angular/core';
import { Router, ActivatedRoute, RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { ToastService } from '../../services/toast.service';

interface PasswordRule {
  label: string;
  check: (pw: string) => boolean;
}

const RULES: PasswordRule[] = [
  { label: 'At least 8 characters', check: pw => pw.length >= 8 },
  { label: 'At least one letter', check: pw => /[A-Za-z]/.test(pw) },
  { label: 'At least one number', check: pw => /[0-9]/.test(pw) },
  { label: 'At least one special character', check: pw => /[!@#$%^&*(),.?":{}|<>_\-+]/.test(pw) },
];

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule, RouterLink],
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.scss'],
})
export class LoginComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);
  private toast = inject(ToastService);

  username = signal('');
  password = signal('');
  errorMsg = signal('');

  isRegister = computed(() => this.route.snapshot.url[0]?.path === 'register');

  passwordChecks = computed(() =>
    this.isRegister() ? RULES.map(r => ({ ...r, pass: r.check(this.password()) })) : [],
  );

  allPass = computed(() => this.passwordChecks().every(c => c.pass));

  submit(): void {
    this.errorMsg.set('');
    if (this.isRegister() && !this.allPass()) return;

    const req = this.isRegister()
      ? this.auth.register(this.username(), this.password())
      : this.auth.login(this.username(), this.password());

    req.subscribe({
      next: () => {
        if (this.isRegister()) {
          // Auto-login after registration
          this.auth.login(this.username(), this.password()).subscribe({
            next: () => this.router.navigate(['/editor']),
            error: () => this.router.navigate(['/login']),
          });
        } else {
          this.router.navigate(['/editor']);
        }
      },
      error: err => {
        const msg = err.error?.message || 'Error';
        if (this.isRegister()) this.errorMsg.set(msg);
        else this.toast.error(msg);
      },
    });
  }
}
