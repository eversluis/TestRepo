# Roadmap – Personal Budget Tracker Web App

## Epic: Core Functionality

### Overview
Implement the backend API and data model for managing users, accounts, transactions, and categories.

## Issue: Design Data Model
**Priority:** High
**Dependencies:** None
### Description
Define database schema for users, accounts, categories, and transactions.
### Acceptance Criteria
- ER diagram created
- SQL migrations generated
- Model classes with basic validation
### Technical Approach
Use PostgreSQL with Prisma ORM (Node.js) or SQLAlchemy (Python). Choose based on stack preference.
@claude
---
## Issue: Implement Authentication API
**Priority:** High
**Dependencies:** Design Data Model
### Description
Create signup, login, JWT issuance, and password reset endpoints.
### Acceptance Criteria
- Secure password hashing
- JWT token with expiration
- Endpoints return proper HTTP status codes
### Technical Approach
Express (Node) with Passport‑JWT or FastAPI with PyJWT.
@claude
---
## Issue: Transaction CRUD Endpoints
**Priority:** High
**Dependencies:** Implement Authentication API
### Description
Add create, read, update, delete for transactions, with validation.
### Acceptance Criteria
- All CRUD operations work for authenticated users
- Proper input validation and error handling
### Technical Approach
RESTful routes, use service layer for business logic.
@claude
---
## Epic: Frontend UI

### Overview
Build a responsive web interface for users to interact with the budget data.

## Issue: Set Up React Project
**Priority:** High
**Dependencies:** None
### Description
Initialize a React (or Next.js) project with TypeScript and routing.
### Acceptance Criteria
- Project builds without errors
- Basic navigation structure in place
### Technical Approach
Create‑react‑app or Next.js starter, configure ESLint/Prettier.
@claude
---
## Issue: Dashboard & Summary Views
**Priority:** Medium
**Dependencies:** Transaction CRUD Endpoints, Set Up React Project
### Description
Display monthly income/expense totals, charts, and recent transactions.
### Acceptance Criteria
- Visual summary with charts (e.g., Chart.js)
- Responsive layout
### Technical Approach
Fetch data via API, use React Query for caching, render charts.
@claude
---
## Epic: Reporting & Export

### Overview
Allow users to export transaction data and generate reports.

## Issue: CSV Export Endpoint
**Priority:** Medium
**Dependencies:** Transaction CRUD Endpoints
### Description
Create an endpoint that returns user’s transactions as a CSV file.
### Acceptance Criteria
- CSV includes date, amount, category, notes
- Proper MIME type for download
### Technical Approach
Generate CSV on‑the‑fly using a library (e.g., csv‑writer).
@claude
---
## Issue: Export UI Button
**Priority:** Medium
**Dependencies:** CSV Export Endpoint, Dashboard & Summary Views
### Description
Add a button on the dashboard to download the CSV export.
### Acceptance Criteria
- Clicking triggers download
- Handles loading and errors gracefully
### Technical Approach
Call export API, create Blob, trigger download.
@claude
---
## Epic: Deployment & DevOps

### Overview
Set up CI/CD, environment, and hosting.

## Issue: Dockerize Application
**Priority:** Low
**Dependencies:** Core Functionality, Frontend UI
### Description
Create Dockerfiles for backend and frontend, compose them.
### Acceptance Criteria
- `docker-compose up` runs the full stack locally
- Environment variables configurable
### Technical Approach
Multi‑stage builds, use .env files.
@claude
---
## Issue: GitHub Actions CI
**Priority:** Low
**Dependencies:** Dockerize Application
### Description
Add CI workflow to lint, test, and build on pushes.
### Acceptance Criteria
- Workflow passes on PRs
- Artifacts cached for speed
### Technical Approach
Use standard actions for Node/Python, Docker.
@claude
---
