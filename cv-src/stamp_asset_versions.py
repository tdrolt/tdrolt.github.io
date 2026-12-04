#!/usr/bin/env python3
"""Stamp a content hash onto the PDF and preview-image URLs in the viewer pages.

A browser caches a PDF by its URL and does not care that the bytes behind it
changed, so rebuilding the CV leaves anyone who has already opened it looking
at the old one. Versioning the URL is what actually busts that.

Run after rebuilding either PDF. build-cv.py calls it automatically.

    python cv-src/stamp_asset_versions.py
"""
import hashlib
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# page -> (href prefix the page uses to reach the repo root, assets it links)
PAGES = {
    'cv/index.html': ('../', ['assets/cv.pdf',
                              'images/cv-preview.jpg', 'images/cv-preview.webp']),
    'gdd/index.html': ('../', ['assets/project-overpower-gdd.pdf',
                               'images/gdd-preview.jpg', 'images/gdd-preview.webp']),
    # The homepage sits at the root, so it links the same files without the ../
    'index.html': ('', ['images/overpower.jpg', 'images/overpower.webp']),
}


def short_hash(path):
    with open(path, 'rb') as fh:
        return hashlib.sha1(fh.read()).hexdigest()[:8]


def main():
    changed = 0
    for page, (prefix, assets) in PAGES.items():
        page_path = os.path.join(ROOT, page.replace('/', os.sep))
        if not os.path.exists(page_path):
            print('skipped (missing): %s' % page)
            continue
        html = io.open(page_path, encoding='utf-8').read()
        before = html

        for asset in assets:
            asset_path = os.path.join(ROOT, asset.replace('/', os.sep))
            if not os.path.exists(asset_path):
                print('  skipped (missing asset): %s' % asset)
                continue
            ver = short_hash(asset_path)
            name = asset.split('/')[-1]
            # match ../<dir>/<name> plus any existing ?v=..., keeping any #fragment
            pattern = re.compile(
                r'(' + re.escape(prefix) + r'(?:assets|images)/' + re.escape(name)
                + r')(\?v=[0-9a-f]+)?(?=[#"])')
            html, n = pattern.subn(lambda m: '%s?v=%s' % (m.group(1), ver), html)
            print('  %-34s v=%s  (%d refs)' % (name, ver, n))

        if html != before:
            io.open(page_path, 'w', encoding='utf-8', newline='').write(html)
            changed += 1
            print('%s updated' % page)
        else:
            print('%s already current' % page)

    print('\n%d page(s) rewritten' % changed)


if __name__ == '__main__':
    main()
