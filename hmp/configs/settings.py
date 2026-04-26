# ── DATASET CONFIGURATION ──────────────────────────────────────────────────
# Documents the tradeoff decision made on Day 4

DATASET_CONFIG = {

    'landsat': {
        'collection': 'LANDSAT/LC09/C02/T1_L2',
        'resolution_m': 30,
        'revisit_days': 16,
        'best_for': 'Detailed infrastructure-level heat mapping',
        'limitation': 'Less frequent — cloud cover can cause data gaps',
        'use_in_pipeline': 'Infrastructure overlay and hotspot identification'
    },

    'modis': {
        'collection': 'MODIS/061/MOD11A1',
        'resolution_m': 1000,
        'revisit_days': 1,
        'best_for': 'Daily temperature trend monitoring and heatwave detection',
        'limitation': 'Too coarse for road or substation-level analysis',
        'use_in_pipeline': 'Temporal trend analysis and anomaly flagging'
    },

    'pipeline_decision': (
        'Landsat 9 is used for infrastructure-level spatial analysis. '
        'MODIS is used for daily temporal monitoring. '
        'Both datasets are combined for full pipeline coverage.'
    )
}

# ── CITY BOUNDARIES ────────────────────────────────────────────────────────
CITY_BOUNDARIES = {
    'Lagos':         [3.1, 6.3, 3.7, 6.7],
    'Abuja':         [7.2, 8.8, 7.7, 9.3],
    'Kano':          [8.4, 11.9, 8.7, 12.2],
    'Port Harcourt': [6.9, 4.7, 7.1, 4.9],
}

# ── DATE RANGE ─────────────────────────────────────────────────────────────
DATE_RANGE = {
    'start': '2023-01-01',
    'end':   '2023-12-31',
}

# ── THRESHOLDS (from research report) ─────────────────────────────────────
THERMAL_THRESHOLDS = {
    'asphalt_risk_celsius':      50,
    'asphalt_failure_celsius':   60,
    'transformer_risk_celsius':  40,
    'wbgt_high_risk':            32,
    'wbgt_critical':             35,
}