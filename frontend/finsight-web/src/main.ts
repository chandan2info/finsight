import { Component } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';
import { provideRouter, RouterOutlet } from '@angular/router';
import { APP_ROUTES } from './app.routes';

@Component({
  selector: 'finsight-root',
  standalone: true,
  imports: [RouterOutlet],
  template: '<router-outlet />'
})
class AppComponent {}

bootstrapApplication(AppComponent, {
  providers: [provideRouter(APP_ROUTES)]
}).catch(error => console.error(error));
