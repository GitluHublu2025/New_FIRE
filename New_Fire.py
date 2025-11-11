# app.py
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
from io import BytesIO
import matplotlib.pyplot as plt

st.set_page_config(layout="wide")
st.title("FIRE estimator — deterministic yearly projection (INR)")

# --- Inputs (Basis) ---
st.header("Basis")
col1, col2 = st.columns(2)
with col1:
    start_year = st.number_input("Start year", value=2025, step=1)
    start_age = st.number_input("Age as on start year", value=52, step=1)
    life_expectancy = st.number_input("Life expectancy (years)", value=80, step=1)
    rental_upto_2035 = st.number_input("Monthly Rental income up to 2035 (INR)", value=50000)
    rental_after_2035 = st.number_input("Monthly Rental income AFTER 2035 (INR)", value=70000)
with col2:
    r_ind_stocks = st.number_input("Indian Stocks & ETF expected return (%)", value=12.0)/100.0
    r_ind_mf = st.number_input("Indian Mutual Fund expected return (%)", value=12.0)/100.0
    r_ind_bonds = st.number_input("Indian Bonds expected return (%)", value=9.0)/100.0
    r_ind_fd = st.number_input("Indian FD expected return (%)", value=7.0)/100.0

col3, col4 = st.columns(2)
with col3:
    rental_increase = st.number_input("Rental increase (%) per year", value=2.5)/100.0
    r_us_stocks = st.number_input("US Stocks & ETF (%)", value=8.0)/100.0
    r_us_mf = st.number_input("US Mutual Fund (%)", value=8.0)/100.0
with col4:
    r_us_bonds = st.number_input("US Bonds (%)", value=4.0)/100.0
    r_us_fd = st.number_input("US FD (%)", value=4.0)/100.0
    inflation_ind = st.number_input("Indian inflation (%)", value=10.0)/100.0
    inflation_us = st.number_input("US inflation (%)", value=3.0)/100.0

usd_to_inr = st.number_input("USD → INR rate", value=88.0)

# --- Investments ---
st.header("Investments (current holdings)")
col1, col2 = st.columns(2)
with col1:
    ind_bonds = st.number_input("Bond India (INR)", value=4_000_000)
    sbi_invest = st.number_input("SBI investment (INR)", value=3_800_000)
    ind_fd = st.number_input("Fixed Deposit India (INR)", value=1_000_000)
    ind_mf = st.number_input("Mutual Fund India (INR)", value=1_000_000)
with col2:
    ind_stocks = st.number_input("Indian Stocks & ETF (INR)", value=2_000_000)
    us_stocks_usd = st.number_input("US Stock & ETF (USD)", value=60_000)
    us_fd_usd = st.number_input("US FD (USD)", value=37_000)
    us_bonds_usd = st.number_input("US Bonds (USD)", value=1_000)

# --- Expenditure ---
st.header("Expenditure")
living_monthly = st.number_input("Living Expense (monthly INR)", value=50_000)
travel_annual = st.number_input("Travel (annual INR)", value=100_000)
insurance_annual = st.number_input("Insurance (annual INR)", value=100_000)
house_repair_annual = st.number_input("House Repair (annual INR)", value=100_000)

# Scheduled one-time/yearly items: show as editable table
st.subheader("Scheduled / One-time items (enter year and INR or USD)")
st.write("Enter the year and amount. For US college fee rows, amounts are in USD; they will be inflated using US inflation and converted to INR.")
default_sched = {
    2026: 600_000, 2027:600_000, 2028:600_000, 2029:600_000,
    2030: 300_000, # US prep in INR
}
# To keep app short, we allow user to edit scheduled items via text area (year:amount per line)
sched_text = st.text_area("Scheduled items (year:amount_INR_or_USD). Use currency suffix USD where needed. Example:\n2026:600000\n2030:300000\n2030:50000 USD", value="2026:600000\n2027:600000\n2028:600000\n2029:600000\n2030:300000\n2030:50000 USD\n2031:50000 USD\n2035:1500000")
# parse scheduled items
sched = {}
sched_usd = {}
for line in sched_text.splitlines():
    line = line.strip()
    if not line:
        continue
    if ':' not in line:
        continue
    y_str, amt_str = line.split(':',1)
    y = int(y_str.strip())
    if 'USD' in amt_str.upper():
        amt = float(amt_str.upper().replace('USD','').strip())
        if y in sched_usd:
            sched_usd[y] += amt
        else:
            sched_usd[y] = amt
    else:
        amt = float(amt_str.strip())
        if y in sched:
            sched[y] += amt
        else:
            sched[y] = amt

