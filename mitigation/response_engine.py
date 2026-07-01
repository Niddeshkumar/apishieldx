def mitigation_action(openapi_valid, is_anomaly, anomaly_score):
    """
    Decide security action based on validation and AI score
    """

    if not openapi_valid:
        return "BLOCKED"

    if is_anomaly and anomaly_score > 0.8:
        return "BLOCKED"

    if is_anomaly:
        return "RATE_LIMITED"

    return "ALLOWED"
