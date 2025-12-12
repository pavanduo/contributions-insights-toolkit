#!/bin/bash

# Pavanduo's Complete Analysis Setup
# Using EXACT GitHub usernames and dates from staff_comparison.html
# ALL engineers analyzed for same 26W period

toolkit init duolingo/duolingo-android --period 26W \
  --user pavanduo:2025-06-09 \
  --user Bhumik:2025-05-13 \
  --user abhijit90-eng:2024-08-09 \
  --user Yunze-Li:2022-06-02 \
  --user LeonRa:2023-01-01 \
  --user maxtower:2025-06-09 \
  --user wbonnefond:2025-04-23 \
  --user lvkun:2023-01-01 \
  --user DavidDTA:2024-01-01 \
  --user ming-zhang:2023-01-01 \
  --pr-compare pavanduo,Bhumik,abhijit90-eng,Yunze-Li \
  --jira-compare pavanduo,Bhumik,abhijit90-eng \
  --ranking pavanduo,Bhumik,abhijit90-eng,Yunze-Li,LeonRa,maxtower,wbonnefond,lvkun,DavidDTA,ming-zhang \
  --jira-url https://duolingo.atlassian.net

# EXACT dates from staff_comparison.html (26W periods):
# ========================================================
# pavanduo         → Jun 09, 2025 - Dec 09, 2025
# Bhumik           → May 13, 2025 - Nov 11, 2025
# abhijit90-eng    → Aug 09, 2024 - Feb 07, 2025
# Yunze-Li         → Jun 02, 2022 - Dec 01, 2022
# LeonRa           → Jan 01, 2023 - Jun 30, 2023
# maxtower         → Jun 09, 2025 - Dec 09, 2025
# wbonnefond       → Apr 23, 2025 - Oct 22, 2025
# lvkun            → Jan 01, 2023 - Jun 30, 2023
# DavidDTA         → Jan 01, 2024 - Jun 30, 2024
# ming-zhang       → Jan 01, 2023 - Jun 30, 2023

