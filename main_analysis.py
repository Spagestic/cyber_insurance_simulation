
"""
Main Analysis Script: Compare Concentration Cap Scenarios
Runs simulations for Baseline, 25%, 20%, and 15% caps
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from config import *
from portfolio_generator import PortfolioGenerator
from monte_carlo_simulation import CyberRiskSimulator

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

class ConcentrationAnalysis:

    def __init__(self):
        self.scenarios = {}
        self.comparison_results = None

    def run_all_scenarios(self, n_iterations=N_ITERATIONS):
        """Run simulation for all concentration cap scenarios"""

        print("="*80)
        print("COMPREHENSIVE CONCENTRATION CAP ANALYSIS")
        print("ROOT Strategy: Finding Optimal Cloud Concentration Limits")
        print("="*80)

        for scenario_name, cap_value in CONCENTRATION_CAPS.items():
            print(f"\n{'='*80}")
            print(f"SCENARIO: {scenario_name}")
            print(f"{'='*80}")

            # Generate portfolio with concentration cap
            print(f"\n1️⃣  Generating Portfolio...")
            generator = PortfolioGenerator(n_insureds=N_INSUREDS)
            portfolio = generator.generate_portfolio(concentration_cap=cap_value)
            generator.print_portfolio_summary()

            # Calculate concentration metrics
            conc_metrics = generator.calculate_concentration_metrics()

            # Run Monte Carlo simulation
            print(f"\n2️⃣  Running Monte Carlo Simulation...")
            simulator = CyberRiskSimulator(portfolio)
            sim_results = simulator.run_simulation(
                n_iterations=n_iterations,
                include_hurricane=True
            )
            simulator.print_results_summary()

            # Store results
            self.scenarios[scenario_name] = {
                'portfolio': portfolio,
                'concentration_metrics': conc_metrics,
                'simulation_results': sim_results,
                'cap_value': cap_value
            }

        # Create comparison
        self._create_comparison_table()

        print(f"\n✅ All scenarios completed!")

    def _create_comparison_table(self):
        """Create comparison table across all scenarios"""

        comparison_data = []

        for scenario_name, data in self.scenarios.items():
            conc = data['concentration_metrics']
            sim = data['simulation_results']

            # Calculate premium opportunity cost (vs Baseline)
            baseline_premium = self.scenarios['Baseline']['simulation_results']['total_premium']
            premium_cost_pct = (baseline_premium - sim['total_premium']) / baseline_premium * 100

            # Calculate VaR reduction (vs Baseline)
            baseline_var = self.scenarios['Baseline']['simulation_results']['var_995']
            var_reduction_pct = (baseline_var - sim['var_995']) / baseline_var * 100

            comparison_data.append({
                'Scenario': scenario_name,
                'Cap_Value': data['cap_value'] if data['cap_value'] else 'None',
                'HHI': conc['HHI'],
                'ENR': conc['ENR'],
                'Largest_Provider_Share': conc['CR1'],
                'Total_Premium_M': sim['total_premium'] / 1e6,
                'Premium_Opportunity_Cost_Pct': premium_cost_pct,
                'VaR_995_M': sim['var_995'] / 1e6,
                'VaR_Reduction_Pct': var_reduction_pct,
                'CVaR_995_M': sim['cvar_995'] / 1e6,
                'Insolvency_Probability_Pct': sim['insolvency_probability'] * 100,
                'Mean_Loss_Ratio_Pct': sim['mean_loss_ratio'] * 100,
                'Std_Loss_Ratio_Pct': sim['std_loss_ratio'] * 100
            })

        self.comparison_results = pd.DataFrame(comparison_data)

        # Print comparison table
        print("\n" + "="*80)
        print("SCENARIO COMPARISON TABLE")
        print("="*80)
        print(self.comparison_results.to_string(index=False))
        print("="*80)

    def plot_results(self, output_dir=OUTPUT_DIR):
        """Generate visualization of results"""

        Path(output_dir).mkdir(parents=True, exist_ok=True)
        Path(f"{output_dir}/{FIGURES_DIR}").mkdir(parents=True, exist_ok=True)

        # 1. VaR Comparison Bar Chart
        fig, ax = plt.subplots(figsize=(10, 6))
        scenarios = self.comparison_results['Scenario']
        var_values = self.comparison_results['VaR_995_M']
        colors = ['#e74c3c', '#f39c12', '#2ecc71', '#3498db']

        bars = ax.bar(scenarios, var_values, color=colors, alpha=0.7, edgecolor='black')
        ax.axhline(y=self.scenarios['Baseline']['simulation_results']['total_resources']/1e6, 
                   color='red', linestyle='--', linewidth=2, label='Total Resources (Premium + Capital)')
        ax.set_ylabel('VaR (99.5%) - Million USD', fontsize=12, fontweight='bold')
        ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
        ax.set_title('Tail Risk (VaR 99.5%) Across Concentration Cap Scenarios', 
                     fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.1f}M', ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        plt.savefig(f"{output_dir}/{FIGURES_DIR}/var_comparison.png", dpi=300, bbox_inches='tight')
        print(f"📊 Saved: var_comparison.png")

        # 2. Insolvency Probability Comparison
        fig, ax = plt.subplots(figsize=(10, 6))
        insol_probs = self.comparison_results['Insolvency_Probability_Pct']

        bars = ax.bar(scenarios, insol_probs, color=colors, alpha=0.7, edgecolor='black')
        ax.set_ylabel('Insolvency Probability (%)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
        ax.set_title('Bankruptcy Risk Across Concentration Cap Scenarios', 
                     fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}%', ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        plt.savefig(f"{output_dir}/{FIGURES_DIR}/insolvency_comparison.png", dpi=300, bbox_inches='tight')
        print(f"📊 Saved: insolvency_comparison.png")

        # 3. Efficient Frontier (VaR Reduction vs Opportunity Cost)
        fig, ax = plt.subplots(figsize=(10, 6))

        # Exclude baseline from this plot
        df_caps = self.comparison_results[self.comparison_results['Cap_Value'] != 'None']

        ax.scatter(df_caps['Premium_Opportunity_Cost_Pct'], 
                  df_caps['VaR_Reduction_Pct'],
                  s=300, c=colors[1:], alpha=0.7, edgecolors='black', linewidths=2)

        # Add labels for each point
        for idx, row in df_caps.iterrows():
            ax.annotate(row['Scenario'], 
                       (row['Premium_Opportunity_Cost_Pct'], row['VaR_Reduction_Pct']),
                       fontsize=11, fontweight='bold', ha='center', va='bottom',
                       xytext=(0, 10), textcoords='offset points')

        ax.set_xlabel('Premium Opportunity Cost (%)', fontsize=12, fontweight='bold')
        ax.set_ylabel('VaR Reduction vs. Baseline (%)', fontsize=12, fontweight='bold')
        ax.set_title('Efficient Frontier: Risk Reduction vs. Revenue Trade-off', 
                     fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f"{output_dir}/{FIGURES_DIR}/efficient_frontier.png", dpi=300, bbox_inches='tight')
        print(f"📊 Saved: efficient_frontier.png")

        # 4. Loss Distribution Comparison (KDE plot)
        fig, ax = plt.subplots(figsize=(12, 6))

        for scenario_name, data in self.scenarios.items():
            losses = data['simulation_results']['losses'] / 1e6  # Convert to millions
            sns.kdeplot(losses, ax=ax, label=scenario_name, linewidth=2.5, alpha=0.7)

        ax.axvline(x=self.scenarios['Baseline']['simulation_results']['total_resources']/1e6,
                  color='red', linestyle='--', linewidth=2, label='Insolvency Threshold')
        ax.set_xlabel('Portfolio Loss (Million USD)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Density', fontsize=12, fontweight='bold')
        ax.set_title('Loss Distribution Comparison Across Scenarios', 
                     fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(0, ax.get_xlim()[1])

        plt.tight_layout()
        plt.savefig(f"{output_dir}/{FIGURES_DIR}/loss_distribution.png", dpi=300, bbox_inches='tight')
        print(f"📊 Saved: loss_distribution.png")

        # 5. HHI Comparison
        fig, ax = plt.subplots(figsize=(10, 6))
        hhi_values = self.comparison_results['HHI']

        bars = ax.bar(scenarios, hhi_values, color=colors, alpha=0.7, edgecolor='black')
        ax.axhline(y=0.25, color='orange', linestyle='--', linewidth=2, 
                  label='HHI = 0.25 (Moderate Concentration Threshold)')
        ax.set_ylabel('Herfindahl-Hirschman Index (HHI)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
        ax.set_title('Portfolio Concentration (HHI) Across Scenarios', 
                     fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}', ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        plt.savefig(f"{output_dir}/{FIGURES_DIR}/hhi_comparison.png", dpi=300, bbox_inches='tight')
        print(f"📊 Saved: hhi_comparison.png")

        plt.close('all')
        print(f"\n✅ All figures saved to: {output_dir}/{FIGURES_DIR}/")

    def save_results(self, output_dir=OUTPUT_DIR):
        """Save all results to CSV files"""

        Path(output_dir).mkdir(parents=True, exist_ok=True)

        # Save comparison table
        comparison_file = f"{output_dir}/scenario_comparison.csv"
        self.comparison_results.to_csv(comparison_file, index=False)
        print(f"\n💾 Saved: {comparison_file}")

        # Save detailed results for each scenario
        for scenario_name, data in self.scenarios.items():
            scenario_file = f"{output_dir}/{scenario_name.replace(' ', '_').lower()}_detailed.csv"

            # Create detailed DataFrame
            detailed_df = pd.DataFrame({
                'iteration': range(len(data['simulation_results']['losses'])),
                'loss': data['simulation_results']['losses'],
                'loss_ratio': data['simulation_results']['losses'] / data['simulation_results']['total_premium']
            })

            detailed_df.to_csv(scenario_file, index=False)
            print(f"💾 Saved: {scenario_file}")

        print(f"\n✅ All results saved to: {output_dir}/")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function"""

    print("="*80)
    print("ROOT STRATEGY: COMPREHENSIVE ANALYSIS")
    print("Cloud Provider Concentration Limits for Cyber Insurance")
    print("="*80)

    # Run analysis
    analysis = ConcentrationAnalysis()
    analysis.run_all_scenarios(n_iterations=N_ITERATIONS)

    # Generate visualizations
    print(f"\n{'='*80}")
    print("GENERATING VISUALIZATIONS")
    print(f"{'='*80}")
    analysis.plot_results()

    # Save all results
    print(f"\n{'='*80}")
    print("SAVING RESULTS")
    print(f"{'='*80}")
    analysis.save_results()

    print(f"\n{'='*80}")
    print("✅ ANALYSIS COMPLETE!")
    print(f"{'='*80}")
    print(f"\nResults available in: {OUTPUT_DIR}/")
    print(f"Figures available in: {OUTPUT_DIR}/{FIGURES_DIR}/")
    print(f"\nKey files:")
    print(f"  • scenario_comparison.csv - Summary table")
    print(f"  • [scenario]_detailed.csv - Full iteration results")
    print(f"  • figures/*.png - All visualizations")

if __name__ == "__main__":
    main()
