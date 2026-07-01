def encode_method(method):
    mapping = {
        "GET": 1,
        "POST": 2,
        "PUT": 3,
        "DELETE": 4
    }
    return mapping.get(method, 0)


def encode_endpoint(endpoint):
    mapping = {
        "/login": 1,
        "/data": 2,
        "/update": 3
    }
    return mapping.get(endpoint, 0)


def extract_features(request):
    """
    Extract numeric features from API request
    """

    method_code = encode_method(request.method)
    endpoint_code = encode_endpoint(request.path)

    payload_size = len(request.get_data())
    header_count = len(request.headers)

    # Feature vector
    features = [
        method_code,
        endpoint_code,
        payload_size,
        header_count
    ]

    return features
