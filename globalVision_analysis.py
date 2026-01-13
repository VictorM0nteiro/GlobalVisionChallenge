"""
GlobalVision Systems & Data Intern Take Home Challenge
=======================================================
Author: Victor Hugo Monteiro da Silva
Date: January 2026

This script analyzes Salesforce account and support case data to derive
business insights and actionable recommendations.
"""

import json
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sys

# Configure plot style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11

# =============================================================================
# PART 1: DATA EXPLORATION
# =============================================================================

def load_data():
    print("=" * 60)
    print("PART 1: DATA EXPLORATION")
    print("=" * 60)

    with open('accounts_anonymized.json', 'r') as f:
        accounts_data = json.load(f)

    with open('support_cases_anonymized.json', 'r') as f:
        cases_data = json.load(f)

    df_accounts = pd.DataFrame(accounts_data)
    df_cases = pd.DataFrame(cases_data)

    print(f"\n Accounts Dataset: {len(df_accounts)} records")
    print(f"   Columns: {list(df_accounts.columns)}")
    print(f"\n Support Cases Dataset: {len(df_cases)} records")
    print(f"   Columns: {list(df_cases.columns)}")

    print(f"\n Data Quality:")
    print(
        f"   - Cases without linked account: {df_cases['account_sfid'].isna().sum()} ({df_cases['account_sfid'].isna().mean() * 100:.1f}%)")
    print(f"   - Cases without close date: {df_cases['case_closed_date'].isna().sum()}")

    return df_accounts, df_cases

# =============================================================================
# PART 2: DATA PROCESSING WITH SQL
# =============================================================================

def process_data(df_accounts, df_cases):
    print("\n" + "=" * 60)
    print("PART 2: DATA PROCESSING WITH SQL")
    print("=" * 60)

    # Create SQLite database in memory
    conn = sqlite3.connect(':memory:')

    # Load data into SQL tables
    df_accounts.to_sql('accounts', conn, index=False, if_exists='replace')
    df_cases.to_sql('cases', conn, index=False, if_exists='replace')

    results = {}

    # SQL Query 1: Join accounts and cases, calculate resolution metrics
    query_joined = """
    SELECT 
        c.case_sfid,
        c.case_number,
        c.case_product,
        c.case_status,
        c.case_severity,
        c.case_priority,
        c.case_category,
        c.case_type,
        c.case_created_date,
        c.case_closed_date,
        a.account_name,
        a.account_country,
        a.account_industry,
        CASE 
            WHEN c.case_closed_date IS NOT NULL AND c.case_created_date IS NOT NULL
            THEN julianday(c.case_closed_date) - julianday(c.case_created_date)
            ELSE NULL
        END as resolution_days
    FROM cases c
    LEFT JOIN accounts a ON c.account_sfid = a.account_sfid
    """
    results['joined'] = pd.read_sql_query(query_joined, conn)
    print(f"\n Joined dataset: {len(results['joined'])} records")

    # SQL Query 2: Cases by Product (Top 5 main products)
    query_by_product = """
    SELECT 
        case_product,
        COUNT(*) as total_cases,
        SUM(CASE WHEN case_status = 'Closed' THEN 1 ELSE 0 END) as closed_cases,
        ROUND(SUM(CASE WHEN case_status = 'Closed' THEN 1.0 ELSE 0 END) / COUNT(*) * 100, 1) as closure_rate
    FROM cases
    WHERE case_product NOT IN ('Other', 'Not a Support Case')
    GROUP BY case_product
    ORDER BY total_cases DESC
    LIMIT 5
    """
    results['by_product'] = pd.read_sql_query(query_by_product, conn)
    print("\n📈 Top 5 Products by Case Volume:")
    print(results['by_product'].to_string(index=False))

    # SQL Query 3: Cases by Severity with Resolution Stats
    query_by_severity = """
    SELECT 
        case_severity,
        COUNT(*) as total_cases,
        SUM(CASE WHEN case_status = 'Closed' THEN 1 ELSE 0 END) as closed_cases,
        ROUND(AVG(
            CASE 
                WHEN case_closed_date IS NOT NULL 
                THEN julianday(case_closed_date) - julianday(case_created_date)
            END
        ), 2) as avg_resolution_days,
        ROUND(SUM(CASE WHEN case_status = 'Closed' THEN 1.0 ELSE 0 END) / COUNT(*) * 100, 1) as closure_rate
    FROM cases
    WHERE case_severity != 'Undefined'
    GROUP BY case_severity
    ORDER BY 
        CASE case_severity 
            WHEN 'Urgent' THEN 1 
            WHEN 'High' THEN 2 
            WHEN 'Medium' THEN 3 
            WHEN 'Low' THEN 4 
        END
    """
    results['by_severity'] = pd.read_sql_query(query_by_severity, conn)
    print("\n📈 Cases by Severity:")
    print(results['by_severity'].to_string(index=False))

    # SQL Query 4: Top Industries by Case Volume
    query_by_industry = """
    SELECT 
        a.account_industry,
        COUNT(c.case_sfid) as total_cases,
        COUNT(DISTINCT a.account_sfid) as unique_accounts,
        ROUND(COUNT(c.case_sfid) * 1.0 / COUNT(DISTINCT a.account_sfid), 1) as cases_per_account
    FROM cases c
    INNER JOIN accounts a ON c.account_sfid = a.account_sfid
    WHERE a.account_industry IS NOT NULL
    GROUP BY a.account_industry
    ORDER BY total_cases DESC
    LIMIT 8
    """
    results['by_industry'] = pd.read_sql_query(query_by_industry, conn)
    print("\n📈 Top Industries by Support Cases:")
    print(results['by_industry'].to_string(index=False))

    # SQL Query 5: Case Category Distribution
    query_by_category = """
    SELECT 
        case_category,
        COUNT(*) as total_cases,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM cases), 1) as percentage
    FROM cases
    WHERE case_category != 'Undefined'
    GROUP BY case_category
    ORDER BY total_cases DESC
    """
    results['by_category'] = pd.read_sql_query(query_by_category, conn)
    print("\n📈 Cases by Category:")
    print(results['by_category'].to_string(index=False))

    # SQL Query 6: Duplicate Rate Analysis
    query_duplicates = """
    SELECT 
        case_status,
        COUNT(*) as count,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM cases), 1) as percentage
    FROM cases
    GROUP BY case_status
    ORDER BY count DESC
    """
    results['by_status'] = pd.read_sql_query(query_duplicates, conn)
    print("\n📈 Case Status Distribution:")
    print(results['by_status'].to_string(index=False))

    conn.close()
    return results

