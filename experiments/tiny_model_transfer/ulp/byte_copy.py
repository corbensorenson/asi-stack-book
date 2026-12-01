"""Exact recent-suffix pointer used by the byte predictors."""

def suffix_prediction(history, min_length=3):
    """Most recent earlier continuation for the longest suffix; bounded byte search."""
    window = history[-256:]
    for length in range(min(12, len(window)-1), min_length-1, -1):
        at = window.rfind(window[-length:], 0, len(window)-1)
        if at >= 0:
            return window[at + length], length
    return 0, 0


def copy_weight(length):
    if length >= 8:
        return 0.65
    if length >= 5:
        return 0.35
    return 0.15 if length >= 3 else 0.
