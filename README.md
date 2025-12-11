# ROOT Strategy: Cloud Provider Concentration Limits

## Cyber Insurance Portfolio Risk Simulation

**Thesis**: Applying Natural Catastrophe Geographic Concentration Limits to Cloud-Based Systemic Risk in Cyber Insurance

**Author**: [Your Name]
**Institution**: [Your University]
**Date**: January 2026

---

## 📁 Project Structure

```
thesis_simulation/
│
├── config.py                          # Configuration and parameters
├── portfolio_generator.py             # Synthetic portfolio construction
├── monte_carlo_simulation.py          # Core simulation engine
├── main_analysis.py                   # Run all scenarios and compare
├── validation.py                      # Validate against AWS 2025 outage
│
├── requirements.txt                   # Python dependencies
├── README.md                          # This file
│
└── simulation_results/                # Output directory (created on run)
    ├── scenario_comparison.csv
    ├── baseline_detailed.csv
    ├── 25%_cap_detailed.csv
    ├── 20%_cap_detailed.csv
    ├── 15%_cap_detailed.csv
    └── figures/
        ├── var_comparison.png
        ├── insolvency_comparison.png
        ├── efficient_frontier.png
        ├── loss_distribution.png
        ├── hhi_comparison.png
        ├── validation_distribution.png
        └── validation_boxplot.png
```

---

## 🚀 Quick Start

### 1. Create and Activate Virtual Environment

It is recommended to use a local Python virtual environment for isolation:

**On Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**On macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Complete Analysis

```bash
python main_analysis.py
```

This will:

- Generate 4 portfolios (Baseline, 25%, 20%, 15% concentration caps)
- Run 10,000 Monte Carlo iterations for each
- Generate comparison tables and visualizations
- Save all results to `simulation_results/`

**Expected runtime**: ~10-15 minutes

### 3. Run Validation (Optional)

```bash
python validation.py
```

Compares simulation outputs to AWS October 2025 empirical data.

---

## 📊 Key Parameters (Calibrated to Real Data)

### Cloud Market Shares

- AWS: 32% (Canalys 2024-2025)
- Azure: 23%
- GCP: 10%
- Multi-Cloud: 25%
- Other: 10%

### Digital Hurricane (Calibrated to AWS October 2025 Outage)

- Duration: 15.5 hours
- Empirical Loss Range: $38M - $581M (CyberCube)
- Midpoint: $310M
- Annual Probability: 2% (1-in-50 year event)

### Ransomware

- Base Frequency: 4.8% annually (FBI IC3 2024)
- Loss Distribution: Lognormal (μ=12.5, σ=1.8)
- Average Loss: ~$350K (Coalition 2025)

### Risk Metrics

- VaR Confidence Level: 99.5% (Solvency II)
- Capital Ratio: 20% of annual premium
- Business Interruption Waiting Period: 10 hours

---

## 📈 Expected Results

### Baseline (No Concentration Cap)

- HHI: ~0.30-0.35 (concentrated)
- VaR(99.5%): $[TBD]M
- Insolvency Probability: [TBD]%

### 20% Concentration Cap (Recommended)

- HHI: ~0.20-0.25 (diversified)
- VaR(99.5%): Reduced by [TBD]%
- Insolvency Probability: Reduced to [TBD]%
- Premium Opportunity Cost: [TBD]%

---

## 🔧 Customization

### Modify Parameters

Edit `config.py` to adjust:

- Portfolio size (`N_INSUREDS`)
- Monte Carlo iterations (`N_ITERATIONS`)
- Digital Hurricane probability (`DIGITAL_HURRICANE_ANNUAL_PROB`)
- Cloud market shares (`CLOUD_MARKET_SHARE`)
- Ransomware parameters
- Concentration cap levels

### Run Individual Modules

**Generate Portfolio Only**:

```bash
python portfolio_generator.py
```

**Run Simulation on Existing Portfolio**:

```python
from portfolio_generator import PortfolioGenerator
from monte_carlo_simulation import CyberRiskSimulator

# Generate portfolio
gen = PortfolioGenerator(n_insureds=1000)
portfolio = gen.generate_portfolio(concentration_cap=0.20)

# Run simulation
sim = CyberRiskSimulator(portfolio)
results = sim.run_simulation(n_iterations=10000)
sim.print_results_summary()
```

