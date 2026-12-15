"""Offline UI regression: clearing the form never calls the model."""
from pathlib import Path
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

APP = Path(__file__).with_name("app.py")


class InputResetTest(unittest.TestCase):
    def test_reset_preserves_language_and_replaces_upload_widget(self):
        gemma = ModuleType("gemma")
        gemma.analyze = Mock(side_effect=AssertionError("unexpected provider call"))
        with patch.dict("sys.modules", {"gemma": gemma}):
            app = AppTest.from_file(str(APP)).run()
            app.selectbox[0].set_value("Malayalam")
            app.text_area[0].set_value("A synthetic first message").run()
            upload_before = app.get("file_uploader")[0].proto.id
            reset = next(button for button in app.button if button.label == "Clear inputs")
            reset.click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox[0].value, "Malayalam")
        self.assertEqual(app.text_area[0].value, "")
        self.assertNotEqual(app.get("file_uploader")[0].proto.id, upload_before)
        gemma.analyze.assert_not_called()
