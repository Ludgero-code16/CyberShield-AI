# 🛡️ CyberShield AI

[![CI](https://github.com/Ludgero-code16/CyberShield-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/Ludgero-code16/CyberShield-AI/actions)

![Python](https://img.shields.io/badge/Python-3.13-blue)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57)
![Tests](https://img.shields.io/badge/Tests-13%20Passed-brightgreen)

## Intelligent Security Operations Centre

CyberShield AI is a full-stack cybersecurity training platform
designed to demonstrate security monitoring, threat detection,
incident management and machine learning.

This personal portfolio project combines software engineering,
cybersecurity and artificial intelligence within a controlled,
synthetic training environment.

## Features

- Responsive security operations dashboard
- User registration and authentication
- PBKDF2-SHA256 password hashing
- Session token management
- Authentication rate limiting
- Individual user workspace isolation
- Synthetic threat detection
- Distributed login failure detection
- Machine learning risk scoring
- Incident investigation and resolution
- Searchable security event logs
- Interactive security analytics
- CSV incident report generation
- Dark and light themes
- Automated testing
- GitHub Actions continuous integration

## Technology Stack

| Technology | Purpose |
|---|---|
| React | Frontend development |
| JavaScript | Application logic |
| CSS | Responsive user interface |
| Python | Backend development |
| FastAPI | REST API |
| SQLite | Database management |
| Scikit-learn | Machine learning |
| NumPy | Synthetic dataset generation |
| unittest | Automated testing |
| GitHub Actions | Continuous integration |

## System Architecture

```mermaid
flowchart TD
    U[User] --> F[React Frontend]
    F --> A[FastAPI Backend]
    A --> S[Authentication]
    A --> D[Detection Engine]
    D --> M[Machine Learning]
    S --> DB[(SQLite Database)]
    D --> DB
    A --> DB
```

## Machine Learning

The application uses logistic regression to calculate
advisory risk scores from synthetic cybersecurity data.

### Dataset

- Total records: 1,600
- Training records: 1,200
- Testing records: 400

### Evaluation Metrics

- Accuracy
- Precision
- Recall
- F1 score
- Confusion matrix

The model evaluates fictional security activity. Its results
do not represent real-world threat detection accuracy.

## Security Implementation

- Salted password hashing
- Hashed session tokens
- Session expiration
- Parameterised SQL queries
- Authentication rate limiting
- User-specific database access controls
- Common CSV formula-injection mitigations

## Automated Testing

| Test | Result |
|---|---|
| Backend health | Pass |
| Password hashing | Pass |
| Incorrect password rejection | Pass |
| Unauthorised access prevention | Pass |
| Duplicate username prevention | Pass |
| Password validation | Pass |
| Dashboard access | Pass |
| Threat detection | Pass |
| Account isolation | Pass |
| Incident management | Pass |
| CSV reporting | Pass |
| Machine learning metrics | Pass |
| Session invalidation | Pass |

**Local automated tests: 13 passed, 0 failed.**

Initial test execution time: 5.319 seconds.

The initial GitHub Actions workflow also passed
successfully in 26 seconds.

## Installation

### Requirements

- Python 3.13
- Node.js 24
- npm
- Git

### Clone the repository

```bash
git clone https://github.com/Ludgero-code16/CyberShield-AI.git
cd CyberShield-AI
```

### Start the backend on Windows

```powershell
py -3.13 -m venv .venv-win
.\.venv-win\Scripts\python.exe -m pip install -r backend/requirements.txt
cd backend
..\.venv-win\Scripts\python.exe -m uvicorn main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Start the frontend

Open a separate terminal in the project root.

```powershell
cd frontend
npm ci
npm run dev
```

Open the application at:

http://localhost:5173

Register a training account and sign in.

## Run Automated Tests

From the backend folder:

```powershell
..\.venv-win\Scripts\python.exe -m unittest test_app -v
```

## Future Improvements

- Role-based access control
- PostgreSQL integration
- Docker containerisation
- WebSocket security event streaming
- Additional machine learning models
- Extended security testing
- Cloud deployment

## Author

**Ludgero De Gouveia**

Second-year Computer Science student

Bath Spa University

Aspiring Cybersecurity Engineer

GitHub: https://github.com/Ludgero-code16

Developed as an AI-assisted personal portfolio project
through guided learning, implementation, debugging and testing.

## Disclaimer

CyberShield AI is an educational cybersecurity training
platform. All security events and training data are synthetic.

It is not a production-grade SIEM or a substitute for
professional security monitoring and auditing.
<<<<<<< HEAD

## Application Screenshots

### Security Dashboard
![Security Dashboard](docs/dashboard.png)

### Incident Management
![Incident Management](docs/incidents.png)

### Machine Learning Analytics
![AI Analytics](docs/analytics.png)

### Simulation Lab
![Simulation Lab](docs/simulation.png)

### Login Interface
![Login Interface](docs/login.png)
=======
>>>>>>> f36c5ce30385845aba36fa1ea87c1b4708aa4c5a
