# Pre-registration

!!! note "Version 4, dated 20 December 2026"
    Frozen with release 0.14.0 (tag `dyson-swarm-search-v0.14.0`) and archived on Zenodo
    ([10.5281/zenodo.25449910](https://doi.org/10.5281/zenodo.25449910)), before any DR4 light
    curve of a candidate was fetched. Replaces the second injection-recovery criterion, which failed on candidate A's control
    stars on 18 December 2026 (release 0.11.0), before any DR4 light curve of a candidate
    was fetched. Statistics, thresholds, control sample and decision rule for the
    candidates are unchanged. Version 3, dated 17 December 2026, revised two
    positive-control checks that failed with release 0.10.1. Version 2 was frozen on 2 December 2026 with
    release 0.7.1 (tag `dyson-swarm-search-v0.7.1`) and archived on Zenodo
    ([10.5281/zenodo.24754339](https://doi.org/10.5281/zenodo.24754339)); version 1 with
    release 0.4.0 the same day. The changes are listed at the end. Only a new dated version
    may change this document, and the analysis reports which version it followed.

**Version**: 4 · **Code**: release 0.14.0, the first implementing it · **Data**: Gaia DR4 epoch
photometry, AllWISE.

## Blinding

1. No DR4 light curve of a candidate (A to J) is fetched before this document is frozen.
2. DR4-specific adaptations (column names, quality flags of the epoch photometry product)
   are made and tested on control stars only, then the code is tagged again.
3. The candidates are scored once, with the frozen code, and the outcome is published
   whatever it is.

## Targets

The ten candidates of `candidates.py`, with the Gaia DR3 source ids of Suazo et al. 2024
(MNRAS 531, 695, Table 5) and Ren et al. 2026 (arXiv:2607.03619). Their DR4 source ids are
checked first; a merged or split source is reported and not scored. The candidates whose
infrared excess is confirmed or strongly suspected to come from a background source (B, C
and G after Ren et al. 2026; D and E after the JWST observations of Zackrisson et al.
2026, arXiv:2607.09460) are scored but kept out of the statistical conclusions: they serve
as variability references with a known infrared explanation.

## Light curves

- Transits flagged `rejected_by_photometry`, without a positive finite flux, or missing
  one of G, BP and RP are dropped.
- A light curve needs at least 10 transits; shorter ones are reported as not scored.

## Statistics

The five statistics of `variability.py`, unchanged:

| Statistic | Definition | Swarm-like direction |
|---|---|---|
| Normalised excess variance | Nandra et al. 1997 (ApJ 476, 70), G band | high |
| Dimming asymmetry | Bowley quartile skewness of the G flux | low (negative) |
| Dip fraction | fraction of G epochs fainter than the median by 3 robust sigmas | high |
| Dip colour slope | BP-over-RP dimming in magnitudes, fit through the origin | close to 1 |
| Periodicity power | highest Lomb-Scargle power up to 12 per day | low |

## Control sample

For each candidate, up to 1,000 stars drawn at random (`random_index`) among those that:

- pass the candidates' selection: parallax ≥ 1000/300 mas, parallax over error > 10,
  RUWE ≤ 1.4 (Suazo et al. 2024);
- match the candidate within ±0.5 mag in G, ±0.2 mag in BP−RP, ±20 % in number of G
  transits, ±5° in ecliptic latitude and ±1σ in corrected BP/RP flux excess factor
  (Riello et al. 2021, A&A 649, A3, Eq. 9 and 21);
- show no W3 or W4 excess above 3 robust sigmas, are point sources in AllWISE and have
  no artefact flag in a detected band.

A candidate with fewer than 500 control stars with light curves is reported but not
tested: below that, the smallest possible p-value, 1/(N + 1), cannot reach α/5 = 0.002.

## Decision rule

Implemented in `verdict.py`; the `control` command prints the verdict.

- **Per statistic**: empirical p-value (k + 1)/(N + 1) against the control sample, in the
  swarm-like direction (Davison & Hinkley 1997).
- **Variable**: at least one statistic with p ≤ α/5, α = 0.01 per candidate (Bonferroni
  over the five statistics). The same rule sets the injection efficiencies.
- **Grey dimming**: variable, and at the same time dimming asymmetry and dip fraction
  with p ≤ 0.05, periodicity power with p > 0.05 in the periodic direction (not more
  periodic than 95 % of controls) and a grey dip colour slope.
- **Grey colour slope**: the 95 % percentile-bootstrap interval of the slope (1,000
  resamples of the transits, fixed seed) contains 1, the value for opaque elements, and
  lies below 1.7, the value for interstellar dust (A_BP/A_RP = 1.002/0.589, Wang & Chen
  2019, ApJ 877, 116). No published threshold defines a grey band; the interval adapts it
  to the noise of each light curve.
- **Interpretation**: grey dimming is what a swarm would cause, but dust made of grains
  larger than about a micron also dims almost greyly (Bredall et al. 2020, MNRAS 496,
  3257). The verdict rules out small grains, like those reddening the dips of Boyajian's
  star (Boyajian et al. 2018, ApJL 853, L8), not dust as such.
- **Across candidates**: five viable candidates (A, F, H, I, J) are tested, so a single
  candidate passing by chance has probability at most 5 × 0.01 = 0.05; the paper quotes
  this figure.
- **Ranking** for follow-up: grey dimming first, then variable, each ordered by the
  smallest p-value.
- **Robustness**: the control sample is redrawn with every tolerance halved and doubled
  (`--tolerance-scale 0.5` and `2`). A verdict that changes at either scale is reported as
  not robust.

## Pass criteria of the validation steps

These are fixed before the corresponding data are looked at (research plan).

- **Positive controls** (DR3 variables, up to 100 per class): each of the four predicted
  orderings of `positive_controls.py` holds in at least 95 % of 1,000 bootstrap resamples
  of each class. The orderings compare class medians, except dip fraction, compared by
  class means (see the changes from version 2). Boyajian's star, if Gaia published its epoch photometry, must
  fail the grey test (chromatic dust dips, Boyajian et al. 2018). Its DR3 control sample has
  no epoch photometry, so only the colour test applies.
- **Negative controls**: each control star in turn is tested against the others; the
  fraction found variable must not exceed α plus three binomial standard deviations.
- **Injection and recovery**: `injection-recovery` checks both criteria on the seeds
  `--seed` and `--seed + 1`.
    1. At every grid point, the efficiencies from the two seeds differ by at most 0.05.
    2. The injection follows its model. At every grid point and for both seeds, the swarm
       is injected into a constant, noise-free light curve on the transit times of each
       control star. Across the control stars, the mean transmitted fraction must match
       e^−γ, and the mean sample variance (ddof = 1) of the transmitted fraction, divided
       by e^−2γ, must match e^(γ·min(a, 1)) − 1, where *a* is the element area over the
       disc area (capped at 1, as the injection model does). These are the Poisson
       moments of the transmission (1 − a)^N with N of mean γ/a. Each check passes when
       the measured mean differs from the expected value by at most 5 % of the expected
       value plus 4 standard errors of the mean across control stars. The tolerance is a
       design choice, calibrated on synthetic Gaia-like transit times only (fixed seeds
       20261220 and 20261221, 1,000 stars, about 42 transits in pairs 106.5 minutes
       apart): there, transits closer than a crossing time lower the variance by up to
       3.6 %, and the rare dips of the largest elements scatter within the standard
       error. This criterion checks that the injection code is right; it says nothing
       about how sensitive the statistics are.

A failed criterion stops the analysis until the method is revised, in a new dated version
of this document.

## Outcomes and upper limits

- For a candidate not found variable, a swarm (γ, element size) is excluded when the
  injection efficiency on its control stars is at least 0.95: such a swarm would have been
  missed with probability at most 5 %. Default orbit: 0.1 au around a 0.3 R☉, 0.3 M☉ star;
  the paper also gives 1 au.
- The efficiency map is reported as measured, cell by cell; it need not rise with the
  covering fraction. On candidate A's control stars it does not: elements of about a
  tenth of the disc (a = 0.1) are detected at γ = 0.03 and γ = 0.3 but hardly at
  γ ≈ 0.1. This blind zone is a limitation of the statistics, reported in the paper (see
  the changes from version 3).
- A grey-dimming candidate is announced as "a swarm or large dust grains", only as a
  target for independent photometry (TESS or ground-based) and mid-infrared spectroscopy,
  never as a detection.

## Changes from version 3

The change was made after the injection test on candidate A's control stars of
18 December 2026, run on release 0.11.0 (996 control light curves; 4 had fewer than
10 transits). It is post hoc. The paper reports the failed run, its result files
(`injection-recovery-20261218T171808735646Z.csv` and
`injection-recovery-criteria-20261218T171808737408Z.csv`) and this revision.

- **Result**: the seed criterion passed (largest difference 0.04). The criterion "the
  efficiency does not fall when the covering fraction increases" failed (largest fall
  0.69). With elements of a tenth of the disc (a = 0.1), the efficiency was 0.76 at
  γ = 0.03, 0.07 at γ = 0.1 and 0.96 at γ = 0.3. The other columns were close to
  monotonic.
- **Cause**: a real blind zone of the statistics, not a code error. At γ = 0.1 and
  a = 0.1, about one element is in front of the star on average. The median then sits on
  the dimmed level and the robust sigma grows, so the dip fraction and the dimming
  asymmetry lose their signal. The normalised excess variance (median 0.0098) stays
  just below the 99.8 % quantile of the uninjected controls (0.0105). At γ = 0.03,
  dips are rare enough to stand out from the median; at γ = 0.3, the excess variance
  detects them. Monotonicity assumed that more covering always means easier detection,
  which does not hold for statistics built on the median.
- **Statistic tried and dropped**: a "fade fraction" (fraction of epochs fainter than the
  90th percentile of the G flux by 3 reported flux errors) was tried on A's control
  stars and did not fix the fall (still 0.69). The DR4 per-transit G errors are about
  2.7 times smaller than the real scatter of these stars (median relative error 0.26 %,
  robust scatter 0.69 %), so quiet stars already have a fade fraction of about 0.5. The
  statistic was not adopted; the five statistics are unchanged.
- **Revision**: the monotonicity criterion is replaced by a direct check of the
  injection against the analytic moments of its model (criterion 2 above), and the blind
  zone is reported as a limitation of the upper limits. The normalised excess variance
  itself is not used for this check: on noise-free injections it is biased by up to
  +8 % for elements of a disc or more, because it divides by the sample mean.
- **Independence**: candidate A's control stars did not set the tolerance, but the new
  criterion was written after their result was known, so they are not an independent
  test of it. Candidates F, H, I and J are.

## Changes from version 2

Both changes were made after the positive controls of 17 December 2026 had been run on
release 0.10.1 (95 eclipsing binaries, 100 spotted rotators, 99 young stellar objects):
three orderings passed and two failed. They are post hoc: the two revised checks carry
less weight as a validation of the method than the three that passed as registered, and
the paper reports the failed run, its result file and this revision.

- **"Eclipses dim more epochs than spot modulation"** (failed, bootstrap support 0.098):
  the class medians of the dip fraction were both 0. With about 40 sparse transits, most
  eclipsing binaries are never caught in eclipse (57 % have no dip), so the median of a
  mostly-zero fraction cannot order the classes. The check now compares class means,
  which keep the dips the median discards (0.057 for eclipsing binaries, 0.010 for spotted
  rotators in the failed run). The dip fraction itself is unchanged.
- **"Young stellar objects are less periodic than spotted rotators"** (failed, bootstrap
  support 0.000): withdrawn. The highest Lomb-Scargle power measures how well a period
  stands out of the noise with a given sampling, not only how periodic the star is. The
  DR3 spotted rotators have low amplitudes and more transits (median about 65, against
  about 42), and the highest power of a periodogram rises when there are fewer points; the
  comparison between classes with such different sampling and amplitudes is therefore not
  a test of periodicity. The check against eclipsing binaries, with similar sampling, is
  kept and passed. This bias does not affect the candidates, whose control stars are
  matched in magnitude and number of transits.

## Changes from version 1

- **Targets**: candidates D and E join B, C and G outside the statistical conclusions.
  JWST/MIRI imaging and spectroscopy attribute their mid-infrared excess to background
  galaxies within about 1″ (Zackrisson et al. 2026, Project Hephaistos IV,
  arXiv:2607.09460). That paper appeared in July 2026, before version 1, but was missed;
  the [literature review](literature-review.md) found it.
- **Across candidates**: five viable candidates instead of seven, hence 0.05 instead of
  0.07.
- Nothing else changes: statistics, thresholds, control sample, decision rule and pass
  criteria are those of version 1. Since version 1, the code also follows the Gaia DR4
  data model (identifiers, AllWISE through DR3, epoch photometry structure), as Blinding
  item 2 provides.