---

## 📊 Output Files

### CSV Files

1. **scenario_comparison.csv**: Summary table comparing all scenarios

   - Columns: HHI, VaR, CVaR, Insolvency Prob, Premium, Opportunity Cost

2. **[scenario]\_detailed.csv**: Full iteration-level results
   - Columns: iteration, loss, loss_ratio

### Figures (300 DPI, publication-ready)

1. **var_comparison.png**: Bar chart of VaR(99.5%) across scenarios
2. **insolvency_comparison.png**: Bankruptcy risk comparison
3. **efficient_frontier.png**: Risk reduction vs. revenue trade-off
4. **loss_distribution.png**: KDE overlay of loss distributions
5. **hhi_comparison.png**: Portfolio concentration metrics
6. **validation_distribution.png**: Simulation vs. AWS empirical data
7. **validation_boxplot.png**: Box plot comparison

---

## 📚 Using Results in Thesis

### Methodology Section (Chapter 3)

- Cite parameters from `config.py`
- Include portfolio construction logic from `portfolio_generator.py`
- Reference AWS calibration parameters

### Results Section (Chapter 4)

- **Table 4.3**: Import `scenario_comparison.csv`
- **Figure 4.2**: Use `var_comparison.png`
- **Figure 4.3**: Use `insolvency_comparison.png`
- **Figure 4.5**: Use `efficient_frontier.png`

### Validation Section (4.5)

- **Table 4.6**: Use outputs from `validation.py`
- **Figure 4.X**: Use `validation_distribution.png`

### Discussion Section (Chapter 5)

- Interpret optimal threshold (likely 20% cap)
- Discuss efficient frontier results
- Compare to NatCat concentration limits

---

## 🛠️ Troubleshooting

### Common Issues

**1. Import Errors**

```bash
ModuleNotFoundError: No module named 'numpy'
```

**Solution**: Install dependencies with `pip install -r requirements.txt`

**2. Memory Error (Large Iterations)**
If running >10,000 iterations causes memory issues:

- Reduce `N_ITERATIONS` in `config.py` to 5,000
- Or run scenarios sequentially instead of storing all results

**3. Simulation Takes Too Long**

- Reduce `N_INSUREDS` to 500 for testing
- Use `n_iterations=1000` for quick validation
- Full 10,000 iterations recommended for final thesis results

**4. Results Don't Match AWS Empirical Range**

- Check Digital Hurricane parameters in `config.py`
- Verify portfolio revenue distribution is realistic
- Consider that real insurers have reinsurance (not modeled)

---

## 📖 Code Documentation

### config.py

- **Purpose**: Central configuration for all parameters
- **Key Function**: `validate_config()` checks parameter consistency

### portfolio_generator.py

- **Class**: `PortfolioGenerator`
- **Key Method**: `generate_portfolio(concentration_cap=None)`
- **Returns**: DataFrame with 1,000 insureds

### monte_carlo_simulation.py

- **Class**: `CyberRiskSimulator`
- **Key Method**: `run_simulation(n_iterations, include_hurricane=True)`
- **Returns**: Dict with VaR, CVaR, insolvency metrics

### main_analysis.py

- **Class**: `ConcentrationAnalysis`
- **Key Method**: `run_all_scenarios(n_iterations)`
- **Creates**: Comparison tables + 5 visualizations

### validation.py

- **Class**: `EmpiricialValidation`
- **Key Method**: `run_validation(n_iterations)`
- **Output**: Statistical comparison to AWS outage

---

## 📝 Citation

If using this code in your thesis, please cite:

```
[Your Name]. (2026). ROOT Strategy: Applying Natural Catastrophe
Geographic Concentration Limits to Cloud-Based Systemic Risk in
Cyber Insurance. [Institution]. Monte Carlo simulation code available at:
[GitHub URL or institutional repository]
```

---

## 📧 Support

For questions or issues, contact: [your.email@university.edu]

---

## ⚖️ License

This code is provided for academic research purposes as part of a thesis project.

---

**Last Updated**: January 2026
