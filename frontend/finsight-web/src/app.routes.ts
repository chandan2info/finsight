import { Component } from '@angular/core';
import { RouterLink, Routes } from '@angular/router';

@Component({
  selector: 'finsight-platform-home',
  standalone: true,
  template: `
    <main class="shell">
      <p class="eyebrow">FINANCIAL INTELLIGENCE PLATFORM</p>
      <h1>FinSight</h1>
      <p class="intro">Your complete financial picture, thoughtfully connected.</p>
      <p class="status">Platform foundation is running.</p>
    </main>
  `,
  styles: [`
    :host { display: block; min-height: 100vh; }
    .shell { max-width: 880px; margin: 0 auto; padding: 12vh 2rem; }
    .eyebrow { color: #397d78; font-size: .75rem; letter-spacing: .16em; font-weight: 700; }
    h1 { margin: 1rem 0; color: #123d3b; font-size: clamp(3rem, 8vw, 5.5rem); }
    .intro { color: #425b59; font-size: 1.25rem; }
    .status { margin-top: 3rem; padding: 1rem 1.25rem; border-left: 3px solid #397d78; background: #eff7f5; }
  `]
})
export class PlatformHomeComponent {}

@Component({
  selector: 'finsight-not-found',
  standalone: true,
  imports: [RouterLink],
  template: `
    <main class="not-found">
      <p class="eyebrow">FINSIGHT PLATFORM</p>
      <h1>Page not found</h1>
      <p>The address may be incorrect, or the page may not exist yet.</p>
      <a routerLink="/">Return to the platform home</a>
    </main>
  `,
  styles: [`
    :host { display: block; min-height: 100vh; }
    .not-found { max-width: 720px; margin: 0 auto; padding: 12vh 2rem; color: #183a38; }
    .eyebrow { color: #397d78; font-size: .75rem; letter-spacing: .16em; font-weight: 700; }
    h1 { margin: 1rem 0; font-size: clamp(2.5rem, 7vw, 4rem); color: #123d3b; }
    a { color: #176d66; font-weight: 650; }
  `]
})
export class NotFoundPageComponent {}

export const APP_ROUTES: Routes = [
  { path: '', pathMatch: 'full', component: PlatformHomeComponent },
  { path: '**', component: NotFoundPageComponent }
];
