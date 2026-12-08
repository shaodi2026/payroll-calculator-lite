# Changelog

All notable changes to this project are documented in this file.
The format follows Keep a Changelog, and versions follow Semantic Versioning.

## [0.1.0] - 2026-12-09

### Added

- Salary composition calculation: base salary, overtime, bonus,
  allowances, and other deductions, with an overtime helper using
  configurable 150% / 200% / 300% multipliers.
- China individual income tax measurement: monthly comprehensive-income
  withholding table with quick deductions, plus the annual cumulative
  table for reference. Measurement caliber is documented in
  `tax.py`; this is not a tax filing tool.
- Configurable social insurance and housing fund calculation with
  personal/employer rates and contribution base floors/ceilings
  (defaults are examples; local policy prevails).
- Payslip generation in plain text and Markdown.
- Monthly payroll summaries: overall and per department, with
  headcount, totals, and averages.
- Example demo (`examples/demo.py`) and a `unittest` suite including
  randomized cross-checks against independent brute-force
  implementations.
