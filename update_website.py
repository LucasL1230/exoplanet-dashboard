"""Refresh a custom website from the pipeline dashboard; standard library only."""
import argparse
import json
import re
import shutil
from pathlib import Path


def section_pattern(title):
    return re.compile(r'(<section\b[^>]*>\s*<h2[^>]*>\s*' + re.escape(title) + r'\s*</h2>)([\s\S]*?)(</section>)')


def refresh(site, dashboard):
    metrics = re.compile(r'<div class="metrics-grid">[\s\S]*?(?=\s*</section>)')
    match = metrics.search(dashboard)
    if not match or len(metrics.findall(site)) != 1:
        raise ValueError('Cannot locate the dashboard metrics.')
    site = metrics.sub(lambda _: match.group(), site, count=1)
    for title in ('Top Priority Targets', 'Model Snapshot', 'Feature Importance', 'Leaderboard Changes', 'Run History'):
        pattern = section_pattern(title)
        source = pattern.search(dashboard)
        if not source or len(pattern.findall(site)) != 1:
            raise ValueError('Cannot locate section: ' + title)
        site = pattern.sub(lambda m: m.group(1) + source.group(2) + m.group(3), site, count=1)
    source = re.search(r'const shortlistData\s*=\s*(\[[\s\S]*?\]);', dashboard)
    if not source:
        raise ValueError('Cannot locate shortlist data.')
    records = json.loads(source.group(1))
    if not records or not all('pl_name' in row and 'follow_up_priority_score' in row for row in records):
        raise ValueError('Shortlist data is empty or incomplete.')
    pattern = re.compile(r'const shortlistData\s*=\s*\[[\s\S]*?\];')
    if len(pattern.findall(site)) != 1:
        raise ValueError('Cannot locate website shortlist.')
    site = pattern.sub(lambda _: 'const shortlistData = ' + source.group(1) + ';', site, count=1)
    return site, len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', default='index.html', help='Custom website HTML to update')
    parser.add_argument('--dashboard', default='data/reports/latest_dashboard.html')
    parser.add_argument('--skip-figures', action='store_true', help='Update HTML only; figures must be copied separately')
    args = parser.parse_args()
    site_path = Path(args.site).resolve()
    dashboard_path = Path(args.dashboard).resolve()
    if site_path == dashboard_path:
        parser.error('Website and generated dashboard must be different files.')
    updated, count = refresh(site_path.read_text(encoding='utf-8-sig'), dashboard_path.read_text(encoding='utf-8-sig'))
    figures = []
    if not args.skip_figures:
        for name in sorted(set(re.findall(r'src="figures/([^"/]+)"', updated))):
            source = dashboard_path.parent / 'figures' / name
            if not source.is_file():
                raise FileNotFoundError('Missing figure: ' + str(source))
            figures.append(source)
    backup = site_path.with_name(site_path.name + '.bak')
    if not backup.exists():
        shutil.copy2(site_path, backup)
    if figures:
        destination = site_path.parent / 'figures'
        destination.mkdir(parents=True, exist_ok=True)
        for source in figures:
            target = destination / source.name
            if source.resolve() != target.resolve():
                shutil.copy2(source, target)
    temporary = site_path.with_name(site_path.name + '.tmp')
    temporary.write_text(updated, encoding='utf-8')
    temporary.replace(site_path)
    print(f'Updated {site_path}: {count} shortlist planets; {len(figures)} figures copied.')
    print('Original HTML backup: ' + str(backup))
    print('Publish index.html and the figures folder to your website repository.')


if __name__ == '__main__':
    main()
