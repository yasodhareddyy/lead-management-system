# Task B – Assessment and Improvement Plan

## 1. Assessment of the current codebase
The current implementation is functional but still needs improvement before it could be trusted in a production environment.

### Issues to fix first
1. Authentication is currently basic and uses plaintext credentials.
   - Risk: credentials are easy to expose and hard to rotate safely.
2. The app uses a single SQLite file and lacks backup and migration strategy.
   - Risk: data loss and scaling problems.
3. The app has no real deployment pipeline or environment configuration.
   - Risk: inconsistent deployments and weak production safety.
4. Error handling and validation are minimal.
   - Risk: malformed data can break the workflow.

## 2. Migration plan
### Week 1
- Introduce environment-based configuration
- Add stronger validation and structured error handling
- Add role-based guards for every sensitive action

### Month 1
- Move to PostgreSQL or MySQL
- Add migrations and proper logging
- Add CI/CD and deployment automation

### Quarter 1
- Introduce a proper frontend framework like React
- Add audit logs, API versioning, and monitoring
- Build a more robust permission and notification system

## 3. Concrete refactor example
Before:
- Business logic and database access were embedded directly in route handlers.

After:
- Route handlers delegate to small service-style functions and reuse shared logic.

This improves readability, testability, and maintainability.

## 4. Engineering standards to introduce
- Use environment variables for secrets and configuration
- Validate input on both client and server
- Write automated tests for core flows
- Keep route handlers thin and move logic to service modules
- Review all changes through a PR process