# --- Reinvestment ---
st.header("Reinvestment")
monthly_reinvest_ind = st.number_input("Indian Stocks & ETF monthly reinvest (INR)", value=25_000)

# --- Buffer & tax slabs ---
st.header("Other rules")
buffer_amt = st.number_input("FIRE buffer required at all times (INR)", value=5_000_000)
st.write("Income tax slabs (applied to rental + withdrawals as simplification): 0 up to 1,200,000; 20% between 1,200,000-2,000,000; 33% above 2,000,000.")

def income_tax_fn(income):
    if income <= 1_200_000:
        return 0.0
    if income <= 2_000_000:
        return (income - 1_200_000)*0.20
    return 800_000*0.20 + (income - 2_000_000)*0.33

# --- Simulation logic (same as earlier) ---
def apply_returns_fn(port):
    new = {}
    new['ind_bonds'] = port['ind_bonds'] * (1+r_ind_bonds)
    new['sbi_invest'] = port['sbi_invest'] * (1+r_ind_fd)
    new['ind_fd'] = port['ind_fd'] * (1+r_ind_fd)
    new['ind_mf'] = port['ind_mf'] * (1+r_ind_mf)
    new['ind_stocks'] = port['ind_stocks'] * (1+r_ind_stocks)
    new['us_stocks'] = port['us_stocks'] * (1+r_us_stocks)
    new['us_fd'] = port['us_fd'] * (1+r_us_fd)
    new['us_bonds'] = port['us_bonds'] * (1+r_us_bonds)
    return new

def simulate_fn(extra_topup=0.0):
    port = {
        'ind_bonds': ind_bonds,
        'sbi_invest': sbi_invest,
        'ind_fd': ind_fd,
        'ind_mf': ind_mf,
        'ind_stocks': ind_stocks,
        'us_stocks': us_stocks_usd*usd_to_inr,
        'us_fd': us_fd_usd*usd_to_inr,
        'us_bonds': us_bonds_usd*usd_to_inr
    }
    total_base = sum(port.values())
    alloc = {k: extra_topup*(port[k]/total_base) if total_base>0 else 0.0 for k in port.keys()}
    for k in port.keys():
        port[k] += alloc[k]
    years = list(range(start_year, start_year + (life_expectancy - start_age) + 1))
    rows = []
    for i, y in enumerate(years):
        age = start_age + i
        port = apply_returns_fn(port)
        # reinvest monthly into indian stocks
        port['ind_stocks'] += monthly_reinvest_ind*12
        # rental calculation
        if y <= 2035:
            rental_month = rental_upto_2035
        else:
            # after 2035 rental becomes rental_after_2035 then grows yearly by rental_increase
            years_after = y - 2036
            rental_month = rental_after_2035 * ((1+rental_increase)**max(0, years_after))
        rental_annual = rental_month * 12
        years_since = y - start_year
        living_annual = living_monthly*12 * ((1+inflation_ind)**years_since)
        travel = travel_annual * ((1+inflation_ind)**years_since)
        insurance = insurance_annual * ((1+inflation_ind)**years_since)
        house_rep = house_repair_annual * ((1+inflation_ind)**years_since)
        one_time = 0.0
        if y in sched:
            one_time += sched[y]
        if y in sched_usd:
            # inflate by US inflation from start and convert
            one_time += sched_usd[y] * ((1+inflation_us)**(y - start_year))*usd_to_inr
        total_exp = living_annual + travel + insurance + house_rep + one_time
        gross_withdraw = max(0.0, total_exp - rental_annual)
        taxable = rental_annual + gross_withdraw
        tax = income_tax_fn(taxable)
        rental_after_cover = max(0.0, rental_annual - max(0.0, total_exp - gross_withdraw))
        tax_remaining = max(0.0, tax - rental_after_cover)
        net_withdraw = gross_withdraw + tax_remaining
        total_port = sum(port.values())
        if net_withdraw>0 and total_port>0:
            for k in port.keys():
                port[k] -= net_withdraw*(port[k]/total_port)
        rows.append({
            'year': y,'age': age,'portfolio': sum(port.values()), 'rental_annual': rental_annual,
            'living_annual': living_annual,'travel': travel,'insurance': insurance,'house_repair': house_rep,
            'one_time': one_time,'total_exp': total_exp,'gross_withdraw': gross_withdraw,'tax': tax,'net_withdraw': net_withdraw,
            **{k: port[k] for k in port.keys()}
        })
    df = pd.DataFrame(rows)
    return df

