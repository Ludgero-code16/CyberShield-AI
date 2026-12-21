import time
import uuid
import re
import csv
import io

from threading import Lock
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    Request,
    Response
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from pydantic import BaseModel, Field

# Import our database functions.
from database import connect, initialise_database

# Import our security functions.
from security import (
    hash_password,
    verify_password,
    generate_token,
    hash_token,
    allow_login,
    SESSION_DURATION
)

# Import our threat detection and machine learning functions.
from detection import simulate, seed_workspace
from ai_engine import train_model, get_model_metrics


# Initialise the application during startup.
@asynccontextmanager
async def lifespan(app):

    initialise_database()
    train_model()

    yield


# Create the FastAPI application.
app = FastAPI(
    title="CyberShield AI",
    version="1.0.0",
    lifespan=lifespan
)

authentication = HTTPBearer(auto_error=False)

# Prevent simultaneous simulations.
simulation_lock = Lock()

# Perform password verification even for unknown users.
DUMMY_HASH = hash_password("dummy-training-password")


# Prevent caching sensitive API responses.
@app.middleware("http")
async def response_headers(request: Request, call_next):

    response = await call_next(request)

    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"

    return response


# Define the user registration and login data.
class Credentials(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=40
    )

    password: str = Field(
        min_length=1,
        max_length=128
    )


# Define the available simulation scenarios.
class SimulationRequest(BaseModel):

    scenario: Literal[
        "normal",
        "brute_force",
        "distributed",
        "endpoint"
    ]


# Define the available incident statuses.
class IncidentUpdate(BaseModel):

    status: Literal[
        "Open",
        "Investigating",
        "Resolved"
    ]


def current_user(
    credentials: HTTPAuthorizationCredentials | None
    = Depends(authentication)
):
    """Verify the current authentication session."""

    if not credentials:

        raise HTTPException(
            status_code=401,
            detail="Please sign in"
        )

    with connect() as database:

        user = database.execute("""
            SELECT users.id, users.username
            FROM sessions
            JOIN users ON users.id = sessions.user_id
            WHERE token_hash = ?
            AND expires_at > ?
        """, (
            hash_token(credentials.credentials),
            int(time.time())
        )).fetchone()

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session"
        )

    return dict(user)


# Check whether the backend is operational.
@app.get("/api/health")
def health():

    return {
        "status": "online",
        "application": "CyberShield AI",
        "mode": "synthetic"
    }


# User registration endpoint.
@app.post("/api/register", status_code=201)
def register(data: Credentials):

    username = data.username.strip().lower()

    # Validate the username.
    if not re.fullmatch(r"[a-z0-9_.-]{3,40}", username):

        raise HTTPException(
            status_code=422,
            detail="Invalid username"
        )

    # Validate password length.
    if len(data.password) < 12:

        raise HTTPException(
            status_code=422,
            detail="Password must contain at least 12 characters"
        )

    # Generate a unique identifier and password hash.
    user_id = str(uuid.uuid4())
    password_hash = hash_password(data.password)

    with simulation_lock, connect() as database:

        # Check whether the username already exists.
        existing_user = database.execute("""
            SELECT id FROM users WHERE username = ?
        """, (username,)).fetchone()

        if existing_user:

            raise HTTPException(
                status_code=409,
                detail="Username already exists"
            )

        # Store the new user.
        database.execute("""
            INSERT INTO users (
                id, username, password_hash
            )
            VALUES (?, ?, ?)
        """, (
            user_id,
            username,
            password_hash
        ))

        # Generate fictional example data for the new user.
        seed_workspace(database, user_id)

    return {
        "message": "Account created successfully"
    }


# User login endpoint.
@app.post("/api/login")
def login(data: Credentials, request: Request):

    username = data.username.strip().lower()

    ip_address = (
        request.client.host
        if request.client
        else "unknown"
    )

    # Restrict repeated authentication requests.
    if not allow_login(ip_address, username):

        raise HTTPException(
            status_code=429,
            detail="Too many requests. Try again in 60 seconds."
        )

    with connect() as database:

        user = database.execute("""
            SELECT * FROM users WHERE username = ?
        """, (username,)).fetchone()

        # Verify the supplied password.
        valid = verify_password(
            data.password,
            user["password_hash"] if user else DUMMY_HASH
        )

        if not user or not valid:

            raise HTTPException(
                status_code=401,
                detail="Incorrect username or password"
            )

        # Generate an authentication session.
        token = generate_token()
        now = int(time.time())

        # Remove expired sessions.
        database.execute("""
            DELETE FROM sessions
            WHERE expires_at <= ?
        """, (now,))

        # Store the hashed authentication token.
        database.execute("""
            INSERT INTO sessions (
                token_hash, user_id, expires_at
            )
            VALUES (?, ?, ?)
        """, (
            hash_token(token),
            user["id"],
            now + SESSION_DURATION
        ))

    return {
        "token": token,
        "username": username
    }


# User logout endpoint.
@app.post("/api/logout", status_code=204)
def logout(
    credentials: HTTPAuthorizationCredentials
    = Depends(authentication),
    user=Depends(current_user)
):

    with connect() as database:

        # Remove the current authentication session.
        database.execute("""
            DELETE FROM sessions
            WHERE token_hash = ?
            AND user_id = ?
        """, (
            hash_token(credentials.credentials),
            user["id"]
        ))

    return Response(status_code=204)


