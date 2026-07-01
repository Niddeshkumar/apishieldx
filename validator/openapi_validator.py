import yaml

# Load OpenAPI specification
with open("openapi.yaml", "r") as f:
    openapi_spec = yaml.safe_load(f)

def validate_request(path, method):
    """
    Validate API request against OpenAPI specification
    """

    paths = openapi_spec.get("paths", {})

    # Check endpoint
    if path not in paths:
        return False, "Endpoint not defined in OpenAPI"

    # Check HTTP method
    methods = paths[path].keys()
    if method.lower() not in methods:
        return False, "HTTP method not allowed for this endpoint"

    return True, "Request matches OpenAPI specification"
