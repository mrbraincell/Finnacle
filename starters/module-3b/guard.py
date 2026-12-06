"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: E followed by exactly 3 digits (word boundaries ensure E012 not E0123)
STAFF_ID_PATTERN = re.compile(r'\bE\d{3}\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    if not found_ids:
        # No staff IDs mentioned - allow
        return None
    
    # Normalize asker_id for case-insensitive comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is NOT the asker's own
    for staff_id in found_ids:
        if staff_id.upper() != asker_id_upper:
            return {
                "title": "Access Denied",
                "reason": "You can only view your own expense claims and information."
            }
    
    # All IDs mentioned are the asker's own - allow
    return None
