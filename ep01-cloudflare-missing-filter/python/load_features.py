import json
import logging

log = logging.getLogger(__name__)
FEATURE_LIMIT = 200


def load_features(path, last_good, limit=FEATURE_LIMIT):
    """Validate a generated feature file like user input. Never crash: keep the last good version."""
    try:
        with open(path) as fh:
            data = json.load(fh)
        names = [f["name"] for f in data]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        log.error("unreadable feature file, keeping last good: %s", exc)
        return last_good
    if len(data) > limit or len(set(names)) != len(names):
        log.error("bad feature file (%d features, %d unique), keeping last good", len(names), len(set(names)))
        return last_good
    return data
