"""Validate source fingerprints, image sizes, MP4 decoding and local byte ranges."""
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import hashlib
import json
import re
import struct
import subprocess
import sys
from PIL import Image
from importlib.util import spec_from_file_location, module_from_spec

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/'dist/media-audit.json'


def main():
    manifest = json.loads((ROOT/'assets/media/manifest.json').read_text(encoding='utf-8'))
    variants = 0
    for name, family in manifest.items():
        source = ROOT.parent/family['source']
        assert hashlib.sha256(source.read_bytes()).hexdigest() == family['sha256'], name+' source changed'
        for item in family['variants']:
            asset = ROOT/item['file']
            assert asset.stat().st_size == item['bytes']
            with Image.open(asset) as image:
                assert image.size == (item['width'], item['height'])
                image.verify()
            variants += 1
    for name in ['gift-homecoming', 'takeaway']:
        family = manifest[name]
        assert family['source'].endswith('.png') and family['quality'] == 92
        assert [v['width'] for v in family['variants']] == [640, 1280, 1672]
    source = ROOT/'assets/video/brand-film-v2.mp4'
    binary = source.read_bytes()
    atoms, offset = [], 0
    while offset < len(binary):
        size, atom = struct.unpack('>I4s', binary[offset:offset+8])
        assert size >= 8
        atoms.append(atom.decode('ascii'))
        offset += size
    assert offset == len(binary) and atoms.index('moov') < atoms.index('mdat'), 'MP4 lacks faststart'
    spec = spec_from_file_location('film_encoder', ROOT/'scripts/create-film-placeholder.py')
    generator = module_from_spec(spec)
    spec.loader.exec_module(generator)
    ffmpeg = generator.encoder(None)
    decoded = subprocess.run([ffmpeg,'-hide_banner','-i',str(source),'-f','null','-'],
                             capture_output=True, text=True, encoding='utf-8', check=True)
    diagnostic = decoded.stderr
    assert '1280x720' in diagnostic and 'yuv420p' in diagnostic and 'h264 (High)' in diagnostic
    assert 'Audio: aac (LC)' in diagnostic and '48000 Hz, stereo' in diagnostic
    files = json.loads((source.parent/'manifest.json').read_text(encoding='utf-8'))['files']
    for name, item in files.items():
        assert hashlib.sha256((source.parent/name).read_bytes()).hexdigest() == item['sha256']
    assert re.search(r'frame=\s*3024\b', diagnostic), 'Did not decode 3024 frames'
    assert '00:02:06.00' in diagnostic
    url = 'http://127.0.0.1:18765/assets/video/'+source.name
    with urlopen(Request(url, method='HEAD'), timeout=10) as response:
        assert response.status == 200
        assert response.headers['Content-Type'] == 'video/mp4'
        assert int(response.headers['Content-Length']) == len(binary)
        assert response.headers['Accept-Ranges'] == 'bytes'
    checks = []
    cases = [('bytes=0-1', binary[:2]), ('bytes=100-199', binary[100:200]),
             ('bytes=-128', binary[-128:]), (f'bytes={len(binary)-20}-', binary[-20:])]
    for header, expected in cases:
        with urlopen(Request(url, headers={'Range':header}), timeout=10) as response:
            assert response.status == 206 and response.read() == expected
            assert int(response.headers['Content-Length']) == len(expected)
            checks.append({'range':header, 'status':206, 'bytes':len(expected)})
    for header in [f'bytes={len(binary)+1}-', 'bytes=12-1', 'bytes=-0']:
        try:
            urlopen(Request(url, headers={'Range':header}), timeout=10)
            raise AssertionError('Invalid range accepted: '+header)
        except HTTPError as error:
            assert error.code == 416
            checks.append({'range':header, 'status':416})
    with urlopen(url, timeout=10) as response:
        assert response.read() == binary and response.headers['Cache-Control'] == 'no-store'
    output = {'date':'2026-12-25','imageFamilies':len(manifest),'verifiedWebPs':variants,
              'sourceHashesMatch':True,'highDetailFixes':['gift-homecoming','takeaway'],
              'mp4':{'bytes':len(binary),'atoms':atoms,'framesDecoded':3024,'seconds':126,
                     'dimensions':[1280,720],'codec':'H.264 High','pixelFormat':'yuv420p','audio':'AAC-LC stereo'},
              'httpRangeChecks':checks,'errors':[],
              'scope':'File decoding and HTTP checks; not browser or physical device playback verification'}
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
