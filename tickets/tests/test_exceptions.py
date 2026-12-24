from django.test import SimpleTestCase
from rest_framework.exceptions import ValidationError

from config.exceptions import custom_exception_handler


class ExceptionHandlerTests(SimpleTestCase):

    def test_validation_error(self):

        response = custom_exception_handler(
            ValidationError({"title": ["Invalid title"]}),
            {}
        )

        self.assertEqual(response.status_code, 400)

    def test_unexpected_error(self):

        with self.assertLogs(
            "config.exceptions",
            level="ERROR"
        ):
            response = custom_exception_handler(
                RuntimeError("Internal failure"),
                {}
            )

        self.assertEqual(response.status_code, 500)

        self.assertEqual(
            response.data["detail"],
            "An unexpected server error occurred."
        )