# =============================================================================
# PART 3: DATA VISUALIZATION
# =============================================================================

def create_visualizations(data):
    print("\n" + "=" * 60)
    print("PART 3: DATA VISUALIZATION")
    print("=" * 60)

    # 1. Main Dashboard
    fig = plt.figure(figsize=(16, 14))
    fig.suptitle('GlobalVision Support Cases Analysis Dashboard', fontsize=16, fontweight='bold', y=0.98)

    # Plot 1: Products
    ax1 = fig.add_subplot(2, 2, 1)
    df = data['by_product']
    ax1.barh(df['case_product'], df['total_cases'], color='#3498db', alpha=0.8)
    ax1.set_xlabel('Number of Cases')
    ax1.set_title('Top 5 Products by Case Volume', fontweight='bold')
    ax1.invert_yaxis()
    for i, (cases, rate) in enumerate(zip(df['total_cases'], df['closure_rate'])):
        ax1.text(cases + 30, i, f'{rate:.0f}% closed', va='center', fontsize=10, color='#27ae60')

    # Plot 2: Severity
    ax2 = fig.add_subplot(2, 2, 2)
    df = data['by_severity']
    # Reordenar se necessário, mas o SQL já ordenou.
    colors_severity = ['#e74c3c', '#e67e22', '#f39c12', '#27ae60']
    bars2 = ax2.bar(df['case_severity'], df['total_cases'], color=colors_severity)
    ax2.set_xlabel('Severity Level')
    ax2.set_ylabel('Number of Cases')
    ax2.set_title('Case Distribution by Severity', fontweight='bold')
    for bar, days in zip(bars2, df['avg_resolution_days']):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2., height + 50,
                 f'{days:.1f} days', ha='center', va='bottom', fontsize=10, fontweight='bold')
    ax2.text(0.5, 0.95, 'Average Resolution Time', transform=ax2.transAxes,
             ha='center', fontsize=9, style='italic', color='gray')

    # Plot 3: Industry
    ax3 = fig.add_subplot(2, 2, 3)
    df = data['by_industry'].head(6)
    colors_ind = plt.cm.Blues(np.linspace(0.4, 0.9, len(df)))
    ax3.barh(df['account_industry'], df['cases_per_account'], color=colors_ind)
    ax3.set_xlabel('Cases per Account')
    ax3.set_title('Industry Support Intensity (Cases per Account)', fontweight='bold')
    ax3.invert_yaxis()
    for i, (cpa, total) in enumerate(zip(df['cases_per_account'], df['total_cases'])):
        ax3.text(cpa + 0.1, i, f'({total} total)', va='center', fontsize=9, color='gray')

    # Plot 4: Category (Horizontal Bar)
    ax4 = fig.add_subplot(2, 2, 4)
    df_sorted = data['by_category'].sort_values('total_cases', ascending=True)
    bars = ax4.barh(df_sorted['case_category'], df_sorted['total_cases'], color='#2ecc71')
    ax4.set_title('Case Category Distribution', fontweight='bold')
    ax4.set_xlabel('Number of Cases')
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)

    total_cases_cat = data['by_category']['total_cases'].sum()
    for bar in bars:
        width = bar.get_width()
        pct = (width / total_cases_cat) * 100
        ax4.text(width + (total_cases_cat * 0.02),
                 bar.get_y() + bar.get_height() / 2,
                 f'{int(width)} ({pct:.1f}%)',
                 va='center', fontweight='bold', fontsize=9)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig('dashboard.png', dpi=150, bbox_inches='tight', facecolor='white')
    print("\n Dashboard saved as 'dashboard.png'")

    # 2. Status Analysis Chart
    fig2, ax5 = plt.subplots(figsize=(10, 6))
    df = data['by_status'].head(7)
    status_colors = {'Closed': '#27ae60', 'Duplicate': '#e74c3c', 'New': '#3498db',
                     'Waiting On Customer': '#f39c12', 'Working': '#9b59b6',
                     'Sent_To_Dev': '#1abc9c', 'Other': '#95a5a6'}
    colors_status = [status_colors.get(s, '#95a5a6') for s in df['case_status']]
    bars5 = ax5.bar(df['case_status'], df['count'], color=colors_status)
    ax5.set_xlabel('Case Status')
    ax5.set_ylabel('Number of Cases')
    ax5.set_title('Case Status Distribution - High Duplicate Rate Identified', fontweight='bold')
    ax5.tick_params(axis='x', rotation=45)
    for bar, pct in zip(bars5, df['percentage']):
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width() / 2., height + 50,
                 f'{pct}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
    plt.tight_layout()
    plt.savefig('status_analysis.png', dpi=150, bbox_inches='tight', facecolor='white')
    print(" Status analysis saved as 'status_analysis.png'")

