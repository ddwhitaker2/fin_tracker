
# Tests for the final portfolio tracker
# Run launch.py before running this file

import unittest
import sqlite3
import base64
import json
import urllib.request
from pathlib import Path
from datetime import date, timedelta

import zmq

from portfolio import calculate_portfolio_summary


ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "portfolio.db"
WEBSITE = "http://127.0.0.1:5000"


# Send a test request to one of our microservices
def test_request(port, data):

    context = zmq.Context()
    socket = context.socket(zmq.REQ)

    socket.setsockopt(zmq.RCVTIMEO, 3000)
    socket.setsockopt(zmq.SNDTIMEO, 3000)
    socket.setsockopt(zmq.LINGER, 0)

    try:
        socket.connect(f"tcp://127.0.0.1:{port}")
        socket.send_json(data)
        return socket.recv_json()

    finally:
        socket.close()
        context.term()


# Get a page from the running Flask application
def get_page(address):

    with urllib.request.urlopen(WEBSITE + address, timeout=10) as response:
        return response.status, response.read().decode("utf-8")


class PortfolioTests(unittest.TestCase):

    def test_calculations(self):

        holdings = [
            {
                "ticker": "AAPL",
                "shares": 10,
                "purchase_price": 150,
                "current_price": 200
            },
            {
                "ticker": "MSFT",
                "shares": 5,
                "purchase_price": 300,
                "current_price": 350
            }
        ]

        results = calculate_portfolio_summary(holdings)

        self.assertEqual(results["total_invested"], 3000)
        self.assertEqual(results["total_value"], 3750)
        self.assertEqual(results["total_gain_loss"], 750)
        self.assertEqual(results["total_gain_loss_percent"], 25)

        print("Portfolio calculations passed")


    def test_empty_portfolio(self):

        results = calculate_portfolio_summary([])

        self.assertEqual(results["total_invested"], 0)
        self.assertEqual(results["total_value"], 0)
        self.assertEqual(results["holdings"], [])

        print("Empty portfolio calculations passed")


    def test_database(self):

        self.assertTrue(DATABASE.exists())

        connection = sqlite3.connect(
            f"file:{DATABASE}?mode=ro",
            uri=True
        )

        try:
            tables = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()

            names = [table[0] for table in tables]

            self.assertIn("portfolio", names)
            self.assertIn("holdings", names)
            self.assertIn("activity", names)

            connection.execute("SELECT * FROM portfolio").fetchall()
            connection.execute("SELECT * FROM holdings").fetchall()
            connection.execute("SELECT * FROM activity").fetchall()

        finally:
            connection.close()

        print("Database tables passed")


    def test_search_filter(self):

        request = {
            "data": {
                "1": {"ticker": "AAPL", "shares": 10},
                "2": {"ticker": "MSFT", "shares": 5}
            },
            "filters": {"ticker": "AAPL"}
        }

        result = test_request(1314, request)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["count"], 1)
        self.assertIn("1", result["result"])

        print("Search Filter MS passed")


    def test_randomizer(self):

        request = {
            "data": ["AAPL", "MSFT", "NVDA"]
        }

        result = test_request(1315, request)

        self.assertEqual(result["status"], "success")
        self.assertIn(
            result["result"],
            ["AAPL", "MSFT", "NVDA"]
        )

        print("Randomizer MS passed")


    def test_streak_counter(self):

        today = date.today()

        dates = [
            (today - timedelta(days=1)).isoformat(),
            today.isoformat()
        ]

        result = test_request(1318, {"data": dates})

        self.assertEqual(result["current_streak"], 2)
        self.assertEqual(result["longest_streak"], 2)

        print("Streak Counter MS passed")


    def test_data_visualization(self):

        request = {
            "graph_type": "bar",
            "title": "Test Portfolio",
            "xlabel": "Stock",
            "ylabel": "USD",
            "labels": ["AAPL", "MSFT"],
            "series": {
                "Purchase Cost": [1500, 1500],
                "Current Value": [2000, 1750]
            }
        }

        result = test_request(5555, request)

        self.assertEqual(result["result"], "success")

        image = base64.b64decode(result["image"])

        # PNG files start with this byte sequence
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))

        print("Data Visualization MS passed")


    def test_flask_home(self):

        status, html = get_page("/")

        self.assertEqual(status, 200)
        self.assertIn("Dashboard", html)

        print("Flask Dashboard passed")


    def test_flask_portfolios(self):

        status, html = get_page("/portfolio")

        self.assertEqual(status, 200)
        self.assertIn("Portfolio", html)

        print("Portfolio page passed")


    def test_flask_holdings(self):

        connection = sqlite3.connect(
            f"file:{DATABASE}?mode=ro",
            uri=True
        )

        try:
            portfolio = connection.execute(
                "SELECT id FROM portfolio LIMIT 1"
            ).fetchone()

        finally:
            connection.close()

        if portfolio is None:
            self.skipTest("No portfolios available")

        portfolio_id = portfolio[0]

        status, html = get_page(
            f"/portfolio/{portfolio_id}/holdings"
        )

        self.assertEqual(status, 200)
        self.assertIn("Holdings", html)

        print("Holdings page passed")


    def test_flask_charts(self):

        connection = sqlite3.connect(
            f"file:{DATABASE}?mode=ro",
            uri=True
        )

        try:
            portfolio = connection.execute("""
                SELECT p.id
                FROM portfolio p
                JOIN holdings h ON h.portfolio_id = p.id
                LIMIT 1
            """).fetchone()

        finally:
            connection.close()

        if portfolio is None:
            self.skipTest("No portfolios with holdings available")

        portfolio_id = portfolio[0]

        status, html = get_page(
            f"/portfolio/{portfolio_id}/charts"
        )

        self.assertEqual(status, 200)
        self.assertIn("data:image/png;base64,", html)

        print("Analytics page passed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
