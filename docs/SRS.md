# Software Requirements Specification (SRS)

## 1. Project Information

**Project Name:** OpsDesk

**Project Type:** Backend-focused Support and Incident Management Platform

**Architecture:** Modular Monolith

## 2. Problem Statement

Organizations require a centralized platform to manage support requests, assign incidents to appropriate support agents, track ticket progress and communicate updates efficiently.

OpsDesk addresses these requirements through structured ticket workflows, role-based access control, asynchronous processing and real-time notifications.

## 3. Project Objectives

- Centralized ticket management.
- Secure authentication and role-based access control.
- Structured ticket assignment and lifecycle management.
- Automated background notification processing.
- Real-time ticket updates.
- Efficient database operations and caching.
- Reliable and maintainable backend architecture.
- Automated testing and deployment.

## 4. User Roles

### Customer

- Register and authenticate.
- Create and track support tickets.
- Communicate through ticket comments.
- Receive relevant ticket notifications.
- Close own resolved tickets.

### Support Agent

- View assigned tickets.
- Process assigned support requests.
- Update permitted ticket statuses.
- Communicate through ticket comments.
- Receive assignment notifications.

### Administrator

- View and manage tickets across the platform.
- Assign tickets to support teams and agents.
- Manage ticket workflows.
- Access administrative dashboard statistics.

## 5. Functional Requirements

### 5.1 Authentication and Authorization

- User registration and authentication.
- JWT-based access and refresh tokens.
- Refresh token rotation and blacklisting.
- Role-based and object-level permissions.

### 5.2 Ticket Management

- Ticket creation and assignment.
- Ticket priority management.
- Validated ticket lifecycle transitions.
- Team-based agent assignment.
- Ticket comments.
- Search, filtering, ordering and pagination.

### 5.3 Notifications

- Asynchronous email task processing using Celery.
- Real-time notifications using WebSockets.
- User-specific notification delivery.
- Retry mechanisms for supported background task failures.

Email tasks currently use the console email backend. External email delivery is outside the current implementation scope.

### 5.4 Dashboard

- Total ticket count.
- Open ticket count.
- In-progress ticket count.
- Resolved ticket count.
- Closed ticket count.
- Role-specific ticket statistics.
- Redis-based statistics caching.

## 6. Non-Functional Requirements

### Security

- JWT authentication.
- Role-based authorization.
- Input validation.
- API rate limiting.
- Environment-based secret management.
- HTTPS communication in the deployed environment.

### Performance

- Database indexing.
- ORM query optimization.
- Redis caching.
- Paginated API responses.
- Asynchronous background processing.

### Reliability

- Atomic database transactions.
- Row-level locking for concurrent ticket operations.
- Controlled ticket status transitions.
- Automated backend testing.
- Background task retry mechanisms.

### Maintainability

- Modular Django application structure.
- Dedicated service layer for business logic.
- Centralized exception handling.
- Project and API documentation.

### Observability

- Application logging.
- Service health check endpoint.
- Background task execution logs.
- Deployment and CI pipeline logs.

### Scalability

- Separation of background task processing from HTTP request handling.
- Redis-backed caching and message transport.
- Architecture designed to support future horizontal scaling.

Large-scale performance and horizontal scaling have not been validated through load testing.

## 7. Technology Stack

- Python
- Django
- Django REST Framework
- React
- Vite
- Tailwind CSS
- PostgreSQL
- Redis
- Celery
- Django Channels
- WebSockets
- Daphne
- Docker and Docker Compose
- GitHub Actions
- Render
- Neon

## 8. Testing and Deployment

- Automated backend test suite containing 102 tests.
- Automated migration consistency checks.
- Automated frontend build validation.
- Dockerized local development environment.
- Cloud deployment using free-tier infrastructure.
- Continuous integration and backend automatic deployment.

Frontend automatic deployment is configured but awaits verification.

## 9. Current Limitations

- Free-tier hosting may introduce cold-start delays.
- Email notifications use the console email backend.
- Real-time notifications are not persistently stored.
- High-availability deployment and large-scale load testing are outside the current scope.

## 10. Future Enhancements

The following features are proposed but are not part of the current implementation:

- SLA monitoring and deadline tracking.
- AI-based ticket classification.
- Automated ticket priority prediction.
- Advanced analytics and reporting.
- External SMTP email delivery.
- Persistent notification history.
- Automatic WebSocket reconnection.
- Advanced monitoring and alerting.
- Horizontal scaling and high-availability deployment.