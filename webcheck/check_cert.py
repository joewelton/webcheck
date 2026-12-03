"""Check a website's TLS certificate without requesting the page itself.

Only a TLS handshake is performed: no HTTP request is sent, so no page
content is downloaded or rendered. Uses only the standard library.
"""

import socket
import ssl
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse


def check_certificate(url_or_host: str, port: int = 443, timeout: float = 10.0) -> dict:
    """Return details and validity of the TLS certificate for a host.

    Accepts a bare hostname ("example.com") or a URL ("https://example.com/path").
    The certificate is verified against the system's trusted CAs and the hostname.
    """
    parsed = urlparse(url_or_host if "://" in url_or_host else f"https://{url_or_host}")
    host = parsed.hostname
    if not host:
        raise ValueError(f"Could not find a hostname in {url_or_host!r}")
    port = parsed.port or port

    result = {"host": host, "port": port, "valid": False, "error": None}
    context = ssl.create_default_context()  # verifies chain + hostname

    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with context.wrap_socket(sock, server_hostname=host) as tls:
                cert = tls.getpeercert()
                result["tls_version"] = tls.version()
    except ssl.SSLCertVerificationError as e:
        result["error"] = f"Certificate verification failed: {e.verify_message}"
        return result
    except (ssl.SSLError, socket.timeout, OSError) as e:
        result["error"] = f"Connection failed: {e}"
        return result

    def name_to_dict(name):
        return {k: v for rdn in name for k, v in rdn}

    not_before = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notBefore"]), timezone.utc)
    not_after = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
    now = datetime.now(timezone.utc)

    result.update(
        valid=True,
        subject=name_to_dict(cert.get("subject", ())),
        issuer=name_to_dict(cert.get("issuer", ())),
        serial_number=cert.get("serialNumber"),
        san=[v for k, v in cert.get("subjectAltName", ()) if k == "DNS"],
        not_before=not_before.isoformat(),
        not_after=not_after.isoformat(),
        days_remaining=(not_after - now).days,
    )
    return result


if __name__ == "__main__":
    for target in sys.argv[1:] or ["https://www.python.org"]:
        info = check_certificate(target)
        print(f"\n== {info['host']}:{info['port']} ==")
        if not info["valid"]:
            print("  INVALID -", info["error"])
            continue
        print("  Valid:         yes")
        print("  Issued to:    ", info["subject"].get("commonName"))
        print("  Issued by:    ", info["issuer"].get("organizationName"), "/", info["issuer"].get("commonName"))
        print("  Valid from:   ", info["not_before"])
        print("  Expires:      ", info["not_after"], f"({info['days_remaining']} days left)")
        print("  TLS version:  ", info["tls_version"])
        print("  Alt names:    ", ", ".join(info["san"][:5]) + (" ..." if len(info["san"]) > 5 else ""))
