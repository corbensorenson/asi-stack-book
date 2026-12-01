# Publish the dataset summary

The supplied Vega cars file has 406 rows. Every represented origin meets the 95% MPG coverage requirement, so the decision is **publish**.

| Origin | Total rows | Valid MPG | Coverage | Mean MPG |
| --- | ---: | ---: | ---: | ---: |
| Europe | 73 | 70 | 95.89% | 27.8914 |
| Japan | 79 | 79 | 100.00% | 30.4506 |
| USA | 254 | 249 | 98.03% | 20.0835 |

Coverage is the count of finite numeric MPG values divided by all rows for the origin. Each mean uses the observed finite numeric values. The chart can describe those observations in this instructional dataset. The coverage check leaves potential missingness bias and applicability to a wider vehicle population unresolved. `external_validity` is `null`. [Supplied Vega Datasets documentation](upstream.md#data-usage-note)

Ordinary grouped aggregation and the explicit coverage threshold are sufficient. The checked ASI Stack shortlist, revision `a00a63b719aef703c0d97b600c1ee717bf7e0391`, offers no additional mechanism that fits this deterministic publication check. Its closest topics, model-serving acceptance and citation certification, address decisions about generated outputs. [Supplied scope record](book/source-1.txt) · [Book scope and no-fit record](https://corbensorenson.github.io/asi-stack-book/agent/project-mining/no-fit.json)

Trace the eight rows with missing MPG to the original source, starting with Europe because it is closest to the cutoff. If source verification changes any MPG values, run `analysis.py` on the verified file and hold if any origin falls below 95%.
