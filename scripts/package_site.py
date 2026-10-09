"""Package only the current site's public runtime files. Never deploys anything."""
from pathlib import Path
import hashlib
import json
import re
import zipfile
from audit_site import check, PAGES

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    audit = check()
    if audit['errors']:
        raise SystemExit('Static audit failed; no package created.')
    relative = PAGES + ['css/site.css','js/site.js','js/film.js','robots.txt','sitemap.xml']
    relative += ['assets/video/brand-film-placeholder-v1.mp4','assets/video/brand-film-poster-v1.webp']
    media = json.loads((ROOT/'assets/media/manifest.json').read_text(encoding='utf-8'))
    relative += [v['file'] for family in media.values() for v in family['variants']]
    relative += ['assets/media/brand-mark.webp','assets/media/favicon.png','assets/media/wechat-qr.png']
    build = re.search(r'data-build="([^"]+)"', (ROOT/'index.html').read_text(encoding='utf-8')).group(1)
    destination = ROOT/f'dist/tongninghao-preview-{build}.zip'
    destination.parent.mkdir(exist_ok=True)
    manifest = {}
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(relative):
            data = (ROOT/name).read_bytes()
            info = zipfile.ZipInfo(name, date_time=(2026,10,8,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info,data)
            manifest[name] = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(relative)
    result = {'file':destination.name,'bytes':destination.stat().st_size,'sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),'files':manifest,'deployed':False}
    (destination.parent/'release-manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Package verified: {destination} ({result["bytes"]:,} bytes, {len(relative)} files); not deployed.')
