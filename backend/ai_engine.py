import numpy as np

from functools import lru_cache
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


@lru_cache(maxsize=1)
def train_model():
    """Train and evaluate our machine learning model."""

    # Make our synthetic dataset reproducible.
    random = np.random.default_rng(42)

    # Number of fictional cybersecurity samples.
    number_of_samples = 1600

    # Generate synthetic failed login attempts.
    failed_attempts = random.integers(
        0, 25, number_of_samples
    )

    # Generate the number of unique IP sources.
    unique_sources = random.integers(
        1, 13, number_of_samples
    )

    # Generate fictional endpoint warnings.
    endpoint_warning = random.integers(
        0, 2, number_of_samples
    )

    # Combine the features into one dataset.
    features = np.column_stack([
        failed_attempts,
        unique_sources,
        endpoint_warning
    ])

    # Generate synthetic threat probabilities.
    logits = (
        -4.2
        + failed_attempts * 0.20
        + unique_sources * 0.24
        + endpoint_warning * 2.3
    )

    probabilities = 1 / (1 + np.exp(-logits))

    # Generate binary classification labels.
    # 0 = Normal activity
    # 1 = Suspicious activity
    labels = random.binomial(1, probabilities)

    # Split data into training and testing datasets.
    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels
    )

    # Standardise features and create the ML model.
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(random_state=42)
    )

    # Train the model.
    model.fit(X_train, y_train)

    # Make predictions using unseen synthetic test data.
    predictions = model.predict(X_test)

    # Calculate the confusion matrix.
    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    # Store model evaluation metrics.
    metrics = {

        "accuracy": float(
            accuracy_score(y_test, predictions)
        ),

        "precision": float(
            precision_score(y_test, predictions)
        ),

        "recall": float(
            recall_score(y_test, predictions)
        ),

        "f1": float(
            f1_score(y_test, predictions)
        ),

        "training_samples": len(X_train),

        "test_samples": len(X_test),

        "confusion_matrix": {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp)
        }

    }

    return model, metrics


def calculate_risk(
    failed_attempts,
    unique_sources,
    endpoint_warning=0
):
    """Calculate an advisory synthetic threat score."""

    # Retrieve the trained model.
    model, _ = train_model()

    # Predict the probability of suspicious activity.
    prediction = model.predict_proba([[
        failed_attempts,
        unique_sources,
        endpoint_warning
    ]])

    # Return the probability of class 1.
    return round(float(prediction[0][1]), 3)


def get_model_metrics():
    """Return evaluation results for the dashboard."""

    _, metrics = train_model()

    return metrics
