# Mechanism

`mechanism.toml` is your hypothesis about how the parts react. Every model has mRNA, protein and modified protein, made and
degraded; the families differ in how several sites on one protein are modified.

## The four families

| family | biology | choose it when |
|---|---|---|
| `distributive` | each site is modified alone; no doubly modified form | few sites, no reason to think they interact. The default |
| `sequential` | sites are modified in a fixed order | the order is known, for example from a processive kinase |
| `combinatorial` | every combination of sites exists | sites are independent and co-occur; the number of forms doubles with each site |
| `saturation` | the kinase works at a limited speed | substrate is abundant compared with the kinase |

```python
import shutil
from pathlib import Path
import tomlkit
from phoskintime import study
from phoskintime.networkmodel.run import api

for family, file in api.presets().items():
    folder = Path(shutil.copytree("studies/inhibits_KINA", f"scratch/{family}"))
    shutil.copy(file, folder / "mechanism.toml")
    config = tomlkit.parse((folder / "config.toml").read_text())
    config["networkmodel"].setdefault("models", tomlkit.table())["default_model"] = family
    (folder / "config.toml").write_text(tomlkit.dumps(config))
    print(family, study.check(folder)["ok"])
```

The mechanism file and `default_model` in `config.toml` must name the same family; the check refuses a mismatch.

The number of parameters grows with the family. If two families fit equally well, the data do not tell you which is
true; report both.

## Crosstalk between sites

A `[[crosstalk]]` rule lets one site depend on another. In
[`primed_site.toml`](https://github.com/bibymaths/phoskintime-models/blob/main/examples/guide/mechanisms/primed_site.toml), S20 of GENEA can be
phosphorylated only after Y10, and Y10 is protected while S20 is phosphorylated:

```toml
[[crosstalk]]
site = "S_20"
move = "modify"
requires = { Y_10 = "modified" }
rate = "{k_prime} * {S} * {from}"

[[crosstalk]]
site = "Y_10"
move = "demodify"
forbid = { S_20 = "modified" }
```

```python
folder = Path(shutil.copytree("studies/inhibits_KINA", "scratch/primed"))
shutil.copy("mechanisms/primed_site.toml", folder / "mechanism.toml")
print("primed:", study.check(folder)["ok"])
```

Bulk phosphoproteomics measures each site on its own. It does not see whether two sites sit on the same molecule, so it is weak evidence
for crosstalk. The starting state needs a choice too: `initial = "chain"` puts S20's phosphate only on molecules that carry Y10. A mutant of the first site is a far better test.

## Other modifications

Any modification with discrete states can be described: acetylation, or a methylation chain with several states per site. PhosKinTime ships
an acetylation example:

```python
from phoskintime.config_loader import shipped_file

example = Path(shipped_file("priors_likelihood.toml")).parent / "models" / "examples" / "acetylation_mm.toml"
print(api.check_mechanism(example).ok)
```

ptmweave supplies kinase edges for phosphosites. For other modifications you write the enzyme–site edges yourself. Phosphatase edges
in a network are listed but not used: dephosphorylation is one constant rate per protein.

More: [mechanism files](https://bibymaths.github.io/phoskintime/Documentation/mechanisms.html), including the
[methylation chain](https://github.com/bibymaths/phoskintime/blob/v0.7.2/models/examples/methylation_chain.toml).

## A known kinase activity

If the kinase was not measured, or you trust another source more, give its activity as a function of time:

```toml
[[inputs]]
id = "kinase_drive"
kind = "expr"
value = "1 + 2 * exp(-0.1 * t)"
grid = [0, 5, 10, 30, 60]
source = "user"
```

This replaces the drive of **all** kinases, in every condition. It is an assumption, not data, and the results depend on it. The
run card says so.

## Your own rate law

Edit the `rate` of a reaction and declare any new parameter with its unit, bounds and prior. Then let PhosKinTime read it back to
you as equations before you fit:

```python
print(api.explain_mechanism("studies/inhibits_KINA/mechanism.toml")[:600])
```

[Write your own mechanism](https://bibymaths.github.io/phoskintime/Learn/build_model.html#write-your-own-mechanism) explains what a rate may use.
