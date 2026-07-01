import numpy as np

# Threshold for anomaly detection (can be tuned)
ANOMALY_THRESHOLD = 0.6

def calculate_anomaly_score(features):
    """
    Simple anomaly scoring logic (simulation of AI model)
    """

    # Normalize features
    features = np.array(features, dtype=float)
    norm = features / (np.max(features) + 1)

    # Reconstruction error simulation
    score = np.mean(norm)

    return score


def detect_anomaly(features):
    score = calculate_anomaly_score(features)

    if score > ANOMALY_THRESHOLD:
        return True, score
    else:
        return False, score
