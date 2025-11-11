# FIRE Calculator (Financial Independence, Retire Early) – Streamlit App

This Streamlit application estimates the **FIRE amount** (Financial Independence Retire Early) for an individual, based on their investments, expenses, and reinvestment plans. It projects portfolio growth, annual income, and expenses until life expectancy, ensuring a **minimum buffer of ₹5,000,000 INR** is maintained at all times.

---

## 🧩 Features

- Calculates FIRE projections year-by-year.
- Visualizes portfolio growth over time.
- Considers:
  - Rental income (with step-up and inflation)
  - Multiple investment classes (India & US)
  - Annual and one-time expenses
  - Reinvestment plan
  - Indian income tax slabs
- Generates a **downloadable Excel report** and **portfolio chart**.
- Includes **Streamlit sliders** for interactive input adjustments.

---

## ⚙️ Inputs

### Basis
| Parameter | Default Value |
|------------|----------------|
| Age (2025) | 52 years |
| Life Expectancy | 80 years |
| Monthly Rental Income (upto 2035) | ₹50,000 |
| Monthly Rental Income (after 2035) | ₹70,000 |
| Rental Increase | 2.5% per year |
| Indian Inflation | 10% per year |
| US Inflation | 3% per year |
| Exchange Rate | 1 USD = ₹88 |
| Income Tax (up to ₹12L) | 0% |
| Income Tax (₹12L–₹20L) | 20% |
| Income Tax (>₹20L) | 33% |

### Investment Portfolio (Default)
| Asset | Amount |
|--------|---------|
| Indian Bonds | ₹4,000,000 |
| SBI Investment | ₹3,800,000 |
| Fixed Deposit India | ₹1,000,000 |
| Mutual Fund India | ₹1,000,000 |
| Indian Stocks & ETF | ₹2,000,000 |
| US Stocks & ETF | $60,000 |
| US Fixed Deposit | $37,000 |
| US Bonds | $1,000 |

### Expenditure
| Expense | Frequency | Amount |
|----------|------------|--------|
| Living | Monthly | ₹50,000 |
| Travel | Annual | ₹100,000 |
| Insurance | Annual | ₹100,000 |
| House Repair | Annual | ₹100,000 |
| College Fees (2026–2029) | Annual | ₹600,000 |
| US Prep & Application (2030) | One-time | ₹300,000 |
| US College Fees (2030–2031) | Annual | $50,000 |
| Car Purchase (2035) | One-time | ₹1,500,000 |

### Reinvestment
| Asset | Monthly Amount |
|--------|----------------|
| Indian Stocks & ETF | ₹25,000 |

---

## 📈 Outputs

- Annual income vs. expenses table
- Cumulative portfolio balance chart
- Excel file with yearly breakdown (Income, Expense, Portfolio, Age)
- FIRE buffer validation (₹5,000,000 minimum)

---

## 🚀 How to Run Locally

1. **Clone this repository**
   ```bash
   git clone https://github.com/yourusername/fire-calculator.git
   cd fire-calculator
