import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import StrMethodFormatter

df = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])

# --- Exercise 1 ---
by_region = df.groupby('region')['revenue'].sum().reset_index()
by_region = by_region.sort_values('revenue', ascending=False)
print(by_region)

# Highlight the top region and keep the rest gray so the answer stands out.
# "Unknown" is the orders with no region from Lab 14.
colors = ['#1f77b4'] + ['#b0b0b0'] * (len(by_region) - 1)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(by_region['region'], by_region['revenue'], color=colors)
ax.bar_label(bars, labels=[f"${v:,.0f}" for v in by_region['revenue']], padding=3)
ax.set_title('Total Revenue by Region, 2025')
ax.set_xlabel('Region')
ax.set_ylabel('Total Revenue')
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
fig.tight_layout()
fig.savefig('charts/q1_revenue_by_region.png', dpi=150)
plt.close(fig)

top = by_region.iloc[0]
named = by_region[by_region['region'] != 'Unknown']
above = (top['revenue'] - named['revenue'].mean()) / named['revenue'].mean() * 100
print(f"{top['region']} is the top region with ${top['revenue']:,.2f} in revenue, {above:.0f}% above the average of the four named regions.")
# South is the top region with $610,185.68 in revenue, 29% above the average of the four named regions.

# --- Exercise 2 ---
df['month'] = df['order_date'].dt.month
by_month = df.groupby('month')['revenue'].sum()
print(by_month)
# 65 orders have no usable date (from Lab 14), so they aren't in any month.

month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(by_month.index, by_month.values, marker='o', color='#1f77b4')
ax.axhline(by_month.mean(), color='#b0b0b0', linestyle='--', label=f"Monthly average (${by_month.mean():,.0f})")
ax.set_xticks(range(1, 13), month_names)
ax.set_title('Monthly Revenue, 2025')
ax.set_xlabel('Month')
ax.set_ylabel('Total Revenue')
ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.legend()
fig.tight_layout()
fig.savefig('charts/q2_monthly_trend.png', dpi=150)
plt.close(fig)

peak = int(by_month.idxmax())
peak_above = (by_month.max() - by_month.mean()) / by_month.mean() * 100
peak_name = pd.Timestamp(2025, peak, 1).strftime('%B')
print(f"{peak_name} is the peak month with ${by_month.max():,.2f}, {peak_above:.1f}% above the monthly average.")
# December is the peak month with $200,429.03 in revenue, 25.9% above the monthly average of $159,228.
