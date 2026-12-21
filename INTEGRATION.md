Monetization overlay: integration steps
Copy the app/ folder in this overlay over your repo (overwrite changed files, add new ones). Everything below is OUTSIDE app/ and must be done by you.
1. requirements.txt / pyproject.toml
Replace python-jose[cryptography]==3.5.0 with PyJWT (app/core/security.py imports jwt).
Add stripe==17.2.0 (version used in testing).
Add fakeredis to requirements-dev.txt (used by one test; skipped if missing).
2. Alembic migration (write it yourself; do not edit existing migrations)
users: add tenant_id VARCHAR(64) UNIQUE NULL and created_at TIMESTAMPTZ. Backfill tenant_id (UUID per user) BEFORE adding the unique constraint.
New tables: api_keys, subscriptions, stripe_webhook_events (models in app/models/).
Make sure your alembic env imports the app.models modules so autogenerate sees them.
3. Environment variables
SECRET_KEY (>= 32 bytes), REDIS_URL (required for metered API and login rate limit), STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, STRIPE_PRICE_PRO, STRIPE_PRICE_BUSINESS, BILLING_SUCCESS_URL, BILLING_CANCEL_URL, QUOTA_FREE (default 100), QUOTA_PRO (10000), QUOTA_BUSINESS (100000), USAGE_TTL_SECONDS.
4. Stripe dashboard
Webhook endpoint: https://<host>/api/v1/billing/webhook Events: checkout.session.completed, customer.subscription.created, customer.subscription.updated, customer.subscription.deleted. Local: stripe listen --forward-to localhost:8000/api/v1/billing/webhook
5. Tests
pytest app/tests/test_billing_core.py --noconftest (no DB or Stripe needed)
Known limits (fix before real traffic)
Quota counts requests, not LLM tokens. Claude cost scales with tokens; meter tokens from the Anthropic usage field next.
Billing tables use a plain session (no RLS tenant context). If you enable RLS on them, add policies.
Two concurrent first checkouts for one tenant can hit the unique constraint (returns 500).
Redis is fail-closed: metered endpoints return 503 when Redis is missing.
