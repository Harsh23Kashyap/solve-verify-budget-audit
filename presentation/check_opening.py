"""Keep the immediately visible finding bound to the saved primary results."""
from html.parser import HTMLParser
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]


class Finding(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'p' and dict(attrs).get('id') == 'finding':
            self.active = True

    def handle_endtag(self, tag):
        if tag == 'p':
            self.active = False

    def handle_data(self, text):
        if self.active:
            self.parts.append(text)


def verify(data, html):
    rows = [row for row in data['rows'] if row['lambda'] == 2]
    assert len(rows) == 7, 'Expected all seven primary budgets'
    points = lambda value: f'{100 * value:+.1f} pp'
    ties = sum(row['difference'] == 0 for row in rows)
    ending = ('Every interval includes zero; this replay does not establish an allocation advantage.'
              if all(row['bootstrap_95'][0] <= 0 <= row['bootstrap_95'][1] for row in rows)
              else 'Inspect the paired intervals and regressions below.')
    expected = (f'{ties} of seven budgets tie self-consistency in held-out accuracy. '
                f'The differences range from {points(min(row["difference"] for row in rows))} '
                f'to {points(max(row["difference"] for row in rows))}. {ending}')
    parser = Finding()
    parser.feed(html)
    assert ''.join(parser.parts) == expected, 'Opening finding differs from the saved primary results'
    return expected


if __name__ == '__main__':
    verify(json.loads((ROOT / 'website/data.json').read_text()),
           (ROOT / 'website/index.html').read_text())
    print('Opening finding matches all seven primary saved results')
