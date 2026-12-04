# FinSight Web

Angular 22.2.7 foundation shell with a minimal Angular Router setup. The default route renders the neutral platform landing shell; unknown paths render a not-found page. No product journeys, authentication screens, workspace provisioning, or financial feature pages are included in this foundation.

```sh
npm ci
npm run build
npm test
```


## Engineering conventions

Follow the project-wide [Engineering Coding Standards](../../docs/engineering/ENGINEERING-CODING-STANDARDS.md) for feature-based structure, standalone components, smart/presentational component boundaries, typed data access, Signals/RxJS, strict TypeScript, accessibility and frontend testing.

The current app is intentionally only a foundation shell/router. The feature structure in the standards is a target for approved feature implementation; do not create empty feature folders or mock business journeys.
