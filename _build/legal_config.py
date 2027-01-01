"""Legal-gate feature flags for Coaster Map (owner policy 1 Jan 2027)."""

# Public facts (stats, dates, names, locations, heights, speeds) stay with source credit.
# Do not withhold factual RCDB-sourced pages merely because the same facts appear on RCDB.
# Residual TOU risk for constructing a website from RCDB content remains for counsel; see LEGAL_GATE_REPORT.md.
LEGAL_HOLD_RCDB = False

# Nonessential analytics must not load before consent (Consent Mode v2 denied defaults).
REQUIRE_ANALYTICS_CONSENT = True

GA4_MEASUREMENT_ID = "G-CWQBJQ6YZY"
CF_BEACON_TOKEN = "eac63f2b5dbc4539a2d95249baab6472"
