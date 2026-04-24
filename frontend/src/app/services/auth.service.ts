import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable, tap } from 'rxjs';

interface AuthState {
  token: string | null;
  username: string | null;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private state = new BehaviorSubject<AuthState>(this.loadState());
  auth$ = this.state.asObservable();

  get token(): string | null {
    return this.state.value.token;
  }

  get isLoggedIn(): boolean {
    return !!this.token;
  }

  register(username: string, password: string): Observable<any> {
    return this.http.post('/auth/register', { username, password });
  }

  login(username: string, password: string): Observable<{ token: string }> {
    return this.http.post<{ token: string }>('/auth/login', { username, password }).pipe(
      tap(res => this.saveState(res.token, username)),
    );
  }

  logout(): void {
    this.saveState(null, null);
  }

  private saveState(token: string | null, username: string | null): void {
    const s: AuthState = { token, username };
    localStorage.setItem('auth', JSON.stringify(s));
    this.state.next(s);
  }

  private loadState(): AuthState {
    try {
      return JSON.parse(localStorage.getItem('auth') || '{}');
    } catch {
      return { token: null, username: null };
    }
  }
}
