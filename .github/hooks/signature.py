hook_secret = request.app.state.settings.hook_secret  # from Settings, so .env is honored
if hook_secret is None:
    return _error(500, "hook_not_configured", "HOOK_SECRET is not configured.")

timestamp = request.headers.get(TIMESTAMP_HEADER)
signature = request.headers.get(SIGNATURE_HEADER)
if not timestamp or not signature:
    return _error(401, "missing_signature", "Timestamp and signature headers are required.")
try:
    ts = int(timestamp)
except ValueError:
    return _error(401, "invalid_timestamp", "Invalid hook timestamp.")
if abs(time.time() - ts) > MAX_SKEW_SECONDS:
    return _error(401, "stale_timestamp", "Hook timestamp is outside the allowed window.")

raw_body = await request.body()
if not _verify_signature(hook_secret.get_secret_value(), timestamp, raw_body, signature):
    return _error(403, "invalid_signature", "Hook signature verification failed.")
