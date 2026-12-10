#!/usr/bin/env python3
"""Create revised presentation from the research-question outputs."""
from pathlib import Path
import json
import pandas as pd
from pptx import Presentation
from pptx.util import Inches
from create_presentation import base_slide, add_text, add_bullets, add_image, NAVY, TEAL, WHITE, RGBColor
O=Path(__file__).resolve().parent/'output'
r=pd.read_csv(O/'robustness_comparison.csv').set_index('specification'); j=json.loads((O/'state_joint_test.json').read_text()); dg=json.loads((O/'research_diagnostics.json').read_text())
p=Presentation();p.slide_width=Inches(13.33);p.slide_height=Inches(7.5)
s=p.slides.add_slide(p.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=NAVY
add_text(s,.9,1.2,11,.4,'MASTER’S PROJECT | REVISED RESULTS',13,RGBColor(118,214,202),True)
add_text(s,.9,2,11,1.7,'Interest Rates and\nU.S. House-Price Growth',36,WHITE,True)
add_text(s,.9,4.25,11,.8,'Four research questions and preliminary conclusions',21,WHITE)
add_text(s,.9,6.5,10,.4,'Andy Chen | December 2026',13,WHITE)
s=base_slide(p,'Question 1: Is there a national association?','01 | national')
b=r.loc['baseline'];t=r.loc['treasury']
add_bullets(s,[f"Federal funds change: {b.estimate:.3f}; 95% interval [{b.ci_low:.3f}, {b.ci_high:.3f}].",f"10-year Treasury yield change: {t.estimate:.3f}; 95% interval [{t.ci_low:.3f}, {t.ci_high:.3f}].",f"Both use {int(b.n)} consecutive months, {b.start[:7]} to {b.end[:7]}; outcome is year-over-year national HPI growth.",'The federal funds estimate is imprecise. Results vary by rate measure; these are associations.'],size=20)
s=base_slide(p,'Question 2: When does the response appear?','02 | timing')
add_image(s,O/'common_sample_cumulative.png',.75,1.5,7.4,4.6)
add_text(s,8.45,1.7,4.1,3.8,'All four windows use 440 consecutive months. The confidence intervals for the total direct lag coefficients include zero.\n\nThere is no clearly established, stable response time. The graph sums direct coefficients; it is not a full dynamic multiplier.',18,NAVY)
s=base_slide(p,'Question 3: Do the seven states differ?','03 | states')
add_image(s,O/'state_relative_effects.png',.7,1.5,7.2,4.6)
add_text(s,8.15,1.6,4.5,4.5,f'Each point compares the state with Arizona. Quarter effects absorb the common national rate effect.\n\nJoint test: χ²({j["df"]}) = {j["chi2"]:.2f}, p = {j["p_value"]:.3f}.\n\nNo clear evidence of differences under this specification. Inference assumes a long time series and a common lag coefficient.',17,NAVY)
s=base_slide(p,'Question 4: Do results hold under alternatives?','04 | robustness')
add_bullets(s,[f"Pre-COVID funds-rate estimate: {r.loc['pre_covid','estimate']:.3f}, 95% interval [{r.loc['pre_covid','ci_low']:.3f}, {r.loc['pre_covid','ci_high']:.3f}].",f"From 2000: {r.loc['from_2000','estimate']:.3f}, 95% interval [{r.loc['from_2000','ci_low']:.3f}, {r.loc['from_2000','ci_high']:.3f}].",f"Monthly instead of annual HPI growth: {r.loc['monthly_growth','estimate']:.3f}, 95% interval [{r.loc['monthly_growth','ci_low']:.3f}, {r.loc['monthly_growth','ci_high']:.3f}].",'The estimates depend on rate measure and sample period. The evidence is not stable across all specifications.'],size=19)
s=base_slide(p,'Diagnostics and limitations','05 | interpretation')
add_bullets(s,[f"ADF test for annual HPI growth: p = {dg['adf']['hpi_log_growth_yoy']['p_value']:.3f}; the unit-root null is not rejected.",'The baseline residuals show strong serial correlation and heteroskedasticity; HAC uncertainty is reported.','Interest rates and house prices can respond to common factors. The models do not identify causal effects.','State comparison uses six relative equations and quarter-level HAC inference; results depend on its assumptions.'],size=19)
s=base_slide(p,'Four conclusions for discussion','06 | conclusion')
add_bullets(s,['National: the federal funds association is imprecise and differs from the Treasury-yield specification.','Timing: no stable response time is established across the four lag windows.','States: the relative-difference joint test does not show clear evidence of differences.','Robustness: estimates change across rate measures and periods. Stationarity and model choices require further review.'],size=19)
p.save(O/'master_project_class_presentation.pptx')
