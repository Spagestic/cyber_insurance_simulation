#!/usr/bin/env python3
"""
Quick run script for complete thesis analysis
"""

if __name__ == "__main__":
    print("\n" + "="*80)
    print("ROOT STRATEGY: COMPLETE ANALYSIS")
    print("="*80)
    print("\nThis will run:")
    print("  1. Generate 4 portfolios (Baseline, 25%, 20%, 15% caps)")
    print("  2. Run 10,000 Monte Carlo iterations each")
    print("  3. Generate all visualizations")
    print("  4. Validate against AWS 2025 outage")
    print("\nExpected runtime: ~15-20 minutes")
    print("="*80)

    response = input("\nContinue? (y/n): ")

    if response.lower() == 'y':
        # Import and run main analysis
        from main_analysis import main as run_main_analysis
        from validation import main as run_validation

        # Run main analysis
        run_main_analysis()

        # Run validation
        print("\n" + "="*80)
        print("RUNNING VALIDATION")
        print("="*80)
        run_validation()

        print("\n" + "="*80)
        print("✅ COMPLETE ANALYSIS FINISHED!")
        print("="*80)
        print("\nResults available in: simulation_results/")
    else:
        print("\nAnalysis cancelled.")
