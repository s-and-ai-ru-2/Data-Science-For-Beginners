# Applied Lab R39-T033: Fictional Cloud Risk Rubric & Approach Comparison

## Lesson Connection

This minimal local example extends [Introduction to Data Science in the Cloud](../../README.md) by tying three fictional scenarios to its sections (*Real-time social media sentiment analysis*, *Why Choose the Cloud for Data Science*, and *Scientific papers analysis*):

- **Scenario evidence (`asset`, `threat`, `control`, `residual_risk`)**: Encodes each scenario in a fixed schema so required security context is explicit rather than implicit prose.
- **Control rationale & automated rubric limits**: Verifies structural completeness (missing `asset` -> `FAIL`) and keyword/domain relevance between `threat` and `control` (unrelated control -> `REVIEW`). **Human review still judges explanation quality**; the automated checker only verifies the structural rubric.
- **Comparison of two approaches**: Compares `evaluate_scenario_direct` against an independent `EXPECTED_STATUS_TABLE` lookup (`evaluate_scenario_table`) over identical scenario inputs.

## Scope & Simulation / Mock Labeling

- **Fictional / simulated scenarios**: All three scenarios (`fictional_sentiment_stream_event_hub`, `unencrypted_cosmos_storage_backup`, `fictional_paper_corpus_cosmos_store`) are synthetic in-memory fixtures.
- **Where simplifications stop**: No Azure, AWS, GCP, Event Hub, Cosmos DB, or network/IAM services are contacted, and no claims are made about real cloud provider security posture, latency, or hardware.

## Prerequisites

- Python 3 standard library (`argparse`, `dataclasses`, `unittest`)
- Local checkout of this repository

## Fixture & Exact Invocation

Run all three fictional scenarios and compare both evaluators:

```bash
python3 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t033/example.py
```

Expected output:

```text
scenario_1_complete: direct=PASS table=PASS agree=True
scenario_2_missing_asset: direct=FAIL table=FAIL agree=True
scenario_3_unrelated_control: direct=REVIEW table=REVIEW agree=True
```

Run the automated checks:

```bash
python3 -m unittest discover -s 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t033 -p "test_*.py"
```
