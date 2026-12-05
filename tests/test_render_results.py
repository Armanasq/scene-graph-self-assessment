import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from render_results import render

ROOT = Path(__file__).resolve().parents[1]


class FigureTests(unittest.TestCase):
    def setUp(self):
        self.results = json.loads((ROOT / 'results/results.json').read_text(encoding='utf-8'))

    def test_recorded_figure_matches_source(self):
        svg = render(self.results)
        self.assertEqual(svg, (ROOT / 'results/auroc.svg').read_text(encoding='utf-8'))
        root = ET.fromstring(svg)
        self.assertEqual(len(root.findall('{http://www.w3.org/2000/svg}circle')), 14)

    def test_invalid_confidence_interval(self):
        self.results['E1_wrong_label/all']['vote_agreement'] = [.6, .7, .8]
        with self.assertRaisesRegex(ValueError, 'Invalid interval'):
            render(self.results)
