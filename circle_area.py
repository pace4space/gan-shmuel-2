import math


def calculate_circle_area(radius: float) -> float:
    """Calculate the area of a circle given its radius.

    Args:
        radius: The radius of the circle. Must be a non-negative number.

    Returns:
        The area of the circle as a float (π * radius²).

    Example:
        >>> calculate_circle_area(5)
        78.53981633974483
    """
    return math.pi * radius ** 2


def calculate_circle_circumference(radius: float) -> float:
    """Calculate the circumference of a circle given its radius.

    Args:
        radius: The radius of the circle. Must be a non-negative number.

    Returns:
        The circumference of the circle as a float (2 * π * radius).

    Example:
        >>> calculate_circle_circumference(5)
        31.41592653589793
    """
    return 2 * math.pi * radius
