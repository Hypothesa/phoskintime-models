# Scaling out with Nextflow: a note for later

Nothing here is built. It says what running many studies would need, once ChronosPTM holds enough data.

**Unit of work: one study folder.** It holds every input of a fit and nothing else, its files are hashed into the run, and a run
writes one bundle. One folder in, one bundle out is what a workflow process needs. A sample sheet is a list of study folders;
several hypotheses on one data set are several folders.

**The steps**

| process | per | container | network access | cost |
|---|---|---|---|---|
| fetch | data set | kit | ChronosPTM | seconds |
| map, network | data set | ptmweave (+ ptmlink) | none, from a cache fixed once per campaign | minutes |
| KinOpt, TFOpt | study | one each | none | minutes to hours |
| check | study | phoskintime | none | seconds |
| fit | study | phoskintime | none | hours |
| profiles | parameter of a run | phoskintime | none | hours |
| compare, register | data set | kit | none | seconds |

**Containers.** One per tool, not one for all: KinOpt needs pandas 3 and TFOpt needs pandas below 3. Pin each by digest and record the
digest next to the run.

**Where the parallelism is.** Across studies first: they share nothing. Then across starts of one fit, which today are processes
on one machine (`cores`). Then across profiled parameters (`--indices`). A process must ask for as many CPUs as `cores` says.

**What is missing**

- starts spread over several machines and merged into one run; today a run does all its starts itself;
- a fit that resumes after a job is killed;
- a fixed `ptmweave` cache as an input with its own hash, so that every study of a campaign has the same database versions;
- exit codes that tell "bad input" (do not retry) from "killed" (retry);
- a rule for results that did not converge: they are kept and reported, not retried until something fits.

**What must not change.** Registration, licence decisions and anything public stay manual steps by the owner. Comparing thousands of
hypotheses needs a correction for how many were tried; ranking them all by AIC would find winners by chance.
