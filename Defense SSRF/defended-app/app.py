
from flask import Flask, request, jsonify, Response, render_template
from urllib.parse import urlparse
from ipaddress import ip_address
from datetime import datetime, timezone
import socket
import json
import requests

app = Flask(__name__)

LOG_FILE = "security_events.jsonl"

REQUEST_TIMEOUT = 3
MAX_REDIRECTS = 3
MAX_RESPONSE_BYTES = 1_000_000

# Record suspicious requests for security monitoring
def log_event(event_type, url, reason, source_ip):
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event_type,
        "url": url,
        "reason": reason,
        "source_ip": source_ip
    }

    with open(LOG_FILE, "a") as log:
        log.write(json.dumps(event) + "\n")

    print(f"[SECURITY ALERT] {json.dumps(event)}", flush=True)


# Identify IP addresses not be publicly accessible
def is_restricted_ip(ip):
    address = ip_address(ip)

    return (
        not address.is_global
        or address.is_loopback
        or address.is_private
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
    )


# Analyze submitted URL for suspicious destinations (added for real requests)
def detect_ssrf(url, source_ip):
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            log_event("SSRF_DETECTED", url, "Forbidden URL scheme", source_ip)
            return True

        if not parsed.hostname:
            log_event("SSRF_DETECTED", url, "Missing hostname", source_ip)
            return True

        hostname = parsed.hostname

        try:
            address = ip_address(hostname)
            addresses = [str(address)]
        except ValueError:
            try:
                results = socket.getaddrinfo(
                    hostname,
                    None,
                    type=socket.SOCK_STREAM
                )
                addresses = list({result[4][0] for result in results})
            except socket.gaierror:
                log_event("SSRF_DETECTED", url, "DNS resolution failed", source_ip)
                return True

        for address in addresses:
            if is_restricted_ip(address):
                log_event(
                    "SSRF_DETECTED",
                    url,
                    f"Restricted destination IP: {address}",
                    source_ip
                )
                return True

        return False

    except (ValueError, TypeError) as error:
        log_event("SSRF_DETECTED", url, f"Invalid URL: {error}", source_ip)
        return True

def secure_fetch(url, source_ip):
    current_url = url

    for redirect_count in range(MAX_REDIRECTS + 1):

        if detect_ssrf(current_url, source_ip):
            return None, 403

        try:
            response = requests.get(
                current_url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True
            )

            if response.is_redirect:
                location = response.headers.get("Location")
                response.close()

                if not location:
                    return None, 502

                current_url = requests.compat.urljoin(
                    current_url, location
                )
                continue

            content = bytearray()

            for chunk in response.iter_content(chunk_size=8192):
                content.extend(chunk)

                if len(content) > MAX_RESPONSE_BYTES:
                    response.close()
                    return None, 413

            status = response.status_code
            content_type = response.headers.get(
                "Content-Type", "text/plain"
            )

            response.close()
            return (bytes(content), status, content_type), 200

        except requests.RequestException:
            return None, 502

    return None, 403

@app.route("/")
def home():
    return """
    <h2>CorpNet Protected Asset Manager</h2>
    <p>SSRF detection system enabled.</p>
    <form action="/preview">
        Resource URL:
        <input name="url" size="60">
        <input type="submit" value="Fetch">
    </form>
    """


@app.route("/preview")
def preview():
    url = request.args.get("url")

    if not url:
        return "No URL provided", 400

    result, status = secure_fetch(url, request.remote_addr)

    if status == 403:
        log_event(
            "DECEPTION_TRIGGERED",
            url,
            "Suspicious SSRF request redirected to fictional decoy portal",
            request.remote_addr
        )

        return render_template("decoy.html"), 200

    if status == 413:
        return "Response too large.", 413

    if status != 200:
        return "Unable to safely fetch resource.", 502

    content, original_status, content_type = result

    return Response(
        content,
        status=original_status,
        content_type=content_type
    )


@app.route("/decoy")
def decoy():
    source_ip = request.remote_addr

    log_event(
        "DECEPTION_TRIGGERED",
        "/decoy",
        "Attacker interacted with decoy administration portal",
        source_ip
    )

    return render_template("decoy.html")

@app.route("/decoy/track/<section>")
def track_decoy_interaction(section):
    allowed_sections = [
        "credentials",
        "servers",
        "employees",
        "activity"
    ]

    if section not in allowed_sections:
        return jsonify({"error": "Invalid section"}), 400

    log_event(
        "DECEPTION_INTERACTION",
        f"/decoy/{section}",
        f"Visitor explored the {section} section",
        request.remote_addr
    )

    return jsonify({"status": "interaction recorded"})

@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
