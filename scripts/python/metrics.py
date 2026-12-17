"""Prometheus text exposition for the chat components. Counts only, nothing sensitive.

The HorizontalPodAutoscaler scales on SUBSCRIBERS_METRIC, exposed through prometheus-adapter.
"""

from services.realtime import ConnectionManager

SUBSCRIBERS_METRIC = "chat_sse_subscribers"
LISTENER_METRIC = "chat_fanout_listener_up"


def render_metrics(connections: ConnectionManager, listener_up: bool) -> str:
    lines = [
        f"# HELP {SUBSCRIBERS_METRIC} Live SSE subscribers on this replica.",
        f"# TYPE {SUBSCRIBERS_METRIC} gauge",
        f"{SUBSCRIBERS_METRIC} {connections.subscriber_count}",
        f"# HELP {LISTENER_METRIC} 1 when this replica's fan-out is ready. Local mode reports 1.",
        f"# TYPE {LISTENER_METRIC} gauge",
        f"{LISTENER_METRIC} {1 if listener_up else 0}",
    ]
    return "\n".join(lines) + "\n"
