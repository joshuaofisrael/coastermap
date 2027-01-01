"""Legal-gate feature flags for Coaster Map. Reversible holds only — no destructive deletion."""

# RCDB TOU (https://rcdb.com/tou.htm): constructing other databases/websites/apps needs prior written permission.
# No written commercial rights found in-repo → hold RCDB-derived published outputs.
LEGAL_HOLD_RCDB = True

# Nonessential analytics must not load before consent (Consent Mode v2 denied defaults).
REQUIRE_ANALYTICS_CONSENT = True

GA4_MEASUREMENT_ID = "G-CWQBJQ6YZY"
CF_BEACON_TOKEN = "eac63f2b5dbc4539a2d95249baab6472"
