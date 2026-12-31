"""Verify canonical hosting and the pending noindex publication state."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://www.assyrialivingarchive.org'
config = json.loads((ROOT / 'site.config.json').read_text(encoding='utf-8'))
assert config == {'site_url': DOMAIN, 'base_path': '', 'allow_indexing': False}, config
index = (ROOT / 'dist' / 'index.html').read_text(encoding='utf-8')
assert '<link rel="canonical" href="' + DOMAIN + '/">' in index
assert '<meta name="robots" content="noindex,nofollow">' in index
assert 'andrewzaia.github.io' not in index
robots = (ROOT / 'dist' / 'robots.txt').read_text(encoding='utf-8')
assert 'User-agent: *' in robots and 'Disallow: /' in robots, robots
assert 'Sitemap:' not in robots, robots
assert not (ROOT / 'dist' / 'sitemap.xml').exists(), 'Sitemap must remain absent while indexing is disabled'
stewardship = (ROOT / 'dist' / 'stewardship' / 'index.html').read_text(encoding='utf-8')
assert '<strong>Search indexing deliberately disabled.</strong>' in stewardship
assert 'Indexing enabled by release configuration.' not in stewardship
worker = json.loads((ROOT / 'worker' / 'wrangler.jsonc').read_text(encoding='utf-8'))
assert worker.get('workers_dev') is False, 'Contribution Worker must not expose a workers.dev hostname'
print('Canonical public domain and pending noindex state checks passed.')
