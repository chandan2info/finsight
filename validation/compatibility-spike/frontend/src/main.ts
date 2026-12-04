import { Component } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

@Component({
  selector: 'finsight-root',
  standalone: true,
  template: `
    <main>
      <h1>FinSight compatibility spike</h1>
      <p id="status">Angular 22 and TypeScript 6 are running.</p>
    </main>
  `
})
class AppComponent {}

bootstrapApplication(AppComponent).catch((error: unknown) => {
  console.error(error);
});
