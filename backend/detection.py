import time
import uuid

from ai_engine import calculate_risk

# Analyse security events within a 60-second window.
DETECTION_WINDOW = 60


def create_incident(
    database,
    user_id,
    timestamp,
    title,
    severity,
    source,
    description,
    rule_key,
    ai_score
):
    """Create a security incident or update an existing one."""

    # Check for duplicate incidents within the detection window.
    existing = database.execute("""
        SELECT id FROM incidents
        WHERE user_id = ?
        AND rule_key = ?
        AND timestamp >= ?
        AND timestamp <= ?
    """, (
        user_id,
        rule_key,
        timestamp - DETECTION_WINDOW,
        timestamp
    )).fetchone()

    if existing:

        database.execute("""
            UPDATE incidents
            SET severity = ?,
                description = ?,
                ai_score = ?
            WHERE id = ? AND user_id = ?
        """, (
            severity,
            description,
            ai_score,
            existing["id"],
            user_id
        ))

        return

    # Store the newly detected incident.
    database.execute("""
        INSERT INTO incidents (
            id, user_id, timestamp, title,
            severity, status, source,
            description, rule_key, ai_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()),
        user_id,
        timestamp,
        title,
        severity,
        "Open",
        source,
        description,
        rule_key,
        ai_score
    ))


def process_event(
    database,
    user_id,
    event_type,
    source_ip,
    account,
    timestamp=None
):
    """Analyse and store a synthetic security event."""

    if timestamp is None:
        timestamp = int(time.time())

    failed_attempts = 0
    account_failures = 0
    unique_sources = 0

    severity = "Info"
    message = "Successful authentication"

    endpoint_warning = int(
        event_type == "endpoint_warning"
    )

    if event_type == "failed_login":

        severity = "Low"
        message = "Authentication failure"

        # Count failures from the same fictional IP address.
        result = database.execute("""
            SELECT COUNT(*) AS total
            FROM events
            WHERE user_id = ?
            AND source_ip = ?
            AND event_type = 'failed_login'
            AND timestamp >= ?
            AND timestamp <= ?
        """, (
            user_id,
            source_ip,
            timestamp - DETECTION_WINDOW,
            timestamp
        )).fetchone()

        failed_attempts = result["total"] + 1

        # Count failures targeting the same account.
        account_events = database.execute("""
            SELECT source_ip FROM events
            WHERE user_id = ?
            AND account = ?
            AND event_type = 'failed_login'
            AND timestamp >= ?
            AND timestamp <= ?
        """, (
            user_id,
            account,
            timestamp - DETECTION_WINDOW,
            timestamp
        )).fetchall()

        account_failures = len(account_events) + 1

        # Identify unique fictional IP addresses.
        sources = {
            event["source_ip"]
            for event in account_events
        }

        sources.add(source_ip)

        unique_sources = len(sources)

    # Calculate the advisory machine learning risk score.
    ai_score = calculate_risk(
        max(failed_attempts, account_failures),
        unique_sources,
        endpoint_warning
    )

    # Rule 1: Detect repeated authentication failures.
    if failed_attempts >= 5:

        if failed_attempts >= 15:
            severity = "Critical"

        elif failed_attempts >= 10:
            severity = "High"

        else:
            severity = "Medium"

        create_incident(
            database,
            user_id,
            timestamp,
            "Repeated Login Failures",
            severity,
            source_ip,
            f"{failed_attempts} failed logins "
            f"within {DETECTION_WINDOW} seconds.",
            f"source:{source_ip}",
            ai_score
        )

    # Rule 2: Detect distributed authentication failures.
    if unique_sources >= 5 and account_failures >= 8:

        if severity != "Critical":
            severity = "High"

        create_incident(
            database,
            user_id,
            timestamp,
            "Distributed Login Failures",
            "High",
            account,
            f"{account_failures} failures from "
            f"{unique_sources} distinct sources.",
            f"account:{account}",
            ai_score
        )

    # Rule 3: Detect simulated endpoint warnings.
    if endpoint_warning:

        severity = "High"
        message = "Synthetic endpoint protection warning"

        create_incident(
            database,
            user_id,
            timestamp,
            "Endpoint Warning",
            severity,
            source_ip,
            "A simulated endpoint warning requires review.",
            f"endpoint:{source_ip}",
            ai_score
        )

    # Save the individual security event.
    database.execute("""
        INSERT INTO events (
            id, user_id, timestamp, event_type,
            source_ip, account, severity,
            message, ai_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(uuid.uuid4()),
        user_id,
        timestamp,
        event_type,
        source_ip,
        account,
        severity,
        message,
        ai_score
    ))


def simulate(database, user_id, scenario, timestamp=None):
    """Generate fictional security events for testing."""

    if timestamp is None:
        timestamp = int(time.time())

    # Simulate normal user activity.
    if scenario == "normal":

        for i in range(8):
            process_event(
                database,
                user_id,
                "successful_login",
                f"192.0.2.{10 + i}",
                f"employee-{i + 1}",
                timestamp
            )

        return 8

    # Simulate repeated authentication failures.
    if scenario == "brute_force":

        for _ in range(16):
            process_event(
                database,
                user_id,
                "failed_login",
                "198.51.100.42",
                "training-admin",
                timestamp
            )

        return 16

    # Simulate distributed authentication failures.
    if scenario == "distributed":

        for i in range(12):
            process_event(
                database,
                user_id,
                "failed_login",
                f"203.0.113.{20 + i}",
                "training-finance",
                timestamp
            )

        return 12

    # Simulate an endpoint protection warning.
    if scenario == "endpoint":

        process_event(
            database,
            user_id,
            "endpoint_warning",
            "192.0.2.80",
            "training-user",
            timestamp
        )

        return 1

    raise ValueError("Unknown simulation scenario")


def seed_workspace(database, user_id):
    """Generate example data for newly registered users."""

    now = int(time.time())

    # Create historical normal security events.
    for hour in [22, 19, 17, 13, 10, 7, 4, 2]:

        simulate(
            database,
            user_id,
            "normal",
            now - hour * 3600
        )

    # Generate historical security incidents.
    simulate(
        database,
        user_id,
        "brute_force",
        now - 6 * 3600
    )

    simulate(
        database,
        user_id,
        "distributed",
        now - 3 * 3600
    )

    simulate(
        database,
        user_id,
        "endpoint",
        now - 1800
    )
