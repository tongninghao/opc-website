"""HTTP regression check: local navigation must serve current HTML, not cached V4."""
from pathlib import Path
from urllib.parse import urljoin, urlsplit, parse_qs
from urllib.request import urlopen, Request
from html.parser import HTMLParser
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:18765/'

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.build, self.links, self.resources = None, [], []
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'body': self.build = attrs.get('data-build')
        if tag == 'a' and attrs.get('href'): self.links.append(attrs['href'])
        if tag == 'script' and attrs.get('src'): self.resources.append(attrs['src'])
        if tag == 'link' and attrs.get('rel') == 'stylesheet': self.resources.append(attrs['href'])

def read(url):
    with urlopen(Request(url, headers={'Cache-Control':'no-cache'}), timeout=10) as response:
        data = response.read()
        return data, response.status, response.headers.get('Cache-Control')

def main():
    first, status, cache = read(BASE+'index.html')
    build = Page(first.decode('utf-8')).build
    assert build, 'Preview is serving legacy HTML without a build marker'
    queue, visited, checks = [BASE+'index.html?v='+build], set(), []
    while queue:
        url = queue.pop(0)
        if url in visited: continue
        visited.add(url)
        data, status, cache = read(url)
        parsed = urlsplit(url)
        path = parsed.path.lstrip('/')
        assert status == 200, url
        assert cache == 'no-store', 'Preview caching enabled: '+url
        assert hashlib.sha256(data).digest() == hashlib.sha256((ROOT/path).read_bytes()).digest(), 'Served file differs from disk: '+url
        page = Page(data.decode('utf-8'))
        assert page.build == build, 'Mixed website versions: '+url
        for link in page.links:
            target = urlsplit(urljoin(url,link))
            if target.path.endswith('.html'):
                assert (target.scheme, target.netloc) == ('http','127.0.0.1:18765'), 'Internal link leaves preview: '+link
                assert parse_qs(target.query).get('v') == [build], 'Unversioned page link: '+link
                queue.append(target._replace(fragment='').geturl())
        for link in page.resources:
            target = urljoin(url,link)
            assert parse_qs(urlsplit(target).query).get('v') == [build], 'Unversioned code asset: '+link
            _, asset_status, asset_cache = read(target)
            assert asset_status == 200 and asset_cache == 'no-store'
        checks.append({'url':url,'status':status,'build':page.build,'cacheControl':cache,'matchesDisk':True})
    result = {'date':'2026-10-09','build':build,'checks':checks,'errors':[], 'scope':'HTTP navigation graph, response bytes and cache headers; not browser rendering or click simulation'}
    output = ROOT.parent/'PROJECT_STUDY/WEBSITE_UPGRADE_2026-10-07/HTTP_AUDIT_2026-10-09.json'
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'PASS: {len(checks)} linked page/query combinations serve current local HTML with no-store; styles/scripts versioned.')

if __name__ == '__main__': main()
