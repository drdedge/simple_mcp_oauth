import unittest

from services.demo_mcp.tools import calculate_operation


class CalculatorLogicTests(unittest.TestCase):
    def test_add(self) -> None:
        result = calculate_operation("add", 2, 3)
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], 5)

    def test_subtract(self) -> None:
        result = calculate_operation("subtract", 10, 4)
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], 6)

    def test_multiply(self) -> None:
        result = calculate_operation("multiply", 6, 7)
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], 42)

    def test_divide(self) -> None:
        result = calculate_operation("divide", 9, 3)
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], 3)

    def test_divide_by_zero(self) -> None:
        result = calculate_operation("divide", 9, 0)
        self.assertFalse(result["ok"])
        self.assertIsNone(result["result"])
        self.assertIn("Division by zero", result["message"])

    def test_invalid_operation(self) -> None:
        result = calculate_operation("mod", 9, 4)
        self.assertFalse(result["ok"])
        self.assertIsNone(result["result"])
        self.assertIn("Unsupported operation", result["message"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
