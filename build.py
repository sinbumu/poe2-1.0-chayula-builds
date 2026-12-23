"""Build and check the Pages site with the Python standard library."""
from html.parser import HTMLParser
from shutil import copyfile
from urllib.parse import urlsplit

import pages
import season as s
from farm import farm
import field
import doedre

SITE = s.ROOT / '_site'
ASSETS = {'rage-route.svg', 'Rift-18d.xml', 'Rift-18d.txt', 'Rift-91.xml', 'Rift-91.txt', 'Rage-91.xml', 'Rage-91.txt', 'LowLife-91.xml', 'LowLife-91.txt', 'Coward-91.xml', 'Coward-91.txt', 'Rift-12d.xml', 'Rift-12d.txt', 'Chayula-91-96.xml', 'Chayula-91-96.txt', 'style.css', 'app.js', 'mark.svg', 'void.webp', 'loot.webp', 'Chayula-80-90.xml', 'Chayula-80-90.txt', 'Chayula-84-92.xml', 'Chayula-84-92.txt', 'Chayula-87-96.xml', 'Chayula-87-96.txt'}


ASSETS.update(f'{name}.{ext}' for name in ('Farm-93', 'Farm-97', 'Farm-98', 'RageLive-93', 'RageSetup-93', 'RageSetup-96', 'Before14', 'Rage14', 'Torment-93', 'Rift-93', 'Mapping-96', 'Rage-96', 'Rage-93', 'Bearer-93', 'Rosary-93', 'Three-93') for ext in ('xml', 'txt'))


ASSETS.update({'Charms-94.xml', 'Charms-94.txt'})
ASSETS.update({'AllPaths.xml', 'AllPaths.txt', 'Live-96.xml', 'Live-96.txt'})
ASSETS.update(f'{name}.{ext}' for name in (
    'Well-94', 'Trial-94', 'Low-94', 'Prism-94', 'Rift-94', 'Wounds-98', 'Reflex-98', 'Low-98', 'Keep-98', 'Reflex-100'
) for ext in ('xml', 'txt'))


ASSETS.update({'EW40-96.xml', 'EW40-96.txt', 'EW40-Ready-96.xml', 'EW40-Ready-96.txt', 'EW40-Tree.svg'})
ASSETS.update({'EW40-Farm-96-100.xml', 'EW40-Farm-96-100.txt'})
ASSETS.update({'EW40-Swap-96.xml', 'EW40-Swap-96.txt', 'EW40-Swap-Tree.svg'})


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(content)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                raise ValueError(f"중복 ID {attrs['id']}")
            self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])


def check(documents):
    parsed = {name: Page(content) for name, content in documents.items()}
    for name, doc in parsed.items():
        for link in doc.links:
            url = urlsplit(link)
            if url.scheme == 'https' and url.hostname:
                continue
            dest = url.path or name
            if (url.netloc or url.scheme or dest not in ASSETS | parsed.keys() or
                    (url.fragment and url.fragment not in parsed[dest].ids)):
                raise ValueError(f'{name} 링크 오류 {link}')
    market = [url for _, url in pages.market()]
    featured = market.copy()
    for key in s.character['priorities']:
        count = 3
        featured.extend(url for _, url, _ in list(s.searches(pages.GROUPS[key]))[:count])
    for name, expected in [('index.html', featured),
                           ('doedre.html', doedre.search_links()),
                           ('trade.html', market + [url for g in s.trades for _, url, _ in s.searches(g)]),
                           ('field.html', [field.charm_url(*row[:3]) for row in field.CHARMS]
                            + [field.trade_url(*row[:3]) for row in field.FLASKS]),
                           ('history.html', s.historical)]:
        actual = [url for url in parsed[name].links if '/trade2/' in url]
        if actual != expected:
            raise ValueError(f'{name} 검색 링크 누락')


def main():
    s.check_sources()
    docs = {'index.html': pages.home(), 'trade.html': pages.trade(),
            'builds.html': pages.build_comparison(), 'farm.html': farm(s.journal['runs']),
            'doedre.html': doedre.guide(), 'field.html': field.guide(), 'history.html': pages.history()}
    check(docs)
    SITE.mkdir(exist_ok=True)
    for name in ASSETS:
        copyfile(s.ROOT / 'assets' / name, SITE / name)
    for name, html in docs.items():
        (SITE / name).write_text(html, encoding='utf-8', newline='\n')
    print(f'{len(docs)} pages, {len(ASSETS)} assets, {sum(len(t["searches"]) for t in s.trades)} current, 13 original and 16 historical searches checked.')


if __name__ == '__main__':
    main()
