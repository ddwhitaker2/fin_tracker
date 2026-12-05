import unittest
from randomizer_ms import *

class TestRandomizer(unittest.TestCase):

    def test_valid_list(self):
        data = ["Apple", "Banana", "Orange"]
        self.assertIn(randomizer(data), data)

    def test_single_item(self):
        self.assertEqual(randomizer(["Apple"]), "Apple")

    def test_empty_list(self):
        with self.assertRaises(ValueError):
            randomizer([])

    def test_invalid_data(self):
        with self.assertRaises(TypeError):
            randomizer("Apple")

    def test_random_number(self):
        result = random_number_generator()

        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 1)
        self.assertLessEqual(result, 1000)
    def test_random_range(self):
        result = random_range(100, 5000)

        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 100)
        self.assertLessEqual(result, 5000)

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            random_range(100, 50)

    def test_random_percentage(self):
        result = random_percentage(-10, 15)

        self.assertIsInstance(result, float)
        self.assertGreaterEqual(result, -10)
        self.assertLessEqual(result, 15)

    def test_invalid_percentage(self):
        with self.assertRaises(ValueError):
            random_percentage(15, -10)

    def test_random_sample(self):
        data = ["Apple", "Banana", "Orange"]
        result = random_sample(data, 2)

        self.assertEqual(len(result), 2)
        self.assertEqual(len(set(result)), 2)

        for item in result:
            self.assertIn(item, data)

    def test_invalid_sample(self):
        with self.assertRaises(ValueError):
            random_sample(["Apple", "Banana"], 5)


if __name__ == "__main__":
    unittest.main()