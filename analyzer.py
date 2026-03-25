#!/usr/bin/env python3
"""Git Commit Analyzer — Analyze commit quality and patterns"""

import argparse
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

VAGUE_WORDS = {'fix', 'update', 'change', 'modify', 'edit', 'wip', 'stuff', 'things', 'misc', 'minor'}
CONVENTIONAL_PREFIXES = {'feat', 'fix', 'refactor', 'docs', 'test', 'chore', 'style', 'perf', 'ci', 'build'}


def get_commits(repo_path, days=90, author=None):
    cmd = ['git', '-C', repo_path, 'log', f'--since={days} days ago',
           '--pretty=format:%H|%an|%ae|%aI|%s', '--shortstat']
    if author:
        cmd.extend(['--author', author])
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    commits = []
    lines = result.stdout.strip().split('\n')
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if '|' in line and len(line.split('|')) >= 5:
            parts = line.split('|', 4)
            commit = {
                'hash': parts[0], 'author': parts[1], 'email': parts[2],
                'date': parts[3], 'message': parts[4]
            }
            # Look for stat line
            if i + 1 < len(lines):
                stat_line = lines[i + 1].strip()
                insertions = re.search(r'(\d+) insertion', stat_line)
                deletions = re.search(r'(\d+) deletion', stat_line)
                commit['insertions'] = int(insertions.group(1)) if insertions else 0
                commit['deletions'] = int(deletions.group(1)) if deletions else 0
                commit['files_changed'] = int(re.search(r'(\d+) file', stat_line).group(1)) if re.search(r'(\d+) file', stat_line) else 0
                i += 1
            commits.append(commit)
        i += 1
    
    return commits


def analyze_message_quality(message):
    if not message or len(message.strip()) == 0:
        return 'bad', 'empty message'
    words = message.lower().split()
    if len(words) == 1:
        return 'bad', 'single word'
    if len(words) <= 2 and words[0] in VAGUE_WORDS:
        return 'vague', f'vague: "{message}"'
    if re.match(r'^(fix|update|change)\s', message.lower()) and len(words) <= 3:
        return 'vague', f'too short: "{message}"'
    return 'good', None


def detect_conventional(message):
    match = re.match(r'^(\w+)[\(:]', message.lower())
    if match and match.group(1) in CONVENTIONAL_PREFIXES:
        return match.group(1)
    return None


def analyze(commits):
    if not commits:
        return {'error': 'No commits found'}
    
    quality = Counter()
    conventional = Counter()
    authors = Counter()
    days_of_week = Counter()
    hours = Counter()
    vague_examples = []
    large_commits = []
    
    for c in commits:
        # Quality
        q, reason = analyze_message_quality(c['message'])
        quality[q] += 1
        if q == 'vague' and len(vague_examples) < 5:
            vague_examples.append(c['message'])
        
        # Conventional
        prefix = detect_conventional(c['message'])
        if prefix:
            conventional[prefix] += 1
        
        # Authors
        authors[c['author']] += 1
        
        # Time patterns
        try:
            dt = datetime.fromisoformat(c['date'])
            days_of_week[dt.strftime('%A')] += 1
            hours[dt.hour] += 1
        except (ValueError, TypeError):
            pass
        
        # Large commits
        total_lines = c.get('insertions', 0) + c.get('deletions', 0)
        if total_lines > 500:
            large_commits.append({'hash': c['hash'][:8], 'message': c['message'][:50], 'lines': total_lines})
    
    total = len(commits)
    msg_lengths = [len(c['message']) for c in commits]
    
    return {
        'total_commits': total,
        'contributors': len(authors),
        'quality': {
            'good': quality['good'], 'good_pct': round(quality['good'] / total * 100),
            'vague': quality['vague'], 'vague_pct': round(quality['vague'] / total * 100),
            'bad': quality['bad'], 'bad_pct': round(quality['bad'] / total * 100),
            'examples': vague_examples
        },
        'conventional': dict(conventional.most_common()),
        'avg_message_length': round(sum(msg_lengths) / len(msg_lengths)),
        'most_active_day': days_of_week.most_common(1)[0] if days_of_week else None,
        'most_active_hour': hours.most_common(1)[0] if hours else None,
        'top_contributors': dict(authors.most_common(5)),
        'large_commits': large_commits[:5],
        'quality_score': round(quality['good'] / total * 100)
    }


def print_report(analysis, repo_path):
    print(f'=== Git Commit Analysis ===')
    print(f'Repository: {repo_path}')
    print(f'\n📊 Overview:')
    print(f'  Total commits: {analysis["total_commits"]}')
    print(f'  Contributors: {analysis["contributors"]}')
    
    if analysis.get('most_active_day'):
        day, count = analysis['most_active_day']
        print(f'  Most active day: {day} ({count} commits)')
    if analysis.get('most_active_hour'):
        hour, count = analysis['most_active_hour']
        print(f'  Most active hour: {hour}:00 ({count} commits)')
    
    q = analysis['quality']
    print(f'\n📝 Commit Message Quality (score: {analysis["quality_score"]}%):')
    print(f'  ✅ Good: {q["good"]} ({q["good_pct"]}%)')
    print(f'  ⚠️  Vague: {q["vague"]} ({q["vague_pct"]}%)')
    print(f'  🔴 Bad: {q["bad"]} ({q["bad_pct"]}%)')
    print(f'  Avg length: {analysis["avg_message_length"]} chars')
    
    if analysis['conventional']:
        print(f'\n🏷️ Conventional Commits:')
        for prefix, count in analysis['conventional'].items():
            pct = round(count / analysis['total_commits'] * 100)
            print(f'  {prefix}: {count} ({pct}%)')
    
    if analysis['large_commits']:
        print(f'\n⚠️ Large Commits (>500 lines):')
        for lc in analysis['large_commits']:
            print(f'  {lc["hash"]} ({lc["lines"]} lines) — {lc["message"]}')
    
    if q['examples']:
        print(f'\n📋 Vague message examples:')
        for ex in q['examples']:
            print(f'  - "{ex}"')


def main():
    parser = argparse.ArgumentParser(description='Git Commit Analyzer')
    parser.add_argument('repo', nargs='?', default='.', help='Repository path')
    parser.add_argument('--days', type=int, default=90)
    parser.add_argument('--author', help='Filter by author')
    parser.add_argument('--output', help='JSON output file')
    parser.add_argument('--min-quality', type=int, help='Minimum quality score')
    parser.add_argument('--fail-below', action='store_true')
    args = parser.parse_args()
    
    commits = get_commits(args.repo, args.days, args.author)
    analysis = analyze(commits)
    
    if 'error' in analysis:
        print(analysis['error'])
        sys.exit(1)
    
    print_report(analysis, args.repo)
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(analysis, f, indent=2)
        print(f'\nReport saved: {args.output}')
    
    if args.min_quality and args.fail_below:
        if analysis['quality_score'] < args.min_quality:
            print(f'\n🔴 Quality score {analysis["quality_score"]}% below minimum {args.min_quality}%')
            sys.exit(1)


if __name__ == '__main__':
    main()
