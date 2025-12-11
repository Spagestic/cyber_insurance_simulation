
"""
Configuration file for Cyber Insurance Concentration Risk Simulation
ROOT Strategy: Cloud Provider Concentration Limits
Author: [Your Name]
Date: January 2026
"""

import numpy as np

# ============================================================================
# SIMULATION PARAMETERS
# ============================================================================

# Monte Carlo settings
RANDOM_SEED = 42  # For reproducibility
N_ITERATIONS = 10000  # Number of Monte Carlo runs
N_INSUREDS = 1000  # Portfolio size

# Capital settings
CAPITAL_RATIO = 0.20  # Capital as % of annual premium (20% is industry standard)

# ============================================================================
# CLOUD PROVIDER MARKET SHARES (2024-2025 Data)
# Source: Canalys Q1-Q4 2024, Q1 2025
# ============================================================================

CLOUD_PROVIDERS = ['AWS', 'Azure', 'GCP', 'Multi-Cloud', 'Other']

# Base market shares (used for portfolio construction)
CLOUD_MARKET_SHARE = {
    'AWS': 0.32,
    'Azure': 0.23,
    'GCP': 0.10,
    'Multi-Cloud': 0.25,  # Enterprises using multiple providers
    'Other': 0.10
}

# For multi-cloud insureds, primary provider distribution
MULTI_CLOUD_PRIMARY = {
    'AWS': 0.40,
    'Azure': 0.35,
    'GCP': 0.15,
    'Other': 0.10
}

# ============================================================================
# INDUSTRY SECTOR DISTRIBUTION
# Source: NAIC Cyber Insurance Supplement 2024
# ============================================================================

SECTORS = ['Technology', 'Financial Services', 'Healthcare', 
           'Manufacturing', 'Professional Services', 'Other']

SECTOR_DISTRIBUTION = {
    'Technology': 0.30,
    'Financial Services': 0.25,
    'Healthcare': 0.15,
    'Manufacturing': 0.15,
    'Professional Services': 0.10,
    'Other': 0.05
}

# Sector-specific cloud provider preferences
SECTOR_CLOUD_PREFERENCE = {
    'Technology': {'AWS': 0.45, 'Azure': 0.20, 'GCP': 0.15, 'Multi-Cloud': 0.15, 'Other': 0.05},
    'Financial Services': {'AWS': 0.25, 'Azure': 0.35, 'GCP': 0.05, 'Multi-Cloud': 0.30, 'Other': 0.05},
    'Healthcare': {'AWS': 0.30, 'Azure': 0.40, 'GCP': 0.05, 'Multi-Cloud': 0.20, 'Other': 0.05},
    'Manufacturing': {'AWS': 0.30, 'Azure': 0.25, 'GCP': 0.08, 'Multi-Cloud': 0.30, 'Other': 0.07},
    'Professional Services': {'AWS': 0.35, 'Azure': 0.30, 'GCP': 0.10, 'Multi-Cloud': 0.20, 'Other': 0.05},
    'Other': {'AWS': 0.32, 'Azure': 0.23, 'GCP': 0.10, 'Multi-Cloud': 0.25, 'Other': 0.10}
}

# ============================================================================
# RANSOMWARE PARAMETERS
# Source: FBI IC3 2024, Coalition 2025 Cyber Claims Report
# ============================================================================

# Base annual ransomware probability (per insured)
BASE_RANSOMWARE_FREQ = 0.048  # 4.8% annually (FBI IC3 2024 adjusted for market size)

# Security maturity impact on frequency (multiplier)
SECURITY_MULTIPLIERS = {
    'low': 2.0,      # Score 1-3: 2x more likely
    'medium': 1.0,   # Score 4-7: baseline
    'high': 0.5      # Score 8-10: 50% less likely
}

# Ransomware loss distribution parameters (Lognormal)
# Source: Coalition 2025 data - average ransomware claim ~$350K, high variance
RANSOMWARE_LOSS_PARAMS = {
    'mean_log': 12.5,  # ln($350K) approximately
    'std_log': 1.8     # High variance for fat tail
}

