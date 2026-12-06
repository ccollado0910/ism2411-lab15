# Self Assessment Questions
# Q1: Q1, Q2 and Q4 pass the 10-second test. The top region is the only colored bar, the
# average line on Q2 shows which months are above normal, and Q4 is sorted with the numbers
# on the bars. Q3 is the weakest: almost every order falls in one tall bar, so someone new
# might miss that the data is skewed. The mean and median lines help, but a title that
# states the finding, like "Most orders are small; a few big ones pull the mean up", would
# make it clearer.
# Q2: South drove $610,186 in revenue in 2025, which is 29% above the average of the four
# named regions ($474,613). December was the peak month at $200,429, which is 25.9% above
# the monthly average of $159,228. The median order is $145 while the mean is $413, almost 3
# times higher, because a few very large orders skew the distribution to the right.
# Q3: The hardest part was the decisions carried over from Lab 14. The "Unknown" region
# shows up as its own bar, and 65 orders with no usable date are left out of the monthly
# chart, so I had to decide how to show them and explain it. For the capstone I want to
# decide how to handle missing values before I start making charts, not after.

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import StrMethodFormatter

df = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])

# ==========================================================================
# Q1: Revenue by Region (Exercise 1)
# Business question: Which region brings in the most revenue?
# ==========================================================================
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

# ==========================================================================
# Q2: Monthly Revenue Trend (Exercise 2)
# Business question: Which months are busiest, so we can plan inventory and staff?
# ==========================================================================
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

# ==========================================================================
# Q3: Order Size Distribution (Exercises 3 and 5)
# Business question: What does a typical order look like, and should we report
# the mean or the median order size?
# ==========================================================================
median_order = df['revenue'].median()
mean_order = df['revenue'].mean()
print(f"Median order: ${median_order:,.2f}")
print(f"Mean order: ${mean_order:,.2f}")

# Exercise 5: this chart started as matplotlib, ax.hist(df['revenue'], bins=20), and
# I replaced it with the Seaborn version below.
# Difference: sns.histplot takes the DataFrame and the column name instead of a Series, and
# it styles the bars for me (lighter fill with outlines) with no extra code. It also has a
# kde=True option for a smooth curve, but I left it off: on data this skewed the curve
# peaked near 7,000 on a "Number of Orders" axis when there are only about 4,700 orders.
fig, ax = plt.subplots(figsize=(9, 5))
sns.histplot(data=df, x='revenue', bins=20, color='#1f77b4', ax=ax)
ax.axvline(median_order, color='#2ca02c', linestyle='--', label=f"Median (${median_order:,.0f})")
ax.axvline(mean_order, color='#d62728', linestyle='--', label=f"Mean (${mean_order:,.0f})")
ax.set_title('Distribution of Order Size (Revenue per Order)')
ax.set_xlabel('Revenue per Order')
ax.set_ylabel('Number of Orders')
ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.legend()
fig.tight_layout()
fig.savefig('charts/q3_order_distribution.png', dpi=150)
plt.close(fig)
# The distribution is right-skewed: most orders are small, but a few very large ones pull
# the mean ($413) almost three times higher than the median ($145), so an analyst should
# use the median to describe a typical order and the mean only for total-revenue math.

# ==========================================================================
# Q4: Revenue by Product Category (Exercise 4, my own question)
# Business question: Which product categories bring in the most revenue, and is
# that from selling a lot of orders or from selling expensive items?
# ==========================================================================
# Chart type: a horizontal bar chart, because I'm comparing one number across 8 categories
# with long names, and sorting the bars makes the ranking easy to read. The order count
# on each bar shows whether the revenue comes from volume or from price.
by_category = df.groupby('product_category').agg(
    revenue=('revenue', 'sum'),
    orders=('revenue', 'count'),
).sort_values('revenue')

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(by_category.index, by_category['revenue'], color='#1f77b4')
ax.bar_label(bars, labels=[f"${r:,.0f}  ({o} orders)" for r, o in zip(by_category['revenue'], by_category['orders'])], padding=3)
ax.set_title('Revenue by Product Category, 2025')
ax.set_xlabel('Total Revenue')
ax.set_ylabel('Product Category')
ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
ax.set_xlim(0, by_category['revenue'].max() * 1.35)
fig.tight_layout()
fig.savefig('charts/q4_custom.png', dpi=150)
plt.close(fig)

top_cat = by_category.index[-1]
share = by_category['revenue'].iloc[-1] / by_category['revenue'].sum() * 100
print(f"{top_cat} brings in ${by_category['revenue'].iloc[-1]:,.2f} ({share:.0f}% of revenue) from only {by_category['orders'].iloc[-1]} orders.")
# Electronics brings in $627,982.77, 32% of all revenue, from only 577 orders, while Office
# Supplies has the most orders (914) but only $125,652.81. Price matters more than volume here.

# ==========================================================================
# Region Summary (Exercise 6)
# Business question: Does the top region win on number of orders or on order size?
# ==========================================================================
region_summary = df.groupby('region').agg(
    total_revenue=('revenue', 'sum'),
    order_count=('revenue', 'count'),
)
region_summary['avg_order_value'] = region_summary['total_revenue'] / region_summary['order_count']
print(region_summary.sort_values('total_revenue', ascending=False))
# South has the most orders (1,465). North has the highest average order value ($459.07),
# even though South has more total revenue. South wins on volume, North on order size.
