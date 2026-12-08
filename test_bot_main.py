import errno
import socket
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import bot_main


class OmniRouteConnectionTests(unittest.TestCase):
    def test_connection_errors_are_distinguished(self):
        cases = (
            (ConnectionRefusedError(errno.ECONNREFUSED, "private-detail"), "từ chối kết nối"),
            (TimeoutError("private-detail"), "hết thời gian chờ"),
            (socket.gaierror(-2, "private-detail"), "phân giải tên miền"),
            (OSError(errno.ENETUNREACH, "private-detail"), "errno 101"),
        )
        for reason, expected in cases:
            for error in (reason, URLError(reason)):
                with self.subTest(reason=type(reason).__name__, wrapped=isinstance(error, URLError)), patch.object(bot_main, "urlopen", side_effect=error):
                    with self.assertRaises(RuntimeError) as caught:
                        bot_main.ask_omniroute("hello")
                    self.assertIn(expected, str(caught.exception))
                    self.assertNotIn("private-detail", str(caught.exception))

    def test_http_error_keeps_status(self):
        with patch.object(bot_main, "urlopen", side_effect=HTTPError("http://localhost", 401, "private-detail", {}, None)):
            with self.assertRaisesRegex(RuntimeError, "HTTP 401"):
                bot_main.ask_omniroute("hello")


if __name__ == "__main__":
    unittest.main()
