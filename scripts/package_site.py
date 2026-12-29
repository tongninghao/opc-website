"""Package only the current site's public runtime files. Never deploys anything."""
from pathlib import Path
import hashlib
import json
import re
import zipfile
import argparse
from datetime import datetime, timezone, timedelta
from audit_site import check, PAGES

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='store_true', help='Package the version in version.json as a named release')
    args = parser.parse_args()
    audit = check()
    if audit['errors']:
        raise SystemExit('Static audit failed; no package created.')
    relative = PAGES + ['css/site.css','js/site.js','js/film.js','robots.txt','sitemap.xml','version.json']
    relative += ['assets/video/brand-film-placeholder-v1.mp4','assets/video/brand-film-poster-v1.webp']
    relative += ['assets/video/brand-film-v2.mp4','assets/video/brand-film-poster-v2.jpg']
    media = json.loads((ROOT/'assets/media/manifest.json').read_text(encoding='utf-8'))
    relative += [v['file'] for family in media.values() for v in family['variants']]
    relative += ['assets/media/brand-mark.webp','assets/media/favicon.png','assets/media/wechat-qr.png']
    build = re.search(r'data-build="([^"]+)"', (ROOT/'index.html').read_text(encoding='utf-8')).group(1)
    version = json.loads((ROOT/'version.json').read_text(encoding='utf-8'))
    if version['build'] != build:
        raise SystemExit('Version metadata does not match the generated pages.')
    artifact_name = f'tongninghao-v{version["version"]}' if args.release else f'tongninghao-preview-{build}'
    destination = ROOT/f'dist/{artifact_name}.zip'
    # Match the published release time; deployment also refreshes extracted mtimes.
    packaged_at = datetime.now(timezone(timedelta(hours=8)))
    zip_date = packaged_at.timetuple()[:6]
    destination.parent.mkdir(exist_ok=True)
    manifest = {}
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(relative):
            data = (ROOT/name).read_bytes()
            info = zipfile.ZipInfo(name, date_time=zip_date)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info,data)
            manifest[name] = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(relative)
    result = {'version':version['version'],'build':build,'packagedAt':packaged_at.isoformat(),'file':destination.name,'bytes':destination.stat().st_size,'sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),'files':manifest,'deployed':False}
    manifest_name = f'{artifact_name}-manifest.json' if args.release else 'release-manifest.json'
    (destination.parent/manifest_name).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'Package verified: {destination} ({result["bytes"]:,} bytes, {len(relative)} files); not deployed.')
