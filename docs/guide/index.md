# Guide: from a paper to a fitted model

This guide takes a published time course and a question about it to a fitted model you can open, check and share. It is for
people who model; you do not need to read source code. Every protein and number in it is **invented**.

## What you get

A *project* is one folder. You change only what is in `studies/`.

```text
project/
  analysis.py            the whole analysis as a script
  analysis.ipynb         the same analysis as a notebook
  studies/<hypothesis>/  one study folder per hypothesis
  results/<hypothesis>/  the fitted run and its bundle (written)
  report/                tables, figure, SBML, PEtab (written)
```

A *study folder* holds everything one fit reads:

| file | what it holds | who writes it |
|---|---|---|
| `data.xlsx` | the measured time courses | you, or `pkt-models fetch` |
| `ids.csv`, `ids_input.csv` | the canonical id of every measured site and protein | `phoskintime study map` |
| `network/` | which kinase acts on which site, which transcription factor on which gene | `ptmweave build` |
| `mechanism.toml` | the reactions and rate laws: your hypothesis | template, then you |
| `config.toml` | fit settings | template, then you |

The script and the notebook lie beside the study folders and not in them. Every file of a study folder is hashed into the
run, so saving a notebook there would make the folder differ from the run it produced.

## Try it

```bash
git clone https://github.com/bibymaths/phoskintime-models && cd phoskintime-models
uv sync --locked --extra dev
uv run python examples/guide/make_study.py work/guide     # writes the invented project
uv run python work/guide/analysis.py                      # check, fit, compare, export
```

The example has two small fits and takes about a minute on a laptop.

For your own data, copy `analysis.py` and `analysis.ipynb` into a new folder and replace `studies/`.

## The pages

1. [From a paper to results](paper.md): the whole path on one page.
2. [Data](data.md): sheets, units, replicates, conditions, ids, smoothing.
3. [Network](network.md): curated and predicted edges, weights, kinases without data, no network.
4. [Mechanism](mechanism.md): the four families, crosstalk, other modifications, your own rate law.
5. [Fit](fit.md): settings, bounds, priors, pooling, unmeasured transcription factors.
6. [Results](results.md): reading a run, comparing hypotheses, uncertainty, the bundle.
7. [Predict and plan](predict.md): knockouts, models without data, experiment design, exports, viewers.
8. [What it cannot tell you](limits.md): read this before you write a sentence about a parameter.

## Running the Python examples

Each Python block runs from the project folder. In a notebook, paste it as it is. In a script, put it under
`if __name__ == "__main__":`, because PhosKinTime starts worker processes that import your file again. Blocks of one page build
on each other.
