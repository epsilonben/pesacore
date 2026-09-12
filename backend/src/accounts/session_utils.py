"""Utilitaires pour identifier la session client (compatible JWT)."""


def get_client_ip(request) -> str:
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def get_client_session_key(request) -> str | None:
    """
    Identifiant stable de session navigateur.
    Priorité : header X-Client-Session-Key > body session_key > cookie Django.
    """
    header_key = request.headers.get('X-Client-Session-Key')
    if header_key:
        return str(header_key)[:40]

    if hasattr(request, 'data') and request.data:
        body_key = request.data.get('session_key')
        if body_key:
            return str(body_key)[:40]

    session_key = getattr(getattr(request, 'session', None), 'session_key', None)
    return str(session_key)[:40] if session_key else None
