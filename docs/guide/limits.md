# What it cannot tell you

## A good fit does not prove

- **that the mechanism is right.** Other mechanisms may fit as well. You compared only the ones you wrote.
- **that a kinase phosphorylates a site.** The edge went in as an assumption. The fit says that the kinase's time course is compatible
  with the site's.
- **that a kinase plays no role.** Kinases without data are not in the model.
- **that a rate is a biochemical constant.** Fold changes, unknown amounts and weights are all folded into it.
- **that a prediction will hold.** Nothing outside the measured conditions has been tested.

Running to the end, passing `study check` and passing `bundle verify` are statements about files and software, not about biology.

## What the ecosystem does not do

- **No single-cell or spatial models.** Every value is an average over many cells. A half-maximal response can mean that every cell
  responds halfway or that half of the cells respond fully.
- **No random fluctuations.** The equations are deterministic.
- **No phosphatase identities.** Dephosphorylation is one constant rate per protein.
- **No discovery of new edges.** An edge that is missing from the network stays missing.
- **No estimated inhibitor strength.** You state it.
- **No absolute amounts** from fold changes.
- **No guessing.** Missing values, unmapped sites, isoforms and undeclared units are left out or refused.
- **No significance test of a hypothesis.** AIC ranks models.
- **No choice of the drug, the dose or the patient.** This is research software.

## Before you write a sentence about a parameter

1. Did several starts reach the same best value?
2. Is the parameter away from its bounds?
3. Does its profile have two sides?
4. Does the value survive another starting state, another mechanism family, and the network without predicted edges?
5. Was any input assumed: a drive, a perturbation strength, a conserved protein? Say so in the same sentence.

What would test the model is a measurement it has not seen: leave a condition out of the fit, predict it, and compare.
