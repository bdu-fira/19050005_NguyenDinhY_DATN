from django import template

register = template.Library()

@register.filter
def minutes_to_hours(total_minutes):
    try:
        total_minutes = int(total_minutes)
    except (ValueError, TypeError):
        return "0m"

    hours, minutes = divmod(total_minutes, 60)

    if hours > 0 and minutes > 0:
        return f"{hours}h {minutes}m"
    elif hours > 0:
        return f"{hours}h"
    elif minutes > 0:
        return f"{minutes}m"
    else:
        return "0m"