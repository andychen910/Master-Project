#!/usr/bin/env python3
"""Create a concise English classroom presentation from saved model outputs."""

from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(parents=True, exist_ok=True)
MONTHLY = pd.read_csv(OUT / "monthly_model_coefficients.csv")
SUMMARY = pd.read_csv(OUT / "monthly_model_summary.csv")
PANEL = pd.read_csv(OUT / "panel_model_coefficients.csv")
PANEL_SUM = pd.read_csv(OUT / "panel_model_summary.csv")
SLOPES = pd.read_csv(OUT / "state_rate_slopes.csv")

NAVY = RGBColor(25, 48, 75)
BLUE = RGBColor(44, 111, 150)
TEAL = RGBColor(44, 145, 140)
INK = RGBColor(38, 49, 61)
MUTED = RGBColor(100, 113, 125)
LIGHT = RGBColor(239, 245, 248)
WHITE = RGBColor(255, 255, 255)


def add_text(slide, x, y, w, h, text, size=18, color=INK, bold=False, font="Aptos"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(.03)
    tf.margin_right = Inches(.03)
    tf.margin_top = Inches(.02)
    tf.margin_bottom = Inches(.02)
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return box


def add_bullets(slide, items, x=.75, y=1.45, w=11.8, h=5.3, size=21):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(.05)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Aptos"
        p.font.size = Pt(size)
        p.font.color.rgb = INK
        p.space_after = Pt(14)
        p.text = "•  " + item
    return box


def base_slide(prs, title, kicker=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.33), Inches(.13))
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
    if kicker:
        add_text(slide, .72, .42, 11.8, .28, kicker.upper(), 10, TEAL, True)
    add_text(slide, .72, .72, 12, .6, title, 28, NAVY, True)
    add_text(slide, .72, 7.15, 11.8, .2, "Master’s Project  |  Preliminary association estimates  |  December 2026", 9, MUTED)
    return slide


def add_image(slide, path, x, y, w=None, h=None):
    kwargs = {"left": Inches(x), "top": Inches(y)}
    if w: kwargs["width"] = Inches(w)
    if h: kwargs["height"] = Inches(h)
    slide.shapes.add_picture(str(path), **kwargs)


def fmt(value, digits=3):
    return f"{value:.{digits}f}"


