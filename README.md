# MIS Studio Agent Skills

A collection of Claude Code skills for automating common tasks.

## Skills

| Skill | Description |
|-------|-------------|
| [website-alive](skills/website-alive/) | Comprehensive website health checker that goes beyond HTTP 200 - verifying visual rendering, content presence, layout integrity, and resource loading |
| [timesheet](skills/timesheet/) | Check and analyze company timesheet data from Google Sheets |

## Quick Start

Each skill has its own setup and usage instructions. Navigate to the skill folder for details.

### Website Alive

Check if a website is truly alive and displaying correctly:

```bash
cd skills/website-alive

# Setup (one-time)
bash scripts/setup.sh

# Run health check
python3 scripts/check_alive.py https://example.com
```

[Full documentation](skills/website-alive/README.md)

### Timesheet

Analyze timesheet data from Google Sheets:

```bash
cd skills/timesheet

# Download and analyze timesheet
gog sheets download <spreadsheet_id> --format=csv
```

[Full documentation](skills/timesheet/SKILL.md)

## Structure

```
mis-studio-agent-skills/
├── README.md
└── skills/
    ├── website-alive/
    │   ├── SKILL.md          # Skill instructions for Claude
    │   ├── README.md         # Project documentation
    │   └── scripts/
    │       ├── setup.sh      # Dependency installer
    │       └── check_alive.py
    └── timesheet/
        └── SKILL.md
```

## Adding New Skills

1. Create a folder under `skills/`
2. Add a `SKILL.md` with skill instructions
3. Optionally add a `README.md` for detailed documentation
4. Add any scripts under `scripts/`
