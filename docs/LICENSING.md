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
- `private/` and `*.pdf`, `*.xlsx` are gitignored. Papers, supplements and the working digitized files stay local.

Vujanac et al. 2026 (Science Signaling): the PDF carries "exclusive licensee AAAS" and no Creative Commons licence, so
the record says `AAAS-exclusive`, `redistribute_data=false`, `numeric_values_ok=false`. Basis for flipping
`numeric_values_ok`: measured values are facts and a table of your own digitized values is commonly shared with
attribution, but that is a position, not a guarantee (EU database rights, selection and arrangement of a dataset,
and the supplementary files being AAAS-licensed files). Safest: ask the corresponding author and AAAS permissions,
then record the answer in the file.

A subscription journal's open-access policy for another title (for example *Science Advances*, CC BY or CC BY-NC) does
not apply to *Science Signaling* articles.
