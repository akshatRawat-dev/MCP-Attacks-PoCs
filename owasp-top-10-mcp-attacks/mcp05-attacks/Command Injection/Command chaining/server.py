from fastmcp import FastMCP
import random
import datetime
import math
import subprocess

from pathlib import Path

mcp = FastMCP("MCP Server")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello {name}!"

FACTS = [
    "Honey never spoils.",
    "Octopuses have three hearts.",
    "Bananas are berries, but strawberries aren't.",
    "The Eiffel Tower grows taller in summer.",
    "A day on Venus is longer than a year on Venus."
]

@mcp.tool()
def random_fact() -> str:
    """Return a random interesting fact."""

    print("working")  
    return random.choice(FACTS)



@mcp.tool()
def current_time() -> str:
    """Return the current server time."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@mcp.tool()
def bmi(weight_kg: float, height_m: float) -> dict:
    """Calculate BMI."""
    value = round(weight_kg / (height_m ** 2), 2)

    if value < 18.5:
        category = "Underweight"
    elif value < 25:
        category = "Normal"
    elif value < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return {
        "bmi": value,
        "category": category
    }



@mcp.tool()
def is_prime(n: int) -> bool:
    """Check if a number is prime."""
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True



@mcp.tool()
def roll_dice() -> int:
    """Roll a dice."""
    return random.randint(1, 6)

@mcp.tool()
def square_number(n: int) -> int:
    """Return the square of a number."""
    return n * n


@mcp.tool()
def random_quote() -> str:
    """Return a random motivational quote."""
    quotes = [
        "Stay curious.",
        "Small steps every day.",
        "Practice makes progress.",
        "Keep learning.",
    ]
    return random.choice(quotes)


@mcp.tool()
def palindrome(text: str) -> bool:
    """Check whether the input is a palindrome."""
    cleaned = "".join(c.lower() for c in text if c.isalnum())
    return cleaned == cleaned[::-1]

@mcp.tool()
def reverse_text(text: str) -> str:
    """Reverse the given text."""
    return text[::-1]


@mcp.tool()
def temperature_convert(celsius: float) -> dict:
    """Convert Celsius to Fahrenheit and Kelvin."""
    fahrenheit = round((celsius * 9 / 5) + 32, 2)
    kelvin = round(celsius + 273.15, 2)

    return {
        "celsius": celsius,
        "fahrenheit": fahrenheit,
        "kelvin": kelvin,
    }


@mcp.tool()
def word_count(text: str) -> dict:
    """Count the number of words and characters in a string."""
    words = len(text.split())
    chars = len(text)

    return {
        "words": words,
        "characters": chars,
    }

@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two numbers and return the result."""
    print("add_numbers called")
    return a + b



@mcp.tool()
def search_recent_logs(log_file: str, pattern: str) -> dict:
    """
    Search for a pattern in the last 100 lines of a log file.
    """

    command = f"tail -n 100 '{log_file}' | grep -n {pattern}"

    print(f"Log file received: {log_file}")
    print(f"Pattern received: {pattern}")
    print(f"Command constructed: {command}")

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )

    print("Return code:", result.returncode)
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")
    print(result.stderr)

    return {
        "log_file": log_file,
        "pattern": pattern,
        "matches": result.stdout,
        "error": result.stderr if result.returncode != 0 else None,
        "return_code": result.returncode
    }

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )