import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]


class LessonParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_lessons = False
        self.links = []
        self.images = []
        self.questions = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section' and attrs.get('aria-labelledby') == 'tc-lessons-title':
            self.in_lessons = True
        if not self.in_lessons:
            return
        if tag == 'a':
            self.links.append(attrs.get('href', ''))
        elif tag == 'img':
            self.images.append(attrs.get('src', ''))
        elif tag == 'details':
            self.questions += 1

    def handle_endtag(self, tag):
        if tag == 'section' and self.in_lessons:
            self.in_lessons = False


class VideoLessonsTest(unittest.TestCase):
    def test_sources_and_figures(self):
        parser = LessonParser()
        parser.feed((ROOT / 'study-room/index.html').read_text(encoding='utf-8'))
        sources = [parse_qs(urlparse(link).query) for link in parser.links]
        self.assertEqual({q['v'][0] for q in sources}, {'JHR-gBczBbA', '3iQAbVAQR70', 'GecHuAtf4rg'})
        self.assertTrue(all(q.get('t', [''])[0].endswith('s') for q in sources))
        self.assertEqual(parser.questions, 3)
        self.assertEqual(len(parser.images), 3)
        for image in parser.images:
            svg = ElementTree.parse(ROOT / 'study-room' / image)
            self.assertEqual(svg.getroot().tag, '{http://www.w3.org/2000/svg}svg')


if __name__ == '__main__':
    unittest.main()
