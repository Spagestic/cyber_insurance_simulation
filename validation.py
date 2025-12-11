
"""
Validation Script: Compare Simulation to Empirical AWS October 2025 Outage
Tests whether simulation outputs align with real-world loss estimates
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

from config import *
from portfolio_generator import PortfolioGenerator
from monte_carlo_simulation import CyberRiskSimulator

class EmpiricialValidation:

    def __init__(self):
        self.aws_lower_bound = AWS_OUTAGE_LOSS_RANGE[0]
        self.aws_upper_bound = AWS_OUTAGE_LOSS_RANGE[1]
        self.aws_midpoint = AWS_OUTAGE_MIDPOINT

    def run_validation(self, n_iterations=10000):
        """
        Run focused validation comparing simulation to AWS outage
        """

        print("="*80)
        print("EMPIRICAL VALIDATION: AWS OCTOBER 2025 OUTAGE")
        print("="*80)

        print(f"\n📊 AWS Outage Empirical Data (CyberCube 2025):")
        print(f"   Loss Range: ${self.aws_lower_bound/1e6:.0f}M - ${self.aws_upper_bound/1e6:.0f}M")
        print(f"   Midpoint: ${self.aws_midpoint/1e6:.0f}M")
        print(f"   Duration: 15-16 hours")
        print(f"   Affected Organizations: ~70,000")

        # Generate portfolio
        print(f"\n1️⃣  Generating Portfolio...")
        generator = PortfolioGenerator(n_insureds=N_INSUREDS)
        portfolio = generator.generate_portfolio()

        # Run simulation with hurricane events only
        print(f"\n2️⃣  Running Simulation (Focus on Digital Hurricane Events)...")
        simulator = CyberRiskSimulator(portfolio)

        # Run simulation
        results = simulator.run_simulation(n_iterations=n_iterations, include_hurricane=True)

        # Extract only hurricane iterations
        losses = results['losses']

        # Separate hurricane and non-hurricane losses for focused analysis
        # Re-run to get hurricane-specific losses
        hurricane_losses = self._extract_hurricane_only_losses(portfolio, n_iterations)

        # Statistical comparison
        self._perform_statistical_validation(hurricane_losses)

        # Visual comparison
        self._create_validation_plots(hurricane_losses)

        return hurricane_losses

    def _extract_hurricane_only_losses(self, portfolio, n_iterations):
        """Extract losses specifically from Digital Hurricane events"""

        print(f"\n3️⃣  Extracting Hurricane-Specific Losses...")

        hurricane_losses = []
        simulator = CyberRiskSimulator(portfolio)

        # Force hurricane in every iteration to get distribution
        for i in range(n_iterations):
            if (i + 1) % 1000 == 0:
                print(f"   Progress: {i+1:,}/{n_iterations:,}")

            loss = simulator._simulate_digital_hurricane()
            hurricane_losses.append(loss)

        return np.array(hurricane_losses)

    def _perform_statistical_validation(self, hurricane_losses):
        """Perform statistical tests comparing simulation to empirical data"""

        print(f"\n{'='*80}")
        print("STATISTICAL VALIDATION")
        print(f"{'='*80}")

        # Simulated statistics
        sim_mean = hurricane_losses.mean()
        sim_median = np.median(hurricane_losses)
        sim_std = hurricane_losses.std()
        sim_25th = np.percentile(hurricane_losses, 25)
        sim_75th = np.percentile(hurricane_losses, 75)

        print(f"\n📈 Simulated Digital Hurricane Losses:")
        print(f"   Mean: ${sim_mean/1e6:.1f}M")
        print(f"   Median: ${sim_median/1e6:.1f}M")
        print(f"   Std Dev: ${sim_std/1e6:.1f}M")
        print(f"   25th-75th Percentile: ${sim_25th/1e6:.1f}M - ${sim_75th/1e6:.1f}M")

        # Comparison to AWS empirical data
        print(f"\n🎯 Comparison to AWS October 2025 Outage:")

        # 1. Is median within empirical range?
        within_range = self.aws_lower_bound <= sim_median <= self.aws_upper_bound
        print(f"\n   ✓ Median within empirical range: {'YES ✅' if within_range else 'NO ❌'}")
        print(f"     Simulated: ${sim_median/1e6:.1f}M")
        print(f"     Empirical: ${self.aws_lower_bound/1e6:.0f}M - ${self.aws_upper_bound/1e6:.0f}M")

        # 2. Ratio to midpoint
        ratio_to_midpoint = sim_median / self.aws_midpoint
        print(f"\n   ✓ Ratio to empirical midpoint: {ratio_to_midpoint:.2f}x")
        if 0.5 <= ratio_to_midpoint <= 2.0:
            print(f"     Assessment: GOOD (within 2x of empirical estimate) ✅")
        elif 0.25 <= ratio_to_midpoint <= 4.0:
            print(f"     Assessment: ACCEPTABLE (same order of magnitude) ⚠️")
        else:
            print(f"     Assessment: POOR (>4x difference) ❌")

        # 3. Does 25th-75th percentile overlap with empirical range?
        overlap = not (sim_75th < self.aws_lower_bound or sim_25th > self.aws_upper_bound)
        print(f"\n   ✓ IQR overlaps with empirical range: {'YES ✅' if overlap else 'NO ❌'}")

        # 4. What % of simulations fall within empirical range?
        within_range_count = np.sum((hurricane_losses >= self.aws_lower_bound) & 
                                    (hurricane_losses <= self.aws_upper_bound))
        pct_within = within_range_count / len(hurricane_losses) * 100
        print(f"\n   ✓ % of simulations within empirical range: {pct_within:.1f}%")

        # Overall validation verdict
        print(f"\n{'='*80}")
        print("VALIDATION VERDICT")
        print(f"{'='*80}")

        if within_range and 0.5 <= ratio_to_midpoint <= 2.0 and pct_within > 20:
            print("✅ MODEL WELL-CALIBRATED")
            print("   Simulation outputs closely align with empirical AWS outage data.")
            print("   The Digital Hurricane parameters are appropriate for thesis use.")
        elif 0.25 <= ratio_to_midpoint <= 4.0 and pct_within > 10:
            print("⚠️  MODEL ACCEPTABLY CALIBRATED")
            print("   Simulation captures order of magnitude correctly.")
            print("   Some differences likely due to portfolio mix, reinsurance, deductibles.")
            print("   Suitable for comparative scenario analysis (main thesis objective).")
        else:
            print("❌ MODEL REQUIRES RECALIBRATION")
            print("   Significant divergence from empirical data.")
            print("   Review Digital Hurricane parameters in config.py")

        print(f"{'='*80}")

    def _create_validation_plots(self, hurricane_losses):
        """Create visualizations comparing simulation to empirical data"""

        print(f"\n4️⃣  Creating Validation Visualizations...")

        import os
        os.makedirs(f"{OUTPUT_DIR}/{FIGURES_DIR}", exist_ok=True)

        # Plot 1: Distribution with empirical range overlay
        fig, ax = plt.subplots(figsize=(12, 6))

        # Histogram
        ax.hist(hurricane_losses / 1e6, bins=50, alpha=0.6, color='skyblue', 
               edgecolor='black', density=True, label='Simulated Distribution')

        # Empirical range
        ax.axvspan(self.aws_lower_bound/1e6, self.aws_upper_bound/1e6, 
                  alpha=0.3, color='green', label='AWS Empirical Range')
        ax.axvline(self.aws_midpoint/1e6, color='darkgreen', linewidth=3, 
                  linestyle='--', label='AWS Midpoint ($310M)')

        # Simulated median
        ax.axvline(np.median(hurricane_losses)/1e6, color='blue', linewidth=3,
                  linestyle='--', label=f'Simulated Median (${np.median(hurricane_losses)/1e6:.0f}M)')

        ax.set_xlabel('Digital Hurricane Loss (Million USD)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Density', fontsize=12, fontweight='bold')
        ax.set_title('Validation: Simulated vs. Empirical AWS Outage Losses', 
                    fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f"{OUTPUT_DIR}/{FIGURES_DIR}/validation_distribution.png", 
                   dpi=300, bbox_inches='tight')
        print(f"   📊 Saved: validation_distribution.png")

        # Plot 2: Box plot comparison
        fig, ax = plt.subplots(figsize=(8, 6))

        box_data = [hurricane_losses / 1e6]
        bp = ax.boxplot(box_data, labels=['Simulated'], patch_artist=True,
                       boxprops=dict(facecolor='lightblue', alpha=0.7),
                       medianprops=dict(color='darkblue', linewidth=2))

        # Add empirical range as horizontal lines
        ax.axhline(self.aws_lower_bound/1e6, color='green', linestyle='--', 
                  linewidth=2, label='AWS Lower Bound')
        ax.axhline(self.aws_upper_bound/1e6, color='green', linestyle='--', 
                  linewidth=2, label='AWS Upper Bound')
        ax.axhline(self.aws_midpoint/1e6, color='darkgreen', linestyle='-', 
                  linewidth=3, label='AWS Midpoint')

        ax.set_ylabel('Digital Hurricane Loss (Million USD)', fontsize=12, fontweight='bold')
        ax.set_title('Simulated Loss Distribution vs. Empirical Range', 
                    fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(axis='y', alpha=0.3)

        plt.tight_layout()
        plt.savefig(f"{OUTPUT_DIR}/{FIGURES_DIR}/validation_boxplot.png", 
                   dpi=300, bbox_inches='tight')
        print(f"   📊 Saved: validation_boxplot.png")

        plt.close('all')

        print(f"   ✅ Validation plots saved to: {OUTPUT_DIR}/{FIGURES_DIR}/")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run validation analysis"""

    print("="*80)
    print("EMPIRICAL VALIDATION MODULE")
    print("Comparing Simulation to AWS October 2025 Outage")
    print("="*80)

    validator = EmpiricialValidation()
    hurricane_losses = validator.run_validation(n_iterations=10000)

    print(f"\n{'='*80}")
    print("✅ VALIDATION COMPLETE")
    print(f"{'='*80}")
    print(f"\nUse these results in your thesis Results section (4.5 Validation)")

if __name__ == "__main__":
    main()
