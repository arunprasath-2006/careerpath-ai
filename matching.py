"""Career matching logic. Pure Python, easy to test and explain.

score = sum(importance * level / 3) / sum(importance) * 100
level: 0 none, 1 beginner, 2 intermediate, 3 advanced
"""

def match_score(required, levels):
    total = sum(required.values())
    if total == 0:
        return 0
    got = sum(w * levels.get(skill, 0) / 3 for skill, w in required.items())
    return round(got / total * 100)

def missing_skills(required, levels):
    """Skills below intermediate, most important first."""
    gaps = [s for s in required if levels.get(s, 0) < 2]
    return sorted(gaps, key=lambda s: (-required[s], levels.get(s, 0)))

def strong_skills(required, levels):
    return [s for s in required if levels.get(s, 0) >= 2]

def clean_levels(raw):
    """Accept only skill names with integer levels 0-3."""
    out = {}
    for k, v in (raw or {}).items():
        try:
            out[str(k)] = max(0, min(3, int(v)))
        except (TypeError, ValueError):
            pass
    return out
