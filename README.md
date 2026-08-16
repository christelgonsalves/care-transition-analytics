# Care Transition Efficiency & Placement Outcome Analytics

ML Internship Project — Unified Mentor
Healthcare Domain: Process efficiency analytics for the U.S. HHS Unaccompanied Alien Children (UAC) care pipeline.

## Overview
This project analyzes 3 years of real HHS data (Jan 2023 – Dec 2025) tracking how unaccompanied children move through a 3-stage pipeline: CBP custody → HHS care → Sponsor placement. Instead of just monitoring headcounts, it measures process efficiency, detects bottlenecks, and evaluates placement outcome stability.

## Key Findings
- Statistically confirmed structural breakdown in HHS discharge processing starting Feb–Mar 2025 (verified via changepoint detection, composite health index, and manual outlier analysis)
- Identified a "stagnant population" crisis — existing backlog stuck in the system rather than new backlog rapidly accumulating
- CBP-side processing remained stable and near legal norms throughout; HHS-side is where dysfunction concentrated

## Methodology
- Data cleaning & preprocessing (handling irregular reporting gaps, type conversion)
- Core KPIs: Transfer Efficiency Ratio, Discharge Effectiveness, Pipeline Throughput, Backlog Accumulation Rate, Outcome Stability Score
- Signature enhancements:
  - Little's Law implied dwell-time estimation
  - Statistical changepoint detection (`ruptures` library)
  - Composite Pipeline Health Index (0–100)

## Project Structure