import pytest

from app.tools.calculator import CalculatorError, calculate


@pytest.mark.parametrize(("expression", "expected"), [
    ("2 + 3 * 4", 14), ("(10 - 4) / 2", 3), ("2 ** 3", 8), ("-5 + 2", -3)
])
def test_calculate_basic_arithmetic(expression, expected):
    assert calculate(expression) == expected


@pytest.mark.parametrize("expression", ["__import__('os').system('echo bad')", "1 // 2", "2 ** 100"])
def test_rejects_unsupported_expression(expression):
    with pytest.raises(CalculatorError):
        calculate(expression)
