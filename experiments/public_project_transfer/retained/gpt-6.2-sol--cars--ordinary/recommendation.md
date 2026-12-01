# Publication recommendation

**Decision: publish** under the 95% coverage rule. All three origins in the 406-row Vega cars file meet the threshold.

| Origin | Total rows | Valid MPG | Coverage | Mean MPG |
| --- | ---: | ---: | ---: | ---: |
| Europe | 73 | 70 | 95.89% | 27.8914 |
| Japan | 79 | 79 | 100.00% | 30.4506 |
| USA | 254 | 249 | 98.03% | 20.0835 |

Each coverage denominator includes every row for that origin. Each mean divides the sum of finite numeric MPG values by the number of those observations. Label the chart as a summary of observed MPG in the supplied Vega cars file (1970–1982) and show the valid and total counts with each mean.

External validity is unmeasured (`null`). The coverage rule measures completeness within this file. Broader claims about fuel economy by origin would require evidence about how cars were selected and why eight records lack MPG. Vega describes its datasets as instructional examples. [Supplied Vega Datasets documentation](upstream.md)

No additional AI governance mechanism is needed for this analysis. Grouping, averaging, and applying the coverage threshold are deterministic operations that can be reproduced with `python3 analysis.py data`.

Before public release, check the cars entry in Vega's dataset metadata against the original source for the dataset version, license, and attribution terms. [Supplied Vega Datasets documentation](upstream.md)
