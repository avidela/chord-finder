import { Component, inject } from '@angular/core';
import { RouterModule } from '@angular/router';
import { ThemeService } from './services/theme.service';
import { AuthService } from './services/auth.service';
import { SwUpdateService } from './services/sw-update.service';
import { ToastComponent } from './components/toast/toast.component';
import { AsyncPipe } from '@angular/common';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterModule, AsyncPipe, ToastComponent],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.scss'],
})
export class AppComponent {
  theme = inject(ThemeService);
  auth = inject(AuthService);
  sw = inject(SwUpdateService);
  auth$ = this.auth.auth$;
}
