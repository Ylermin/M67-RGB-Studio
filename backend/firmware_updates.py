"""Read public release metadata only. Never download or flash firmware here."""
import json
import re
from urllib.request import Request, urlopen

RELEASES_URL = 'https://api.github.com/repos/Ylermin/M67-RGB-Studio/releases?per_page=30'
ASSET = re.compile(r'xvx_m67_rgb_v([1-9][0-9]{0,2})(?:_dna)?\.bin', re.ASCII)


def latest_version(releases):
    """Consider only public non-draft releases containing the Windows application."""
    if not isinstance(releases, list):
        return 0
    best = 0
    for release in releases:
        if not isinstance(release, dict) or release.get('draft') is not False:
            continue
        assets = release.get('assets')
        if not isinstance(assets, list):
            continue
        names = {a['name'] for a in assets if isinstance(a, dict)
                 and isinstance(a.get('name'), str) and a.get('state') == 'uploaded'}
        if 'M67-RGB-Studio.exe' not in names:
            continue
        for name in names:
            match = ASSET.fullmatch(name)
            if match:
                best = max(best, int(match.group(1)))
    return best


def check_release():
    """Bounded, unauthenticated HTTPS request; fail quietly when offline."""
    try:
        request = Request(RELEASES_URL, headers={
            'User-Agent': 'M67-RGB-Studio', 'Accept': 'application/vnd.github+json'})
        with urlopen(request, timeout=4) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000:
            return 0
        return latest_version(json.loads(data))
    except (OSError, ValueError):
        return 0
