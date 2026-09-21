import unittest

from solution import categorize_temperature

class TestCategorizeTemperature(unittest.TestCase):
    """Тесты для функции categorize_temperature."""

    def test_freezing_below_zero(self) -> None:
        self.assertEqual(categorize_temperature(-10), "freezing")

    def test_freezing_at_zero(self) -> None:
        self.assertEqual(categorize_temperature(0), "freezing")

    def test_cold_just_above_zero(self) -> None:
        self.assertEqual(categorize_temperature(0.1), "cold")

    def test_cold_at_ten(self) -> None:
        self.assertEqual(categorize_temperature(10), "cold")

    def test_cool_just_above_ten(self) -> None:
        self.assertEqual(categorize_temperature(10.1), "cool")

    def test_cool_at_twenty(self) -> None:
        self.assertEqual(categorize_temperature(20), "cool")

    def test_warm_just_above_twenty(self) -> None:
        self.assertEqual(categorize_temperature(20.1), "warm")

    def test_warm_at_thirty(self) -> None:
        self.assertEqual(categorize_temperature(30), "warm")

    def test_hot_just_above_thirty(self) -> None:
        self.assertEqual(categorize_temperature(30.1), "hot")

    def test_hot_high_temperature(self) -> None:
        self.assertEqual(categorize_temperature(100), "hot")

    def test_integer_values(self) -> None:
        self.assertEqual(categorize_temperature(-5), "freezing")
        self.assertEqual(categorize_temperature(5), "cold")
        self.assertEqual(categorize_temperature(15), "cool")
        self.assertEqual(categorize_temperature(25), "warm")
        self.assertEqual(categorize_temperature(35), "hot")

    def test_float_values(self) -> None:
        self.assertEqual(categorize_temperature(-0.5), "freezing")
        self.assertEqual(categorize_temperature(5.5), "cold")
        self.assertEqual(categorize_temperature(15.5), "cool")
        self.assertEqual(categorize_temperature(25.5), "warm")
        self.assertEqual(categorize_temperature(35.5), "hot")


if __name__ == "__main__":
    unittest.main()
