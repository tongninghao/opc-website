"""Check deployed static routes, markup, resources and responsive image metadata."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['index.html','about.html','supply-chain.html','flagship.html','contact.html','pages/gift.html','pages/instant.html','pages/cold-chain.html']
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.elements, self.ids = [], [], [], []
        self.feed(source)
        if self.stack:
            self.errors.append('Unclosed tags: '+str(self.stack))
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag not in VOID:
            self.stack.append(tag)
    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append('Invalid closing tag: '+tag)
        else:
            self.stack.pop()

def check():
    documents = {name: Document((ROOT/name).read_text(encoding='utf-8')) for name in PAGES}
    results, errors = {}, []
    for name, doc in documents.items():
        failures = list(doc.errors)
        tags = [tag for tag, _ in doc.elements]
        if tags.count('h1') != 1: failures.append('Expected exactly one h1')
        if tags.count('main') != 1: failures.append('Expected exactly one main')
        if len(doc.ids) != len(set(doc.ids)): failures.append('Duplicate IDs')
        metas = [a for t,a in doc.elements if t == 'meta']
        if not any(a.get('name') == 'description' and a.get('content') for a in metas): failures.append('Missing description')
        if not any(t=='link' and a.get('rel')=='canonical' for t,a in doc.elements): failures.append('Missing canonical')
        images = [a for t,a in doc.elements if t=='img']
        for a in images:
            if 'alt' not in a: failures.append('Missing image alt')
            if not a.get('width') or not a.get('height'): failures.append('Missing image dimensions')
        for tag, attrs in doc.elements:
            urls = []
            if tag in ('a','link') and attrs.get('href'): urls.append(attrs['href'])
            if tag in ('img','script','video','source') and attrs.get('src'): urls.append(attrs['src'])
            if tag == 'video' and attrs.get('poster'): urls.append(attrs['poster'])
            if attrs.get('srcset'): urls.extend(x.strip().split()[0] for x in attrs['srcset'].split(','))
            for url in urls:
                parsed = urlsplit(url)
                if parsed.scheme or parsed.netloc: continue
                target = ((ROOT/name).parent/unquote(parsed.path)).resolve() if parsed.path else ROOT/name
                if not target.is_relative_to(ROOT): failures.append('Link escapes website: '+url)
                elif not target.is_file(): failures.append('Missing resource: '+url)
                if parsed.fragment and target.suffix == '.html' and target.is_file():
                    target_name = target.relative_to(ROOT).as_posix()
                    if target_name in documents and parsed.fragment not in documents[target_name].ids:
                        failures.append('Missing anchor: '+url)
        if any(t=='script' and a.get('src') and 'defer' not in a for t,a in doc.elements): failures.append('Blocking script')
        results[name] = {'h1': tags.count('h1'), 'images':len(images), 'responsiveImages':sum('srcset' in a for a in images), 'lazyImages':sum(a.get('loading')=='lazy' for a in images), 'errors':failures}
        errors.extend(name+': '+f for f in failures)
    media = json.loads((ROOT/'assets/media/manifest.json').read_text(encoding='utf-8'))
    original = sum(d['originalBytes'] for n,d in media.items() if n!='gift-hero')
    defaults = sum(next((v['bytes'] for v in d['variants'] if v['width']>=960),d['variants'][-1]['bytes']) for n,d in media.items() if n!='gift-hero')
    smallest = sum(d['variants'][0]['bytes'] for n,d in media.items() if n!='gift-hero')
    payload = {'pages':results, 'errors':errors, 'imageComparison':{'scope':f'{len(media)-1} reused source images; default variants are 960 or 1280px; not whole-page traffic','originalBytes':original,'defaultVariantBytes':defaults,'smallestVariantBytes':smallest,'defaultReductionPercent':round(100*(1-defaults/original),1)}, 'generatedHero':media['gift-hero']['variants']}
    print(json.dumps(payload,ensure_ascii=False,indent=2))
    return payload

if __name__ == '__main__':
    result = check()
    if '--save' in sys.argv:
        destination = ROOT.parent/'PROJECT_STUDY/WEBSITE_UPGRADE_2026-10-07/STATIC_AUDIT.json'
        destination.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    sys.exit(1 if result['errors'] else 0)
