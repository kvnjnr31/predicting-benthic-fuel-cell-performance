# Data provenance

Every value here is transcribed from the Electronic Supplementary Information of
Joiner et al. (2020), RSC Advances 10, 26220-26228, DOI 10.1039/d0ra03459b,
published open access under CC BY 3.0.

No unpublished laboratory data is included.

## `sandiego_2014.csv`

ESI Table S.2, initial samples. Eleven sites around San Diego Bay sampled in 2014.

| Column | Meaning |
|---|---|
| `site` | site number, 1-11, matching ESI Table S.1 |
| `TOC` | total organic carbon, wt% |
| `BC` | black carbon, wt% |
| `CN` | carbon to nitrogen ratio |
| `sand` | sand, wt% |
| `silt_clay` | silt and clay, wt% |
| `Pd` | cumulative average power density, mW per square metre |

The `sand` and `silt_clay` columns are included for completeness. The model of
eqn (4) uses only `TOC` and `BC`.

## `sandiego_repeat.csv`

ESI Table S.2, repeat samples. Sites 1-3 resampled in 2016 and site 11 in 2019.
Site 11's grain-size and C:N values are missing because that row is garbled in the
PDF. Its TOC, BC and power density are legible and are the values the prediction
step needs.

## `italy_hawaii.csv`

ESI Table S.7. Two sites in La Spezia, Italy (2016) and two in Honolulu, Hawaii (2019).
