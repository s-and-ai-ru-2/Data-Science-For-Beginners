# R39-T049: configuration experiment

12 FICTIONAL labelled cases (see inputs.txt). Metric: correct verdicts / total;
false flags = expected PASS but got FLAG; missed flags = expected FLAG but got PASS.

| config | correct/total | false flags | missed flags |
| --- | --- | --- | --- |
| strict | 8/12 | 4 | 0 |
| normalized | 11/12 | 1 | 0 |
| lenient | 9/12 | 1 | 2 |

Trade-off: strict never misses a flag but wrongly flags 4 harmless wordings; lenient accepts most wordings but misses 2 negated controls; normalized scores best on these toy cases only because its synonym list was written for them.

Details: strict false-flags C04-C07 (capitalisation and wording variants). normalized
false-flags only C07 'SHA-256 checksum' (not in its synonym list). lenient false-flags
C06 'Hash check' and misses the negated controls C08 'no backup' and C11 'without encryption'.

These are toy cases. The numbers say nothing about real-world accuracy, hardware, cloud
services or model performance.
