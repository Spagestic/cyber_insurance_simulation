
"""
Synthetic Portfolio Generator for Cyber Insurance Concentration Study
Generates 1,000 insureds with realistic attributes
"""

import numpy as np
import pandas as pd
from config import *

np.random.seed(RANDOM_SEED)

class PortfolioGenerator:

    def __init__(self, n_insureds=N_INSUREDS):
        self.n_insureds = n_insureds
        self.portfolio = None

    def generate_portfolio(self, concentration_cap=None):
        """
        Generate synthetic portfolio with optional concentration cap

        Parameters:
        -----------
        concentration_cap : float or None
            Maximum % of portfolio premium allowed for any single cloud provider
            None = no cap (baseline scenario)

        Returns:
        --------
        pd.DataFrame : Portfolio with all insured attributes
        """

        print(f"\n🏗️  Generating portfolio with {self.n_insureds} insureds...")
        if concentration_cap:
            print(f"   Applying {concentration_cap*100:.0f}% cloud concentration cap")

        insureds = []
        cloud_exposure = {provider: 0.0 for provider in CLOUD_PROVIDERS}
        total_premium_so_far = 0.0
        rejected_count = 0

        # Generate insureds with concentration management
        attempts = 0
        max_attempts = self.n_insureds * 3  # Allow multiple attempts if rejecting

        while len(insureds) < self.n_insureds and attempts < max_attempts:
            attempts += 1

            # Generate single insured
            insured = self._generate_single_insured(len(insureds) + 1)

            # Check concentration cap if applicable
            if concentration_cap is not None and total_premium_so_far > 0:
                new_premium = insured['annual_premium']
                cloud_provider = insured['primary_cloud_provider']

                # Calculate what concentration would be if we accept this insured
                new_total = total_premium_so_far + new_premium
                new_provider_exposure = cloud_exposure[cloud_provider] + new_premium
                new_concentration = new_provider_exposure / new_total

                # Reject if exceeds cap
                if new_concentration > concentration_cap:
                    rejected_count += 1
                    continue

            # Accept insured
            insureds.append(insured)
            cloud_exposure[insured['primary_cloud_provider']] += insured['annual_premium']
            total_premium_so_far += insured['annual_premium']

        if len(insureds) < self.n_insureds:
            print(f"   ⚠️  Warning: Only generated {len(insureds)} insureds after {max_attempts} attempts")

        self.portfolio = pd.DataFrame(insureds)

        # Calculate final concentration metrics
        total_premium = self.portfolio['annual_premium'].sum()
        self.portfolio['premium_weight'] = self.portfolio['annual_premium'] / total_premium

        print(f"   ✅ Portfolio generated: {len(self.portfolio)} insureds")
        print(f"   📊 Total annual premium: ${total_premium/1e6:.2f}M")
        if concentration_cap:
            print(f"   🚫 Rejected insureds due to cap: {rejected_count}")

        return self.portfolio

    def _generate_single_insured(self, insured_id):
        """Generate attributes for a single insured"""

        # 1. Revenue (Lognormal distribution)
        revenue = self._draw_revenue()

        # 2. Industry sector
        sector = np.random.choice(SECTORS, p=list(SECTOR_DISTRIBUTION.values()))

        # 3. Security maturity score (Normal, clipped)
        security_score = np.clip(
            np.random.normal(SECURITY_SCORE_PARAMS['mean'], SECURITY_SCORE_PARAMS['std']),
            SECURITY_SCORE_PARAMS['min'],
            SECURITY_SCORE_PARAMS['max']
        )
        security_category = get_security_category(security_score)

        # 4. Cloud provider (sector-weighted)
        cloud_probs = SECTOR_CLOUD_PREFERENCE[sector]
        primary_cloud = np.random.choice(CLOUD_PROVIDERS, p=list(cloud_probs.values()))

        # Handle multi-cloud case
        if primary_cloud == 'Multi-Cloud':
            # Assign actual primary provider (70% of workload)
            primary_cloud_actual = np.random.choice(
                list(MULTI_CLOUD_PRIMARY.keys()),
                p=list(MULTI_CLOUD_PRIMARY.values())
            )
            is_multicloud = True
        else:
            primary_cloud_actual = primary_cloud
            is_multicloud = False

        # 5. Policy limit (function of revenue)
        policy_limit = revenue * POLICY_LIMIT_MULTIPLIER

        # 6. Annual premium (function of revenue, security, limit)
        premium = self._calculate_premium(revenue, security_category, policy_limit)

        return {
            'insured_id': insured_id,
            'revenue': revenue,
            'sector': sector,
            'security_score': round(security_score, 1),
            'security_category': security_category,
            'primary_cloud_provider': primary_cloud_actual,
            'is_multicloud': is_multicloud,
            'policy_limit': policy_limit,
            'annual_premium': premium
        }

    def _draw_revenue(self):
        """Draw revenue from lognormal distribution"""
        # Convert median and mean to lognormal parameters
        # For lognormal: median = exp(mu), mean = exp(mu + sigma^2/2)
        median = REVENUE_PARAMS['median']
        mean = REVENUE_PARAMS['mean']

        # Solve for mu and sigma
        mu = np.log(median)
        # mean = median * exp(sigma^2/2), so sigma = sqrt(2*ln(mean/median))
        sigma = np.sqrt(2 * np.log(mean / median))

        # Draw and clip
        revenue = np.random.lognormal(mu, sigma)
        revenue = np.clip(revenue, REVENUE_PARAMS['min'], REVENUE_PARAMS['max'])

        return revenue

    def _calculate_premium(self, revenue, security_category, policy_limit):
        """Calculate annual premium based on risk factors"""

        # Base premium (% of revenue)
        base_premium = revenue * PREMIUM_BASE_RATE

        # Adjust for security maturity
        security_adj = PREMIUM_SECURITY_ADJUSTMENT[security_category]

        # Adjust for limit (higher limits = slightly higher rate)
        limit_adj = 1.0 + 0.1 * (policy_limit / revenue - 0.05) / 0.05  # 10% variation
        limit_adj = np.clip(limit_adj, 0.9, 1.1)

        premium = base_premium * security_adj * limit_adj

        return premium

    def calculate_concentration_metrics(self):
        """Calculate HHI and concentration ratios"""

        if self.portfolio is None:
            raise ValueError("Must generate portfolio first")

        # Group by cloud provider
        provider_exposure = self.portfolio.groupby('primary_cloud_provider')['annual_premium'].sum()
        total_premium = provider_exposure.sum()

        # Market shares
        market_shares = provider_exposure / total_premium

        # HHI (Herfindahl-Hirschman Index)
        hhi = (market_shares ** 2).sum()

        # Effective number of providers
        enr = 1 / hhi if hhi > 0 else 0

        # Concentration ratio (largest provider share)
        cr1 = market_shares.max()

        metrics = {
            'HHI': hhi,
            'ENR': enr,
            'CR1': cr1,
            'provider_shares': market_shares.to_dict(),
            'total_premium': total_premium
        }

        return metrics

    def print_portfolio_summary(self):
        """Print summary statistics of generated portfolio"""

        if self.portfolio is None:
            raise ValueError("Must generate portfolio first")

        print("\n" + "="*80)
        print("PORTFOLIO SUMMARY")
        print("="*80)

        # Basic stats
        print(f"\n📊 Portfolio Size: {len(self.portfolio)} insureds")
        print(f"   Total Annual Premium: ${self.portfolio['annual_premium'].sum()/1e6:.2f}M")
        print(f"   Average Premium: ${self.portfolio['annual_premium'].mean()/1e3:.1f}K")

        # Revenue distribution
        print(f"\n💰 Revenue Distribution:")
        print(f"   Median: ${self.portfolio['revenue'].median()/1e6:.1f}M")
        print(f"   Mean: ${self.portfolio['revenue'].mean()/1e6:.1f}M")
        print(f"   Range: ${self.portfolio['revenue'].min()/1e6:.1f}M - ${self.portfolio['revenue'].max()/1e6:.1f}M")

        # Sector distribution
        print(f"\n🏢 Sector Distribution:")
        sector_dist = self.portfolio['sector'].value_counts(normalize=True)
        for sector, pct in sector_dist.items():
            print(f"   {sector}: {pct*100:.1f}%")

        # Security distribution
        print(f"\n🔒 Security Maturity:")
        security_dist = self.portfolio['security_category'].value_counts()
        for category, count in security_dist.items():
            print(f"   {category.capitalize()}: {count} ({count/len(self.portfolio)*100:.1f}%)")

        # Cloud provider distribution
        print(f"\n☁️  Cloud Provider Distribution:")
        cloud_dist = self.portfolio.groupby('primary_cloud_provider')['annual_premium'].sum()
        total_premium = cloud_dist.sum()
        for provider, premium in cloud_dist.sort_values(ascending=False).items():
            pct = premium / total_premium * 100
            print(f"   {provider}: ${premium/1e6:.2f}M ({pct:.1f}%)")

        # Concentration metrics
        metrics = self.calculate_concentration_metrics()
        print(f"\n📈 Concentration Metrics:")
        print(f"   HHI: {metrics['HHI']:.3f}")
        print(f"   Effective # Providers (ENR): {metrics['ENR']:.2f}")
        print(f"   Largest Provider Share: {metrics['CR1']*100:.1f}%")

        print("="*80)

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":

    print("="*80)
    print("CYBER INSURANCE PORTFOLIO GENERATOR")
    print("ROOT Strategy: Cloud Concentration Risk Study")
    print("="*80)

    # Generate baseline portfolio (no concentration cap)
    generator = PortfolioGenerator(n_insureds=N_INSUREDS)
    portfolio_baseline = generator.generate_portfolio(concentration_cap=None)
    generator.print_portfolio_summary()

    # Save to CSV
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_file = os.path.join(OUTPUT_DIR, PORTFOLIO_FILE)
    portfolio_baseline.to_csv(output_file, index=False)
    print(f"\n💾 Portfolio saved to: {output_file}")

    # Test concentration caps
    print("\n" + "="*80)
    print("TESTING CONCENTRATION CAPS")
    print("="*80)

    for cap_name, cap_value in CONCENTRATION_CAPS.items():
        if cap_value is not None:  # Skip baseline
            print(f"\n--- {cap_name} ---")
            gen = PortfolioGenerator(n_insureds=N_INSUREDS)
            portfolio = gen.generate_portfolio(concentration_cap=cap_value)
            metrics = gen.calculate_concentration_metrics()
            print(f"   HHI: {metrics['HHI']:.3f}")
            print(f"   Largest provider: {metrics['CR1']*100:.1f}%")
            print(f"   Premium: ${metrics['total_premium']/1e6:.2f}M")
