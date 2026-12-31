# opsdesk
An intelligent support and incident management platform built using Django, Django REST Framework, React, PostgreSQL, Redis, Celery and WebSockets.

## Live Deployment

- Frontend: https://opsdesk-frontend-9ajk.onrender.com
- Backend API: https://opsdesk-backend-hnrv.onrender.com/api/
- Health Check: https://opsdesk-backend-hnrv.onrender.com/api/health/

### Deployment Infrastructure

- Render — Django, Daphne, Celery and React hosting
- Neon — PostgreSQL database
- Redis — Caching, task broker and WebSocket channel layer
- GitHub Actions — Automated testing and build validation
- Render Auto-Deploy — Deployment after successful CI checks

The application runs on free-tier infrastructure.
Cold starts and intermittent latency may occur.
Email tasks currently use the console email backend.