# Retrieve cybersecurity dashboard information.
@app.get("/api/dashboard")
def dashboard(user=Depends(current_user)):

    user_id = user["id"]

    now = int(time.time())
    start = now - 86400

    with connect() as database:

        # Retrieve the user's latest security events.
        events = [
            dict(row)
            for row in database.execute("""
                SELECT * FROM events
                WHERE user_id = ?
                ORDER BY timestamp DESC, id DESC
                LIMIT 300
            """, (user_id,)).fetchall()
        ]

        # Retrieve the user's latest incidents.
        incidents = [
            dict(row)
            for row in database.execute("""
                SELECT * FROM incidents
                WHERE user_id = ?
                ORDER BY timestamp DESC, id DESC
                LIMIT 200
            """, (user_id,)).fetchall()
        ]

        # Calculate the total number of events.
        total_events = database.execute("""
            SELECT COUNT(*) AS total
            FROM events
            WHERE user_id = ?
        """, (user_id,)).fetchone()["total"]

        # Calculate active incidents.
        active = database.execute("""
            SELECT COUNT(*) AS total
            FROM incidents
            WHERE user_id = ?
            AND status != 'Resolved'
        """, (user_id,)).fetchone()["total"]

        # Calculate resolved incidents.
        resolved = database.execute("""
            SELECT COUNT(*) AS total
            FROM incidents
            WHERE user_id = ?
            AND status = 'Resolved'
        """, (user_id,)).fetchone()["total"]

        # Calculate incidents requiring urgent attention.
        critical = database.execute("""
            SELECT COUNT(*) AS total
            FROM incidents
            WHERE user_id = ?
            AND severity IN ('High', 'Critical')
            AND status != 'Resolved'
        """, (user_id,)).fetchone()["total"]

        # Group incidents by severity.
        severity_rows = database.execute("""
            SELECT severity, COUNT(*) AS total
            FROM incidents
            WHERE user_id = ?
            GROUP BY severity
        """, (user_id,)).fetchall()

        # Retrieve events recorded in the previous 24 hours.
        recent_events = database.execute("""
            SELECT timestamp, event_type
            FROM events
            WHERE user_id = ?
            AND timestamp >= ?
            AND timestamp <= ?
        """, (
            user_id,
            start,
            now
        )).fetchall()

    # Divide the chart into twelve two-hour intervals.
    trend = [

        {
            "timestamp": start + i * 7200,
            "normal": 0,
            "suspicious": 0
        }

        for i in range(12)
    ]

    # Populate the chart intervals.
    for event in recent_events:

        index = min(
            11,
            (event["timestamp"] - start) // 7200
        )

        category = (
            "normal"
            if event["event_type"] == "successful_login"
            else "suspicious"
        )

        trend[index][category] += 1

    # Prepare incident severity statistics.
    severity = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for row in severity_rows:

        severity[row["severity"]] = row["total"]

    # Remove internal user identifiers from API responses.
    for record in events + incidents:

        record.pop("user_id", None)
        record.pop("rule_key", None)

    # Return the complete dashboard data.
    return {

        "events": events,
        "incidents": incidents,
        "trend": trend,
        "severity": severity,
        "updated_at": now,

        "stats": {

            "total_events": total_events,
            "active": active,
            "resolved": resolved,
            "critical": critical

        }
    }


# Generate fictional security events.
@app.post("/api/simulate")
def run_simulation(
    data: SimulationRequest,
    user=Depends(current_user)
):

    with simulation_lock, connect() as database:

        count = simulate(
            database,
            user["id"],
            data.scenario
        )

    return {

        "message": f"{count} synthetic events generated"

    }


# Update an existing security incident.
@app.patch("/api/incidents/{incident_id}")
def update_incident(
    incident_id: str,
    data: IncidentUpdate,
    user=Depends(current_user)
):

    with connect() as database:

        # Ensure that users can only modify their own incidents.
        result = database.execute("""
            UPDATE incidents SET status = ?
            WHERE id = ?
            AND user_id = ?
        """, (
            data.status,
            incident_id,
            user["id"]
        ))

        if result.rowcount == 0:

            raise HTTPException(
                status_code=404,
                detail="Incident not found"
            )

    return {
        "message": "Incident updated successfully"
    }


# Return machine learning evaluation metrics.
@app.get("/api/model")
def model_metrics(user=Depends(current_user)):

    return get_model_metrics()


def safe_csv(value):
    """Reduce the risk of spreadsheet formula injection."""

    value = str(value)

    if value.lstrip().startswith(("=", "+", "-", "@")):

        return "'" + value

    return value


# Export security incidents as a CSV file.
@app.get("/api/report")
def export_report(user=Depends(current_user)):

    columns = [

        "id",
        "timestamp",
        "title",
        "severity",
        "status",
        "source",
        "description",
        "ai_score"

    ]

    with connect() as database:

        incidents = database.execute("""
            SELECT id, timestamp, title,
                   severity, status, source,
                   description, ai_score
            FROM incidents
            WHERE user_id = ?
            ORDER BY timestamp DESC
        """, (user["id"],)).fetchall()

    # Create the CSV file in memory.
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(columns)

    for incident in incidents:

        writer.writerow([
            safe_csv(incident[column])
            for column in columns
        ])

    return Response(

        output.getvalue(),

        media_type="text/csv",

        headers={
            "Content-Disposition":
                'attachment; filename="cybershield-report.csv"'
        }

    )