# =============================================================================
# PART 4: BUSINESS INSIGHTS AND RECOMMENDATIONS
# =============================================================================

def print_insights_and_recommendations():
    print("\n" + "=" * 60)
    print("PART 4: BUSINESS INSIGHTS & RECOMMENDATIONS")
    print("=" * 60)

    print("""
    ┌─────────────────────────────────────────────────────────────────────────┐
    │                           KEY INSIGHTS                                   │
    ├─────────────────────────────────────────────────────────────────────────┤
    │                                                                          │
    │  1. HIGH DUPLICATE RATE (20.1% of all cases)                             │
    │     - Over 2,000 cases are duplicates, indicating inefficiency           │
    │     - Customers may be resubmitting due to lack of status visibility     │
    │                                                                          │
    │  2. LICENSING DOMINATES SUPPORT (60% of defined categories)              │
    │     - License Activation is the #1 case type (2,963 cases)               │
    │     - Opportunity to automate license-related processes                  │
    │                                                                          │
    │  3. GVD PRODUCT HAS HIGHEST VOLUME (2,850 cases)                         │
    │     - Good closure rate (92%) but highest absolute volume                │
    │     - May indicate product complexity or documentation gaps              │
    │                                                                          │
    │  4. IT INDUSTRY = EXTREME SUPPORT INTENSITY                              │
    │     - 63.8 cases per account (10x higher than other industries!)         │
    │     - Only 29 accounts but 1,849 cases - requires investigation          │
    │                                                                          │
    │  5. EFFICIENT URGENT CASE HANDLING                                       │
    │     - Urgent cases resolved in 2.8 days average                          │
    │     - Shows effective prioritization system in place                     │
    │                                                                          │
    └─────────────────────────────────────────────────────────────────────────┘
    """)

    print("""
    ┌──────────────────────────────────────────────────────────────────────────┐
    │                     ACTIONABLE RECOMMENDATIONS                           │
    ├───────────────────────────────────────────────────────────────────────── ┤
    │                                                                          │
    │  RECOMMENDATION 1: Implement Self-Service License Portal                 │
    │  ─────────────────────────────────────────────────────────────────────   │
    │  • License Activation accounts for 30% of all cases                      │
    │  • Create automated license activation system                            │
    │  • Expected impact: Reduce support volume by 25-30%                      │
    │  • ROI: Lower support costs + faster customer onboarding                 │
    │                                                                          │
    │  RECOMMENDATION 2: Deploy Duplicate Detection & Customer Portal          │
    │  ─────────────────────────────────────────────────────────────────────   │
    │  • 20% duplicate rate suggests visibility issues                         │
    │  • Implement: Real-time case status tracking for customers               │
    │  • Add: AI-powered duplicate detection before case creation              │
    │  • Expected impact: Reduce duplicates by 80%, improve satisfaction       │
    │                                                                          │
    │  RECOMMENDATION 3: Investigate IT industry                               │
    │  ─────────────────────────────────────────────────────────────────────   │
    │  • 63.8 cases/account is a huge anomaly                                  │
    │                                                                          │
    └──────────────────────────────────────────────────────────────────────────┘
    """)

def main():
    original_stdout = sys.stdout
    log_file = open("globalVision_analysis_output.txt", "w", encoding="utf-8")

    try:
        sys.stdout = log_file

        df_accounts, df_cases = load_data()

        results = process_data(df_accounts, df_cases)

        create_visualizations(results)

        print_insights_and_recommendations()

    except Exception as e:
        sys.stdout = original_stdout
        print(f"\n CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if sys.stdout != original_stdout:
            sys.stdout = original_stdout
        log_file.close()
        print("\n Analysis complete! Generated files:")
        print("   - dashboard.png (main visualization)")
        print("   - status_analysis.png (duplicate rate analysis)")
        print("   - globalVision_analysis_output.txt (text report)")
        print("\n" + "=" * 60)

if __name__ == "__main__":
    main()