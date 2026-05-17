"""
Sample Calculator Module for TestForge Demo

This module demonstrates the kind of code that TestForge can analyze
and generate tests for.
"""


class Calculator:
    """A simple calculator class for demonstration."""

    def __init__(self):
        """Initialize calculator with history."""
        self.history = []
        self.result = 0

    def add(self, a: float, b: float) -> float:
        """
        Add two numbers.

        Args:
            a: First number
            b: Second number

        Returns:
            Sum of a and b
        """
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        self.result = result
        return result

    def subtract(self, a: float, b: float) -> float:
        """
        Subtract two numbers.

        Args:
            a: First number
            b: Second number

        Returns:
            Difference of a and b
        """
        result = a - b
        self.history.append(f"{a} - {b} = {result}")
        self.result = result
        return result

    def multiply(self, a: float, b: float) -> float:
        """
        Multiply two numbers.

        Args:
            a: First number
            b: Second number

        Returns:
            Product of a and b
        """
        result = a * b
        self.history.append(f"{a} * {b} = {result}")
        self.result = result
        return result

    def divide(self, a: float, b: float) -> float:
        """
        Divide two numbers.

        Args:
            a: Dividend
            b: Divisor

        Returns:
            Quotient of a and b

        Raises:
            ValueError: If divisor is zero
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        result = a / b
        self.history.append(f"{a} / {b} = {result}")
        self.result = result
        return result

    def power(self, base: float, exponent: float) -> float:
        """
        Calculate power.

        Args:
            base: Base number
            exponent: Exponent

        Returns:
            Base raised to exponent
        """
        result = base ** exponent
        self.history.append(f"{base} ^ {exponent} = {result}")
        self.result = result
        return result

    def modulus(self, a: float, b: float) -> float:
        """
        Calculate modulus.

        Args:
            a: Dividend
            b: Divisor

        Returns:
            Remainder of a divided by b

        Raises:
            ValueError: If divisor is zero
        """
        if b == 0:
            raise ValueError("Cannot perform modulus by zero")
        result = a % b
        self.history.append(f"{a} % {b} = {result}")
        self.result = result
        return result

    def get_history(self) -> list:
        """Return calculation history."""
        return self.history.copy()

    def clear_history(self):
        """Clear calculation history."""
        self.history.clear()
        self.result = 0


def factorial(n: int) -> int:
    """
    Calculate factorial of n.

    Args:
        n: Non-negative integer

    Returns:
        Factorial of n

    Raises:
        ValueError: If n is negative
    """
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers")
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def fibonacci(n: int) -> list:
    """
    Generate Fibonacci sequence up to n terms.

    Args:
        n: Number of terms to generate

    Returns:
        List of Fibonacci numbers

    Raises:
        ValueError: If n is negative
    """
    if n < 0:
        raise ValueError("Number of terms cannot be negative")
    if n == 0:
        return []
    if n == 1:
        return [0]

    sequence = [0, 1]
    for _ in range(2, n):
        sequence.append(sequence[-1] + sequence[-2])
    return sequence


def is_palindrome(s: str) -> bool:
    """
    Check if a string is a palindrome.

    Args:
        s: Input string

    Returns:
        True if palindrome, False otherwise
    """
    cleaned = s.lower().replace(" ", "")
    return cleaned == cleaned[::-1]


def find_prime_factors(n: int) -> list:
    """
    Find prime factors of a number.

    Args:
        n: Positive integer

    Returns:
        List of prime factors

    Raises:
        ValueError: If n is less than 2
    """
    if n < 2:
        raise ValueError("Number must be at least 2")

    factors = []
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors.append(divisor)
            n //= divisor
        divisor += 1
    if n > 1:
        factors.append(n)
    return factors
