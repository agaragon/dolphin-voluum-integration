import json
from typing import Dict, Any


from typing import Tuple

def validate_cron_expression(cron_config: Dict[str, Any]) -> Tuple[bool, str]:
    """Validate cron expression format
    
    Returns:
        (is_valid, error_message)
    """
    if not cron_config:
        return False, "Cron config is required"
    
    cron_expr = cron_config.get("expression")
    if not cron_expr:
        return False, "Cron expression is required"
    
    parts = cron_expr.split()
    if len(parts) != 5:
        return False, "Cron expression must have 5 parts: minute hour day month day_of_week"
    
    # Basic validation - each part should be valid
    for i, part in enumerate(parts):
        if not part or part.strip() == "":
            part_names = ["minute", "hour", "day", "month", "day_of_week"]
            return False, f"{part_names[i]} part is empty"
    
    # Validate ranges
    minute, hour, day, month, day_of_week = parts
    
    # Validate minute (0-59 or *)
    if minute != "*" and not _is_valid_range(minute, 0, 59):
        return False, "Minute must be between 0-59 or *"
    
    # Validate hour (0-23 or *)
    if hour != "*" and not _is_valid_range(hour, 0, 23):
        return False, "Hour must be between 0-23 or *"
    
    # Validate day (1-31 or *)
    if day != "*" and not _is_valid_range(day, 1, 31):
        return False, "Day must be between 1-31 or *"
    
    # Validate month (1-12 or *)
    if month != "*" and not _is_valid_range(month, 1, 12):
        return False, "Month must be between 1-12 or *"
    
    # Validate day_of_week (0-6 or *)
    if day_of_week != "*" and not _is_valid_range(day_of_week, 0, 6):
        return False, "Day of week must be between 0-6 (0=Sunday) or *"
    
    return True, ""


def _is_valid_range(value: str, min_val: int, max_val: int) -> bool:
    """Check if value is a valid number or range within min-max"""
    try:
        if "/" in value:
            # Handle step values like */5 or 0-59/5
            base = value.split("/")[0]
            if base == "*" or "-" in base:
                return True
            num = int(base)
            return min_val <= num <= max_val
        elif "-" in value:
            # Handle ranges like 0-23
            start, end = value.split("-")
            return min_val <= int(start) <= max_val and min_val <= int(end) <= max_val
        else:
            # Single number
            num = int(value)
            return min_val <= num <= max_val
    except ValueError:
        return False


def validate_json_string(json_str: str) -> bool:
    """Validate if string is valid JSON"""
    try:
        json.loads(json_str)
        return True
    except (json.JSONDecodeError, TypeError):
        return False

