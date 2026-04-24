import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { ToastService } from '../../services/toast.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.scss'],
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
