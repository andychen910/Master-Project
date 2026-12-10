# Revised research-question analysis

From the repository root install the requirements and run:

    python3 "2026 Fall/data_prep/prepare_data.py"
    python3 "2026 Fall/data_prep/prepare_monthly.py"
    python3 "2026 Fall/analysis/research_questions.py"
    python3 "2026 Fall/analysis/create_research_presentation.py"

Export the resulting PPTX to PDF using LibreOffice or PowerPoint. The revised
presentation, speaking notes, common-sample lag results, robustness table,
relative state comparisons, joint test and diagnostics are in `output/`.
For monthly HAC estimation, each specification uses its longest contiguous
valid sample; the four lag windows use the same 24-lag eligible sample.
The state model differences each state against Arizona within each quarter,
with state intercepts and one common lagged HPI coefficient. The covariance
uses quarter-aggregated scores with a four-quarter Bartlett HAC bandwidth.
It is asymptotic in time, conditional on seven states and the model. It does
not identify the national rate main effect. See the notes for qualifications.

The older `run_analysis.py`, `create_presentation.py`, and their CSV/PNG model
outputs are historical and superseded. The original quarter fixed effects
model incorrectly displayed absolute state slopes, which are not identified.
Its scripts refuse to run as entry points. Use the revised outputs instead.
