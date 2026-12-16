# phoskintime-models

Fitted [PhosKinTime](https://github.com/bibymaths/phoskintime) models, and nothing else. Each model is a run bundle
(`.pkt.zip`, viewable in [phoskintime-vis](https://github.com/BioVisForge/phoskintime-vis) and the phoskintime
explorer) with a run card tying it to the data it was fitted to, the run spec and the mechanism file.

- **Data** are not stored here. They live in ChronosPTM; a run card records a hash of the records used.
- **Fitting** is done by the `phoskintime` library (Python 3.14), by the owner, not by the tooling here.
- **Licences**: every study has `licences/<study>.toml`. A bundle embeds its input series, so it is published only
  where that file allows it. See [docs/LICENSING.md](docs/LICENSING.md) (not legal advice).

## Layout

| path | content |
|---|---|
| `models/<study>/<run>/` | registered runs: bundle, `RUN_CARD.json`, run spec, mechanism (immutable) |
| `runs/` | run specs (`<id>.toml`) |
| `licences/` | per-study licence records |
| `src/pktmodels/` | `pkt-models` CLI: pack, fetch, build, register, export-public, verify |
| `docs/` | flow, contracts, licensing, worked example |
| `CLAUDE.md`, `.claude/` | rules and skills for working with Claude Code |

## Use

```bash
uv venv --python 3.14 && uv pip install -e '.[dev]'
pytest
pkt-models verify
```

Start with [docs/FLOW.md](docs/FLOW.md).