def main():
    raise RuntimeError("Legacy presentation is withdrawn: use create_research_presentation.py after research_questions.py")
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
    add_text(s, .9, 1.1, 11.5, .35, "MASTER’S PROJECT  |  CLASS PRESENTATION", 12, RGBColor(118, 214, 202), True)
    add_text(s, .9, 1.85, 11.7, 1.65, "Interest Rates and\nU.S. House-Price Growth", 36, WHITE, True)
    add_text(s, .92, 4.0, 10.8, .65, "National monthly dynamics and differences across seven states", 21, RGBColor(219, 231, 238))
    add_text(s, .92, 6.52, 10.8, .35, "Andy Chen  |  December 2026", 13, RGBColor(219, 231, 238))

    s = base_slide(prs, "Research question and design", "01  |  question")
    add_bullets(s, [
        "How are interest-rate changes associated with later house-price growth?",
        "Does the monthly response vary with the lag window?",
        "Do quarterly responses differ across Arizona, California, Florida, Illinois, New York, Ohio, and Texas?",
        "The study estimates dynamic associations; it does not identify causal rate shocks.",
    ], size=20)

    s = base_slide(prs, "Data and analysis sample", "02  |  data")
    cards = [
        ("MONTHLY NATIONAL", "FRED-MD + Case-Shiller\n1987-01 to 2026-01\n469 monthly observations before model-specific lags"),
        ("QUARTERLY STATES", "FRED-QD + FHFA state HPI\n7 states, 1987 Q1 onward\n1,064 usable state-quarter observations"),
        ("OUTCOMES", "National: 12-month log HPI growth\nRobustness: 1-month log growth\nPanel: quarterly state HPI log growth"),
    ]
    for i, (head, body) in enumerate(cards):
        x = .75 + i * 4.18
        shape = s.shapes.add_shape(1, Inches(x), Inches(1.7), Inches(3.75), Inches(3.2))
        shape.fill.solid(); shape.fill.fore_color.rgb = LIGHT; shape.line.color.rgb = LIGHT
        add_text(s, x+.25, 1.98, 3.25, .4, head, 13, TEAL, True)
        add_text(s, x+.25, 2.55, 3.2, 1.8, body, 18, INK)
    add_text(s, .85, 5.35, 11.8, .8, "The effective estimation sample begins in 1988 because year-over-year growth, lagged outcomes, and controls require prior observations.", 15, MUTED)

    s = base_slide(prs, "Monthly results: no clear baseline funds-rate association", "03  |  monthly baseline")
    base = MONTHLY[(MONTHLY.model == "monthly_baseline") & (MONTHLY.term == "fedfunds_change")].iloc[0]
    g = MONTHLY[(MONTHLY.model == "monthly_gs10_robustness") & (MONTHLY.term == "gs10_change")].iloc[0]
    add_text(s, .9, 1.55, 5.1, .55, "Federal funds rate change", 19, NAVY, True)
    add_text(s, .9, 2.25, 4.9, 1.0, f"β = {fmt(base.coefficient)}\n95% CI [{fmt(base.ci_95_low)}, {fmt(base.ci_95_high)}], p = {base.p_value:.3f}", 18, INK)
    add_text(s, .9, 3.75, 5.1, .55, "10-year Treasury yield change", 19, NAVY, True)
    add_text(s, .9, 4.45, 4.9, 1.0, f"β = {fmt(g.coefficient)}\n95% CI [{fmt(g.ci_95_low)}, {fmt(g.ci_95_high)}], p = {g.p_value:.3f}", 18, INK)
    add_text(s, 6.6, 1.65, 5.8, 3.9, "Both models use 454 observations and include inflation, unemployment changes, employment growth, and lagged HPI growth.\n\nThe baseline federal funds coefficient is close to zero and imprecise. The alternative Treasury-yield specification is positive in this model, so the rate measure matters.", 19, INK)
    add_text(s, .9, 6.2, 11.5, .4, "Newey-West HAC standard errors with 12 monthly lags.", 12, MUTED)

    s = base_slide(prs, "Distributed lags: cumulative estimates remain uncertain", "04  |  timing")
    add_image(s, OUT / "monthly_distributed_lags.png", .65, 1.35, 7.45, 4.9)
    lagtab = SUMMARY[SUMMARY.model.str.startswith("distributed_lag_")]
    lines = ["Lag window     Cumulative β      95% CI"]
    for _, row in lagtab.iterrows():
        lines.append(f"{int(row.lag_window_months):>2} months       {row.cumulative_rate_change_coefficient:>7.3f}       [{row.cumulative_ci_95_low:.2f}, {row.cumulative_ci_95_high:.2f}]")
    add_text(s, 8.35, 1.7, 4.35, 2.6, "\n".join(lines), 15, INK, font="Aptos Mono")
    add_text(s, 8.35, 4.55, 4.2, 1.25, "All cumulative 95% intervals include zero. The data do not establish a stable response timing across the tested windows.", 17, NAVY, True)

    s = base_slide(prs, "COVID split and alternative outcomes", "05  |  robustness")
    covid = MONTHLY[(MONTHLY.model == "monthly_covid_interaction") & (MONTHLY.term == "fedfunds_change:post_covid")].iloc[0]
    mom = MONTHLY[(MONTHLY.model == "monthly_mom_robustness") & (MONTHLY.term == "fedfunds_change")].iloc[0]
    add_bullets(s, [
        f"The funds-rate × post-March-2020 interaction is {fmt(covid.coefficient)} (95% CI [{fmt(covid.ci_95_low)}, {fmt(covid.ci_95_high)}], p = {covid.p_value:.3f}).",
        f"Using month-over-month HPI growth instead, the funds-rate coefficient is {fmt(mom.coefficient)} (p = {mom.p_value:.3f}).",
        "Treat the COVID interaction as exploratory. The result is specification-dependent and does not establish a causal change.",
        "Residual tests flag heteroskedasticity and serial correlation; HAC inference is used, and diagnostics remain part of interpretation.",
    ], size=18)

    s = base_slide(prs, "State panel: slopes are similar in direction", "06  |  state heterogeneity")
    add_image(s, OUT / "state_rate_slopes.png", .8, 1.45, 6.0, 4.6)
    pmeta = PANEL_SUM[PANEL_SUM.model == "state_panel_quarter_fe_interactions"].iloc[0]
    add_text(s, 7.25, 1.75, 5.2, 3.6, f"Quarter fixed effects absorb shocks common to all states.\n\nUsable sample: {int(pmeta.nobs):,} state-quarters, 1988 Q1–2025 Q4.\n\nEstimated funds-rate slopes are negative in all seven states and close in magnitude. The figure shows point estimates only.", 18, INK)
    add_text(s, .9, 6.15, 11.7, .5, "Only seven state clusters are available. Cluster-robust p-values and uncertainty are fragile; do not treat small p-values as definitive evidence of state differences.", 13, MUTED)

    s = base_slide(prs, "Interpretation and limitations", "07  |  what the evidence supports")
    add_bullets(s, [
        "The baseline monthly federal funds specification does not show a precise association with national year-over-year HPI growth.",
        "The estimated timing pattern is not robust across lag windows; cumulative intervals include zero.",
        "The alternative Treasury-yield and COVID-interaction results suggest sensitivity to specification, not a single settled effect.",
        "State results are descriptive because common rate changes and seven-cluster inference limit precision.",
        "These observational regressions do not isolate exogenous monetary-policy shocks; interpret all estimates as associations.",
    ], size=18)

    s = base_slide(prs, "Takeaway", "08  |  conclusion")
    add_text(s, .9, 1.65, 11.4, 1.35, "So far, the evidence does not support a stable, precisely estimated rate-to-house-price response in these specifications.", 27, NAVY, True)
    add_text(s, .95, 3.4, 10.9, 1.8, "The data pipeline and core models are reproducible. The next research step is to refine the model choices with committee feedback, report the sensitivity transparently, and avoid causal language without an identification strategy.", 21, INK)
    add_text(s, .95, 6.15, 10.9, .45, "Questions", 22, TEAL, True)

    path = OUT / "master_project_class_presentation.pptx"
    prs.save(path)
    print(path)


if __name__ == "__main__":
    main()
