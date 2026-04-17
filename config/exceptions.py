from rest_framework.views import exception_handler


def drf_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return response

    # Keep a stable shape for frontend consumers.
    if isinstance(response.data, dict):
        if "detail" in response.data:
            response.data = {"error": str(response.data["detail"]), "status_code": response.status_code}
            if response.status_code == 401:
                response.data["auth_hint"] = "Send Authorization header as: Bearer <access_token>."
        elif "error" not in response.data:
            response.data["error"] = "Request failed."
            response.data["status_code"] = response.status_code
    else:
        response.data = {"error": "Request failed.", "status_code": response.status_code}

    return response

