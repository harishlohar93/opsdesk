# OpsDesk — Support & Incident Management Platform

A backend-focused support and incident management platform featuring role-based access control, transactional ticket workflows, asynchronous task processing, Redis caching, real-time notifications and automated CI/CD.

Built as part of a 30-Day Backend Engineering & System Design Challenge.

## Live Demo

- **Application:** [Launch OpsDesk](https://opsdesk-frontend-9ajk.onrender.com)
- **Backend API:** [REST API](https://opsdesk-backend-hnrv.onrender.com/api/)
- **Health Check:** [Service Status](https://opsdesk-backend-hnrv.onrender.com/api/health/)

> Hosted on free-tier infrastructure. Initial requests may experience cold-start delays.

## Core Features

### Authentication & Authorization

- JWT-based authentication using access and refresh tokens.
- Refresh token rotation and blacklisting.
- Role-based access control for customers, agents and administrators.
- Object-level permissions and role-specific data visibility.
- API rate limiting and input validation.

### Ticket Management

- Ticket creation, assignment and status management.
- Team-based agent assignment.
- Controlled ticket lifecycle transitions.
- Ticket comments and communication.
- Search, filtering, ordering and pagination.
- Role-specific dashboard statistics.

### Backend Engineering

- Service-layer architecture for business logic.
- Atomic database transactions and row-level locking.
- PostgreSQL indexing and ORM query optimization.
- Redis caching with automatic cache invalidation.
- Celery background task processing with retry mechanisms.
- Real-time WebSocket notifications using Django Channels.
- Structured logging and centralized exception handling.

### DevOps & Testing

- Dockerized local development environment.
- 102 automated backend tests.
- GitHub Actions for continuous integration.
- Automated backend deployment after successful CI checks.
- Cloud deployment with environment-based configuration.
- Health check endpoint for service monitoring.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, Django, Django REST Framework |
| Database | PostgreSQL |
| Authentication | Simple JWT |
| Caching | Redis |
| Background Processing | Celery |
| Real-Time Communication | Django Channels, WebSockets |
| Application Server | Daphne |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions, Render |
| Cloud Infrastructure | Render, Neon |

## System Architecture

```mermaid
flowchart TD
    U[Users] --> F[React Frontend]
    F -->|HTTPS REST API| B[Django REST Framework]
    F <-->|WebSocket| W[Django Channels]

    subgraph Backend Service
        B --> S[Service Layer]
        S --> O[Django ORM]
        C[Celery Worker]
        W
    end

    O --> P[(PostgreSQL)]
    B <-->|Caching and Throttling| R[(Redis)]
    S -->|Publish Tasks| R
    R -->|Consume Tasks| C
    C --> P
    S -->|Publish Notifications| R
    R <-->|Channel Layer| W
    C --> E[Console Email Backend]
```

The application follows a modular monolithic architecture. Business logic is separated from API views, while Redis and Celery support caching, real-time communication and asynchronous processing.

## User Roles

| Operation | Customer | Agent | Admin |
|---|---|---|---|
| Create support tickets | Yes | — | — |
| View own tickets | Yes | Yes | Yes |
| View assigned tickets | — | Yes | Yes |
| View all tickets | — | — | Yes |
| Assign tickets | — | — | Yes |
| Process assigned tickets | — | Yes | Yes |
| Close resolved tickets | Own tickets | Own tickets | Yes |
| Receive relevant notifications | Yes | Yes | Yes |

## Ticket Lifecycle

```mermaid
stateDiagram-v2
    [*] --> OPEN
    OPEN --> IN_PROGRESS
    IN_PROGRESS --> RESOLVED
    RESOLVED --> IN_PROGRESS: Reopen
    RESOLVED --> CLOSED
    CLOSED --> [*]
```

Ticket transitions are validated through the service layer. Database transactions and row-level locking help prevent conflicting concurrent updates.

## Database Design

The primary database entities are:

- **User:** Custom user model with role-based access.
- **Team:** Support team information.
- **TeamMember:** Team membership and membership roles.
- **Ticket:** Incident details, priority, status, ownership and assignment.
- **TicketComment:** Communication associated with a ticket.

```mermaid
erDiagram
    USER ||--o{ TEAM_MEMBER : joins
    TEAM ||--o{ TEAM_MEMBER : contains
    USER ||--o{ TICKET : creates
    USER o|--o{ TICKET : assigned
    TEAM o|--o{ TICKET : handles
    TICKET ||--o{ TICKET_COMMENT : contains
    USER ||--o{ TICKET_COMMENT : writes
```

Detailed documentation: [Database Design](docs/database-design.md)

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health/` | Service health check |
| POST | `/api/auth/register/` | User registration |
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| POST | `/api/auth/logout/` | Blacklist refresh token |
| GET | `/api/auth/me/` | Current user profile |
| GET | `/api/auth/assignment-options/` | Available teams and agents |
| GET | `/api/tickets/` | List accessible tickets |
| POST | `/api/tickets/` | Create a ticket |
| GET | `/api/tickets/{id}/` | Retrieve ticket details |
| PATCH | `/api/tickets/{id}/` | Update permitted ticket fields |
| POST | `/api/tickets/{id}/assign/` | Assign ticket |
| POST | `/api/tickets/{id}/change-status/` | Change ticket status |
| GET | `/api/tickets/{id}/comments/` | Retrieve comments |
| POST | `/api/tickets/{id}/comments/` | Add a comment |
| GET | `/api/tickets/stats/` | Dashboard statistics |

WebSocket endpoint: `/ws/notifications/`

Protected endpoints require authentication and appropriate permissions.

## Key Engineering Decisions

### Database Transactions

Ticket assignment and status changes use atomic transactions and `select_for_update()` to protect concurrent modifications.

### Redis Caching

Dashboard statistics are cached in Redis to reduce repeated database aggregation queries. Cache invalidation occurs after relevant database changes are committed.

### Asynchronous Processing

Celery handles email-related background tasks independently of the HTTP request-response cycle. Tasks are dispatched after successful database commits.

### Real-Time Notifications

Django Channels uses Redis as a channel layer to deliver user-specific notifications for relevant ticket events without requiring manual page refreshes.

### Query Optimization

Django ORM techniques such as `select_related()`, `prefetch_related()` and database indexes help reduce unnecessary database queries.

## Local Development

### Prerequisites

- Git
- Docker
- Docker Compose

### Installation

```bash
git clone https://github.com/harishlohar93/opsdesk.git
cd opsdesk
cp .env.example .env
```

Configure the required environment variables in `.env`, including application secrets and the Docker database password.

Start the services:

```bash
docker compose up --build -d
```

Check service status:

```bash
docker compose ps
```

Create an administrative account:

```bash
docker compose exec backend python manage.py createsuperuser
```

Ensure the account has the application-level ADMIN role before using administrative ticket workflows.

### Local URLs

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/api/
- Django Admin: http://localhost:8000/admin/
- Health Check: http://localhost:8000/api/health/

Stop the services:

```bash
docker compose down
```

## Testing

The backend includes 102 automated tests covering authentication, permissions, ticket workflows, validation and other backend functionality.

Run the test suite:

```bash
docker compose exec backend python manage.py test --settings=config.test_settings
```

Run Django system checks:

```bash
docker compose exec backend python manage.py check
```

## CI/CD Pipeline

```mermaid
flowchart TD
    A[Git Push] --> B[GitHub Actions]
    B --> C[Backend Tests]
    B --> D[Frontend Build]
    C --> E{All Checks Passed?}
    D --> E
    E -->|Yes| F[Render Auto-Deploy]
    E -->|No| G[Deployment Blocked]
```

GitHub Actions validates backend tests, migration consistency and frontend builds.

Backend automatic deployment has been verified. Frontend automatic deployment is configured and awaits verification through a frontend-specific change.

## Project Structure

```text
opsdesk/
├── accounts/       # Authentication and user management
├── teams/          # Teams and memberships
├── tickets/        # Ticket APIs and business logic
├── config/         # Django and Celery configuration
├── frontend/       # React application
├── docs/           # Project documentation
├── .github/        # CI workflows
├── Dockerfile
├── compose.yaml
├── start.sh
├── requirements.txt
├── manage.py
└── README.md
```

## Deployment & Limitations

OpsDesk is deployed using free-tier infrastructure:

- Render Web Service for Django, Daphne and Celery.
- Render Static Site for React.
- Neon for PostgreSQL.
- Redis-compatible cloud storage for caching, task processing and channel layers.

Current limitations:

- Free-tier backend instances may experience cold starts.
- Daphne and Celery share the deployed backend container.
- Email tasks use the console email backend rather than external SMTP delivery.
- Notifications are real-time but are not persistently stored.
- The deployment is intended for demonstration and learning rather than high-availability production workloads.

## Documentation

- [Software Requirements Specification](docs/SRS.md)
- [Database Design](docs/database-design.md)

## Author

**Harish Lohar**

B.Tech — Information Technology  (Artificial Intelligence and Robotics)
Madhav Institute of Technology & Science, Gwalior

[GitHub Profile](https://github.com/harishlohar93)

Built with a focus on backend engineering, system design, software reliability and practical deployment.