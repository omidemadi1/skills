# Marketing Agent Team (v1)

A set of six AI agents that run a short-form video sales pipeline for one product. The pipeline runs without approval gates. You are involved only through specific tasks, written with exact instructions, when a step needs something only you can supply (for example, founder footage or access to an account).

## Scope of v1

- One project runs at a time, and each project has exactly one product.
- Projects are isolated. Each project has its own workspace, content store, baselines, and learned evidence. Nothing is shared between projects.
- The first product is digital (an app). Physical-product skills (stock checks, shipping, product reference consistency) are deferred.
- All files are in English. Agents produce content in the language set in `market.yaml`, so the same pipeline works for any language.

## The six agents

| Agent | Responsibility |
|---|---|
| `trend-scout` | Fills open cadence slots with trend-based content briefs that fit the product's pillars. |
| `scriptwriter` | Chooses the content type and production route, then writes the Production Package. |
| `reviewer` | Verifies claims and compliance, reviews keyframes before video generation, and reviews the final render. |
| `video-producer` | Produces keyframes, clips, voice, subtitles, and the final assembled video. |
| `distribution` | Adapts posts per network, creates tracking links, checks CTAs, schedules, publishes, and handles comments and DMs. |
| `analyst` | Pulls metrics at +72 hours, writes lessons, and updates baselines and technique evidence. |

## Layout

```
marketing-agent-team/
├── README.md                  this file
├── FLOW.md                    pipeline order, retry rules, escalation rules
├── workspace-template/        copy this for each project
│   ├── config/                market, product brief, cadence, pillars, env template
│   ├── brand/Design.md        visual identity (created with the design-creator skill)
│   ├── references/claims.md   the only claims content may make
│   └── store/                 content store (created by store.py init)
├── shared/
│   ├── schemas/               Production Package schema, store schema
│   ├── templates/task.md      format for tasks sent to you
│   └── scripts/               store.py, validate_config.py
├── agents/
│   ├── trend-scout/           AGENT.md + skills/
│   ├── scriptwriter/          AGENT.md + skills/
│   ├── reviewer/              AGENT.md + skills/
│   ├── video-producer/        AGENT.md + skills/
│   ├── distribution/          AGENT.md + skills/
│   └── analyst/               AGENT.md + skills/
└── tests/test_scripts.py      tests for every script
```

Each agent folder has an `AGENT.md` file (role, inputs, outputs, rules) and a `skills/` folder. Each skill is a folder with a `SKILL.md` file, and optionally `scripts/` for deterministic code and `references/` for documentation loaded on demand.

## Setting up a new project

1. Copy `workspace-template/` to `projects/<project-id>/`.
2. Fill in `config/market.yaml`, `config/product-brief.yaml`, `config/cadence.yaml`, and `config/pillars.yaml`. Replace every `TODO`.
3. Create `brand/Design.md` with the design-creator skill.
4. Write the verified claims in `references/claims.md`.
5. Copy `config/.env.example` to `config/.env` and fill in the API keys. Never commit `.env`.
6. Validate the configuration:
   `python3 shared/scripts/validate_config.py projects/<project-id>/config`
7. Create the content store:
   `python3 shared/scripts/store.py init projects/<project-id>/store/store.db`
8. Start the daily cycle described in `FLOW.md`.

## Requirements

- Python 3.10 or later
- PyYAML (the only external package): `pip install pyyaml`
- SQLite is part of the Python standard library.

## Running the tests

```
python3 tests/test_scripts.py
```

The tests use temporary directories and do not change any project.
