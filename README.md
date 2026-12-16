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
| `models/<study>/<run>/` | public registered runs: bundle, `RUN_CARD.json`, run spec, mechanism (immutable) |
| `private/` | never in git: see below |
| `runs/` | run specs (`<id>.toml`) |
| `licences/` | per-study licence records |
| `src/pktmodels/` | `pkt-models` CLI: pack, fetch, build, register, export-public, verify |
| `docs/` | flow, contracts, licensing, worked example |
| `CLAUDE.md`, `.claude/` | rules and skills for working with Claude Code |

## Use

```bash
uv sync --locked --extra dev      # Python 3.14, versions from uv.lock
uv run pytest -q
uv run pkt-models verify
```

If a fit stops with `cannot allocate memory in static TLS block`, start it with this setting (glibc, Linux):

```bash
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=1000000 uv run python my_fit_script.py
```

## What stays in `private/`

`private/` and `work/` are gitignored. Papers, digitized values and anything built from them stay there:

| path | content |
|---|---|
| `private/*.csv`, `private/*.pdf` | digitized series, papers and supplements |
| `private/packs/<study>/` | ChronosPTM study packs |
| `private/fetched*/` | fetched records and `data_ref.json` |
| `private/scenarios/` | altered copies for sensitivity runs: **not measurements**, never for ChronosPTM |
| `private/models/` | private registered runs and their `index.json` |
| `private/run_notes/`, `private/scripts/` | notes, fit scripts |
| `work/<project>/` | built projects and runs |

## Emulated and real records

`pkt-models fetch --emulate` imitates ChronosPTM's processing on a pack; `fetch --api URL --study-id N` reads what ChronosPTM
serves. `data_ref.json` and the run card say which one was used, and `register --public` refuses emulated records.

Start with [docs/FLOW.md](docs/FLOW.md).