# Run baseline
df0 = simulate_fn(extra_topup=0.0)
min_port0 = df0['portfolio'].min()
start_port = df0['portfolio'].iloc[0]  # after returns+reinvest step in model, but use initial sum below
start_port_sum = ind_bonds + sbi_invest + ind_fd + ind_mf + ind_stocks + us_stocks_usd*usd_to_inr + us_fd_usd*usd_to_inr + us_bonds_usd*usd_to_inr

st.subheader("Baseline summary (no extra top-up)")
st.write(f"Start portfolio (sum of given holdings): ₹{int(start_port_sum):,}")
st.write(f"Minimum portfolio during projection: ₹{int(min_port0):,}")
st.write(f"Buffer requirement: ₹{int(buffer_amt):,}")
if min_port0 >= buffer_amt:
    st.success("Baseline portfolio already stays above the buffer for the entire horizon.")
else:
    st.error("Baseline portfolio falls below the buffer — additional top-up required.")

# Find minimal top-up if needed
extra_needed = 0.0
if min_port0 < buffer_amt:
    lo, hi = 0.0, 50_000_000.0
    # expand hi until sufficient
    for _ in range(12):
        df_hi = simulate_fn(extra_topup=hi)
        if df_hi['portfolio'].min() >= buffer_amt:
            break
        hi *= 2
    for _ in range(50):
        mid = (lo+hi)/2
        df_mid = simulate_fn(extra_topup=mid)
        if df_mid['portfolio'].min() >= buffer_amt:
            hi = mid
        else:
            lo = mid
    extra_needed = hi
    df_final = simulate_fn(extra_topup=extra_needed)
else:
    df_final = df0
    extra_needed = 0.0

st.subheader("Result")
st.write(f"Minimal one-time top-up needed today (approx) to never fall below buffer: ₹{int(extra_needed):,}")
st.write("You can change assumptions and re-run using sliders and scheduled items above.")

# Show chart
plt.figure(figsize=(10,4))
plt.plot(df_final['year'], df_final['portfolio'], label='Portfolio')
plt.plot(df_final['year'], [buffer_amt]*len(df_final), label='Buffer')
plt.xlabel('Year'); plt.ylabel('INR'); plt.title('Portfolio vs Buffer'); plt.legend()
st.pyplot(plt.gcf())

# Yearly table
st.dataframe(df_final.style.format("{:,.0f}"), height=400)

# Download Excel
def to_excel_bytes(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Yearly')
        pd.DataFrame([{
            'start_portfolio': start_port_sum,
            'min_portfolio': int(df['portfolio'].min()),
            'buffer': int(buffer_amt),
            'extra_needed': int(extra_needed)
        }]).to_excel(writer, index=False, sheet_name='Summary')
    return output.getvalue()

excel_bytes = to_excel_bytes(df_final)
st.download_button("Download Excel", data=excel_bytes, file_name="fire_estimate.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
