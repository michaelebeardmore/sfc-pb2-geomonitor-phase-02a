import requests
from unittest.mock import patch
from main import run


class TestErrorHandling:

    @patch("main.get_events")
    def test_handles_timeout_without_crashing(self, mock_fetch, capsys):
        mock_fetch.side_effect = requests.exceptions.Timeout()

        run([])

        captured = capsys.readouterr()

        assert "timed out" in captured.out.lower()
        mock_fetch.assert_called_once()

    @patch("main.get_events")
    def test_handles_connection_error_without_crashing(
        self, mock_fetch, capsys
    ):
        mock_fetch.side_effect = requests.exceptions.ConnectionError()

        run([])

        captured = capsys.readouterr()

        assert "could not connect" in captured.out.lower()
        mock_fetch.assert_called_once()

    @patch("main.get_events")
    def test_handles_http_error_without_crashing(self, mock_fetch, capsys):
        mock_fetch.side_effect = requests.exceptions.HTTPError(
            "500 Server Error"
        )

        run([])

        captured = capsys.readouterr()

        assert "error" in captured.out.lower()
        assert "500" in captured.out
        mock_fetch.assert_called_once()
