import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
SIGNALS = {
    'vote_agreement': 'Vote agreement', 'n_labels': 'Distinct labels',
    'vote_total': 'Vote count', 'n_observations': 'Observations',
    'track_span_frames': 'Track span', 'max_gap_keyframes': 'Largest frame gap',
    'n_points': 'Point count',
}


def render(results: dict) -> str:
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    svg = ET.Element('{http://www.w3.org/2000/svg}svg', {
        'viewBox': '0 0 1060 370', 'role': 'img', 'aria-labelledby': 'title desc',
        'font-family': 'Arial, sans-serif', 'fill': '#203040',
    })

    def add(tag, **attrs):
        return ET.SubElement(svg, tag, {k.replace('_', '-'): str(v) for k, v in attrs.items()})

    def label(x, y, value, size=14, **attrs):
        add('text', x=x, y=y, font_size=size, **attrs).text = str(value)

    add('title', id='title').text = 'Scene-graph failure detection: recorded AUROC and bootstrap intervals'
    add('desc', id='desc').text = 'Two panels compare seven declared signals on the full sample. Vertical lines mark AUROC 0.5 and 0.7.'
    add('rect', width=1060, height=370, rx=12, fill='#fafcfd', stroke='#d5dfe5')
    label(26, 34, 'Can a scene graph identify its own failures?', 23, font_weight=700)
    label(26, 57, 'All objects | recorded point estimates and 95% object-bootstrap intervals', 13, fill='#536574')
    endpoints = [('E1_wrong_label/all', 'E1 / Incorrect label'), ('E2_impure_segment/all', 'E2 / Impure segment')]
    for i, (key, title) in enumerate(endpoints):
        cell = results[key]
        if not isinstance(cell['n'], int) or not isinstance(cell['failures'], int) or not 0 < cell['failures'] < cell['n']:
            raise ValueError(f'Invalid class counts: {key}')
        x0 = 188 + i * 436
        width = 400
        label(x0, 90, title, 18, font_weight=700)
        label(x0, 111, f"{cell['failures']} failures / {cell['n']} objects", 13, fill='#536574')
        for tick in (0., .25, .5, .7, 1.):
            x = x0 + tick * width
            attrs = {'stroke': '#b0bdc8', 'stroke_width': 1}
            if tick in (.5, .7):
                attrs.update(stroke='#916143' if tick == .7 else '#526578', stroke_dasharray='4 4', stroke_width=1.5)
            add('line', x1=x, x2=x, y1=127, y2=304, **attrs)
            label(x, 324, f'{tick:g}', 12, text_anchor='middle', fill='#536574')
        for row, (signal, name) in enumerate(SIGNALS.items()):
            value, lo, hi = cell[signal]
            if not 0 <= lo <= value <= hi <= 1:
                raise ValueError(f'Invalid interval: {key}/{signal}')
            y = 141 + row * 25
            if i == 0:
                label(26, y + 5, name, 13)
            add('line', x1=x0 + lo * width, x2=x0 + hi * width, y1=y, y2=y, stroke='#5a7286', stroke_width=2)
            add('circle', cx=x0 + value * width, cy=y, r=4.5, fill='#146d75')
        label(x0 + width / 2, 344, 'AUROC', 12, text_anchor='middle', font_weight=700)
    label(26, 362, 'Dashed lines: chance (0.50), preregistered point-estimate threshold (0.70). Source: results/results.json.', 11, fill='#536574')
    return ET.tostring(svg, encoding='unicode') + '\n'


def main() -> None:
    parser = argparse.ArgumentParser(description='Render the saved full-sample AUROC comparisons.')
    parser.add_argument('--results', type=Path, default=ROOT / 'results/results.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'results/auroc.svg')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    figure = render(json.loads(args.results.read_text(encoding='utf-8')))
    if args.check:
        if args.output.read_text(encoding='utf-8') != figure:
            raise SystemExit('Saved figure differs from the recorded results')
    else:
        args.output.write_text(figure, encoding='utf-8')


if __name__ == '__main__':
    main()
