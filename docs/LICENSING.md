# Licensing of study data (guidance, not legal advice)

Every study needs a record `phoskintime-models/licences/<study_key>.toml`:

| field | meaning |
|---|---|
| `doi` | the article |
| `license` | `CC0`, `CC-BY-4.0`, `CC-BY-NC-4.0`, `public-domain`, `AAAS-exclusive` (subscription), `unknown` |
| `redistribute_data` | `true` only for an open licence: allows publishing bundles and inputs |
| `numeric_values_ok` | **your** decision: may the numeric values alone be published? Default `false` until you decide |
| `attribution` | the sentence to publish with the values |

What the tools do with it:

- `pkt-models export-public` writes numeric columns only (no protocol or notes text, no files) plus `DATA_LICENSE.md`, and
  **refuses** without a record, or when both `redistribute_data` and `numeric_values_ok` are false.
- `pkt-models register --public` needs `redistribute_data = true`, because a bundle embeds the input series. The default
  `private` registration records the licence on the run card; `pkt-models verify` fails a `public` card whose licence does
  not allow it.
- A public run also needs, or `register --public` refuses it:
  - a DOI and an `attribution` sentence in the licence record. They go on the run card and into `DATA_LICENSE.md` beside the
    bundle, with the link to the licence, the origin of the values and what was changed (fold change, minutes);
  - records that the kit read from the ChronosPTM API itself, not from a file and not emulated;
  - a bundle without paths to a home folder (next section);
  - the same for the study of a measured drive, if the run uses one;
  - a network that allows it. Publishing is refused if the network's manifest does not state `non_commercial` and
    `no_redistribution`. A `no_redistribution` network is published only when it is stored by reference (the bundle holds its
    manifest, hashes and build command) and no edge table or edge list is left in the bundle; no licence-record key changes
    that. A `non_commercial` one needs `accepts_non_commercial_network = true` in the study's licence record: the owner's
    decision. KinOpt and TFOpt results in the bundle count as edges. The fitted model's own wiring is in every bundle and is not counted as the network's edges.
- `private/` and `*.pdf`, `*.xlsx` are gitignored. Papers, supplements and the working digitized files stay local.

## Public runs: work in a neutral folder

A bundle records the folders of the project, the config and the installed package, and the path of the Python that ran the fit. They cannot be removed later, because every
file of a bundle is hashed. So make a public run in a clone that is not under your home folder, with its own environment, and
build the project there as well:

```bash
sudo install -d -o "$USER" /srv/pkt
git clone https://github.com/bibymaths/phoskintime-models /srv/pkt/phoskintime-models
cd /srv/pkt/phoskintime-models && uv sync --locked --extra dev
```

## The Vujanac record

Vujanac et al. 2026 (Science Signaling): the PDF carries "exclusive licensee AAAS" and no Creative Commons licence, so
the record says `AAAS-exclusive`, `redistribute_data=false`, `numeric_values_ok=false`. Basis for flipping
`numeric_values_ok`: measured values are facts and a table of your own digitized values is commonly shared with
attribution, but that is a position, not a guarantee (EU database rights, selection and arrangement of a dataset,
and the supplementary files being AAAS-licensed files). Safest: ask the corresponding author and AAAS permissions,
then record the answer in the file.

A subscription journal's open-access policy for another title (for example *Science Advances*, CC BY or CC BY-NC) does
not apply to *Science Signaling* articles.
