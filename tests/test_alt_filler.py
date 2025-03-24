import unittest
from pathlib import Path
from tools.alt_filler import process_text


class TestAltFiller(unittest.TestCase):
    def test_markdown_fill(self):
        s = "![ ](images/cat-photo@2x.jpg)\n"
        out = process_text(s)
        self.assertIn("![cat photo](images/cat-photo@2x.jpg)", out)

    def test_html_fill(self):
        s = '<img src="images/road_trip.png">\n'
        out = process_text(s)
        self.assertIn('alt="road trip"', out)


if __name__ == '__main__':
    unittest.main()

