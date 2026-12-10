# Analysis and class presentation

From the repository root, install the packages listed in
`2026 Fall/data_prep/requirements.txt` and run:

```sh
python3 "2026 Fall/data_prep/prepare_data.py"
python3 "2026 Fall/data_prep/prepare_monthly.py"
python3 "2026 Fall/analysis/run_analysis.py"
python3 "2026 Fall/analysis/create_presentation.py"
```

The analysis outputs include model-level and coefficient-level CSV files,
diagnostics, and figures. `output/master_project_class_presentation.pptx` is
the English classroom deck, and `output/pdf/master_project_class_presentation.pdf`
is its PDF export. `output/presentation_notes.md` contains a talk track and
likely question prompts.

Primary monthly results use national year-over-year HPI log growth and
Newey-West HAC standard errors. Distributed-lag models use 6, 12, 18, and 24
month windows. The state analysis reports both pooled state fixed-effects
specifications and a quarter-fixed-effects interaction model. State inference
is fragile because there are only seven clusters. All findings are
associational and specification-sensitive; do not interpret them as causal.

The quarterly FRED-QD vintage ends in 2025 Q4. The monthly HPI and FRED-MD
inputs end in January 2026, and some of the latest macro observations are
missing. Effective model sample sizes are reported in the generated outputs.
