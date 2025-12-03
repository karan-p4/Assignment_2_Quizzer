import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

LOG_PATH = "logs/requests.log"


def log_request(
    pathway: str,
    action: str,
    latency_ms: float | None = None,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
    total_cost_usd: float | None = None,
    extra: Dict[str, Any] | None = None,
) -> None:
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pathway": pathway,
        "action": action,
        "latency_ms": latency_ms,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_cost_usd": total_cost_usd,
        "extra": extra or {},
    }

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