# ============================================================================
# DIGITAL HURRICANE PARAMETERS
# Calibrated to AWS October 20, 2025 Outage
# Source: CyberCube, Insurance Times, Insurance Journal
# ============================================================================

# Digital Hurricane probability (1-in-X year event)
DIGITAL_HURRICANE_ANNUAL_PROB = 0.02  # 2% = 1-in-50 year event (conservative)

# Duration that triggers business interruption claims
DIGITAL_HURRICANE_DURATION_HOURS = 15.5  # AWS outage was 15-16 hours

# Business interruption waiting period (typical cyber policy)
BI_WAITING_PERIOD_HOURS = 10  # 8-12 hours typical; use 10 as midpoint

# Business interruption calculation parameters
BI_OPERATING_MARGIN = 0.20  # 20% EBITDA margin assumption
BI_RECOVERY_COST_MIN = 50000  # Minimum recovery cost
BI_RECOVERY_COST_MAX = 500000  # Maximum recovery cost (scales with revenue)

# AWS October 2025 empirical loss range (for validation)
AWS_OUTAGE_LOSS_RANGE = (38e6, 581e6)  # $38M - $581M
AWS_OUTAGE_MIDPOINT = 310e6  # $310M midpoint

# ============================================================================
# PORTFOLIO CONSTRUCTION PARAMETERS
# ============================================================================

# Company revenue distribution (Lognormal - reflects reality of SME+Enterprise mix)
REVENUE_PARAMS = {
    'median': 50e6,    # $50M median revenue
    'mean': 150e6,     # $150M mean (skewed by large enterprises)
    'min': 5e6,        # $5M minimum
    'max': 10e9        # $10B maximum
}

# Security maturity score distribution (Normal)
SECURITY_SCORE_PARAMS = {
    'mean': 6.0,   # Most companies have moderate controls
    'std': 2.0,    # Standard deviation
    'min': 1,      # Minimum score
    'max': 10      # Maximum score
}

# Premium rate (as % of revenue) - varies by security maturity
PREMIUM_BASE_RATE = 0.015  # 1.5% of revenue base rate

# Premium adjustments for security maturity
PREMIUM_SECURITY_ADJUSTMENT = {
    'low': 1.3,    # 30% higher premium for poor security
    'medium': 1.0, # Baseline
    'high': 0.8    # 20% discount for strong security
}

# Policy limit (as multiple of revenue)
POLICY_LIMIT_MULTIPLIER = 0.05  # Limit = 5% of revenue (typical)

# ============================================================================
# CONCENTRATION CAP SCENARIOS
# ============================================================================

CONCENTRATION_CAPS = {
    'Baseline': None,  # No cap (current market state)
    '25% Cap': 0.25,
    '20% Cap': 0.20,
    '15% Cap': 0.15
}

# ============================================================================
# RISK METRICS PARAMETERS
# ============================================================================

VAR_CONFIDENCE_LEVEL = 0.995  # 99.5% (Solvency II standard)
CVAR_CONFIDENCE_LEVEL = 0.995  # Expected Shortfall at same level

# ============================================================================
# OUTPUT SETTINGS
# ============================================================================

OUTPUT_DIR = 'simulation_results/'
PORTFOLIO_FILE = 'synthetic_portfolio.csv'
RESULTS_FILE = 'simulation_results.csv'
FIGURES_DIR = 'figures/'

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_security_category(score):
    """Convert numeric security score to category"""
    if score <= 3:
        return 'low'
    elif score <= 7:
        return 'medium'
    else:
        return 'high'

def validate_config():
    """Validate that configuration parameters are sensible"""
    assert sum(CLOUD_MARKET_SHARE.values()) == 1.0, "Cloud market shares must sum to 1"
    assert sum(SECTOR_DISTRIBUTION.values()) == 1.0, "Sector distribution must sum to 1"
    assert 0 < DIGITAL_HURRICANE_ANNUAL_PROB < 1, "Hurricane probability must be between 0 and 1"
    assert BI_WAITING_PERIOD_HOURS < DIGITAL_HURRICANE_DURATION_HOURS, "Hurricane must exceed waiting period"
    print("✅ Configuration validated successfully")

if __name__ == "__main__":
    validate_config()
