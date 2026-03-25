# Git Commit Analyzer 📊

Analyze your git history for commit quality, patterns, and productivity insights.

## What It Shows

```
=== Git Commit Analysis ===
Repository: my-project
Period: Last 30 days

📊 Overview:
  Total commits: 147
  Contributors: 5
  Average commits/day: 4.9
  Most active day: Monday (28 commits)
  Most active hour: 14:00-15:00 (23 commits)

📝 Commit Message Quality:
  ✅ Good messages: 112 (76%)
  ⚠️  Vague messages: 23 (16%) — "fix", "update", "wip"
  🔴 Bad messages: 12 (8%) — empty, single word
  Average length: 48 characters

🏷️ Conventional Commits:
  feat: 45 (31%)
  fix: 38 (26%)
  refactor: 21 (14%)
  docs: 15 (10%)
  test: 12 (8%)
  chore: 16 (11%)

📈 Trends:
  Commit frequency: ↑ 15% vs previous month
  Code churn: 2.3 (lines changed per commit)
  Largest commit: abc1234 (847 lines) — consider splitting
```

## Quick Start

```bash
git clone https://github.com/spinov001-art/git-commit-analyzer
cd git-commit-analyzer

# Analyze current repo
python analyzer.py /path/to/your/repo

# Last 30 days
python analyzer.py /path/to/repo --days 30

# JSON output
python analyzer.py /path/to/repo --output report.json

# Specific author
python analyzer.py /path/to/repo --author "John"
```

No dependencies needed. Pure Python 3 + git.

## Checks

- **Message quality** — flags vague ("fix", "update", "wip") and bad (empty, 1-word) messages
- **Conventional commits** — detects feat/fix/refactor/docs/test/chore prefixes
- **Commit size** — flags oversized commits (>500 lines changed)
- **Time patterns** — when does the team commit most?
- **Contributor balance** — is one person doing 90% of commits?
- **Code churn** — ratio of lines added vs deleted

## CI/CD Integration

```yaml
# Fail if commit messages are low quality
- name: Check commit quality
  run: python analyzer.py . --min-quality 70 --fail-below
```

## Related

- [env-secrets-checker](https://github.com/spinov001-art/env-secrets-checker) — Check for leaked secrets
- [API Vulnerability Scanner](https://github.com/spinov001-art/api-vulnerability-scanner) — API security
- [Awesome Free APIs](https://github.com/spinov001-art/awesome-free-apis-2026) — 300+ free APIs

## License

MIT
