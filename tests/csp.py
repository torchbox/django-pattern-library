"""Select an enforced HTTP policy for browser test requests."""

import django


def policy_middleware(get_response):
    if django.VERSION >= (6, 0):
        from django.middleware.csp import ContentSecurityPolicyMiddleware

        with_nonce = ContentSecurityPolicyMiddleware(get_response)
    else:
        with_nonce = None

    def middleware(request):
        policy = request.headers.get("X-DPL-Test-Policy")
        if policy == "nonce" and with_nonce is not None:
            return with_nonce(request)
        response = get_response(request)
        if policy == "same-origin":
            response["Content-Security-Policy"] = (
                "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'"
            )
        return response

    return middleware
