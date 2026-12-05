
import unittest
import base64
import time

from client import create_request, send_request


class TestDataVisualization(unittest.TestCase):

    def test_line_graph(self):
        request = create_request(
            series={"Sales": [10, 20, 30, 40]},
            graph_type="line"
        )

        response = send_request(request)

        self.assertEqual(response["result"], "success")
        self.assertEqual(response["format"], "png")
        self.assertTrue(response["image"])

    def test_bar_graph(self):
        request = create_request(
            series={"Sales": [10, 20, 30]},
            labels=["Jan", "Feb", "Mar"],
            graph_type="bar"
        )

        response = send_request(request)

        self.assertEqual(response["result"], "success")
        self.assertTrue(response["image"])

    def test_multiple_series(self):
        request = create_request(
            series={
                "Income": [100, 200, 300],
                "Expenses": [50, 100, 150]
            },
            graph_type="line"
        )

        response = send_request(request)

        self.assertEqual(response["result"], "success")
        self.assertTrue(response["image"])

    def test_multiple_bar_series(self):
        request = create_request(
            series={
                "2025": [10, 20, 30],
                "2026": [20, 30, 40]
            },
            graph_type="bar"
        )

        response = send_request(request)

        self.assertEqual(response["result"], "success")
        self.assertTrue(response["image"])

    def test_empty_dataset(self):
        request = create_request(series={})

        response = send_request(request)

        self.assertEqual(response["result"], "error")

    def test_invalid_dataset(self):
        request = create_request(
            series={"Sales": [10, "invalid", 30]}
        )

        response = send_request(request)

        self.assertEqual(response["result"], "error")

    def test_unequal_series(self):
        request = create_request(
            series={
                "Income": [100, 200, 300],
                "Expenses": [50, 100]
            }
        )

        response = send_request(request)

        self.assertEqual(response["result"], "error")
        self.assertIn("equal lengths", response["message"])

    def test_invalid_graph_type(self):
        request = create_request(
            series={"Sales": [10, 20, 30]},
            graph_type="invalid"
        )

        response = send_request(request)

        self.assertEqual(response["result"], "error")

    def test_invalid_labels(self):
        request = create_request(
            series={"Sales": [10, 20, 30]},
            labels=["Jan", "Feb"]
        )

        response = send_request(request)

        self.assertEqual(response["result"], "error")

    def test_custom_titles(self):
        request = create_request(
            series={"Sales": [10, 20, 30]},
            labels=["Jan", "Feb", "Mar"],
            title="Monthly Sales",
            xlabel="Month",
            ylabel="Revenue"
        )

        response = send_request(request)

        self.assertEqual(response["result"], "success")

    def test_image_encoding(self):
        request = create_request(
            series={"Sales": [10, 20, 30]}
        )

        response = send_request(request)

        self.assertEqual(response["result"], "success")

        image = base64.b64decode(response["image"])

        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_performance(self):
        request = create_request(
            series={"Data": list(range(1, 26))}
        )

        start = time.perf_counter()
        response = send_request(request)
        elapsed = time.perf_counter() - start

        self.assertEqual(response["result"], "success")
        self.assertLessEqual(elapsed, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
