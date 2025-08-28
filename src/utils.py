from typing import List, Dict, Any
from pathlib import Path
import pandas as pd
import json


def calculate_dso(invoices_df: pd.DataFrame) -> float:
    """
    Calculates Days Sales Outstanding (DSO) from an invoices dataframe.
    Formula: (Total Accounts Receivable / Total Sales) * 365
    """
    # Assumption: Accounts Receivable is the sum of all 'Overdue' and 'Outstanding' invoices.
    ar_filter = invoices_df['status'].isin(['Overdue', 'Outstanding'])
    total_ar = invoices_df.loc[ar_filter, 'invoice_amount'].sum()

    # Assumption: Total Sales for the period is a value in the dataframe.
    # We take the first value as it should be consistent for the period.
    total_sales = invoices_df['total_sales_period'].iloc[0]

    if total_sales == 0:
        return 0.0

    dso = (total_ar / total_sales) * 365
    return round(dso, 2)


def load_kpi_descriptions(file_path: str = "src/data/value_driver_tree.json") -> List[Dict[str, Any]]:
    """
    Loads the KPI knowledge base from a JSON file.
    """
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
            return data.get("financial_kpis", [])
    except FileNotFoundError:
        # Silently return empty list if file is not found
        return []
    except json.JSONDecodeError:
        # Silently return empty list if JSON is invalid
        return []


def load_dunning_data() -> pd.DataFrame:
    """Loads and merges customer and invoice data using robust paths."""
    customers_path = Path("src/data/customers.csv")
    invoices_path = Path("src/data/invoices_month1.csv")

    customers_df = pd.read_csv(customers_path)
    invoices_df = pd.read_csv(invoices_path)
    merged_df = pd.merge(invoices_df, customers_df,
                         on="company_id", how="left")
    return merged_df


def identify_dunnable_invoices(df: pd.DataFrame) -> pd.DataFrame:
    """Identifies invoices that are overdue and NOT in dispute."""
    df['dispute_status'] = df['dispute_status'].fillna('None')

    dunnable_filter = (df['status'] == 'Overdue') & (
        df['dispute_status'] == 'None')
    return df[dunnable_filter]


def _to_datetime(df, column):
    """Convert a column to datetime with error handling."""
    return pd.to_datetime(df[column], errors='coerce')


def calculate_all_kpis(invoices_df: pd.DataFrame):
    """Calculates a dictionary of all relevant KPIs from an invoices dataframe."""
    kpis = {}

    # 1. Calculate DSO
    ar_filter = invoices_df['status'].isin(['Overdue', 'Outstanding'])
    total_ar = invoices_df.loc[ar_filter, 'invoice_amount'].sum()
    total_sales = invoices_df['total_sales_period'].iloc[0] if not invoices_df.empty else 0
    kpis['DSO'] = float(round((total_ar / total_sales) *
                        365, 2)) if total_sales > 0 else 0.0

    # 2. Calculate Dispute Backlog Value
    dispute_filter = invoices_df['dispute_status'] != 'None'
    kpis['DISPUTE_BACKLOG_VALUE'] = int(
        round(invoices_df.loc[dispute_filter, 'invoice_amount'].sum(), 2))

    # 3. Calculate DRCT and Average Payment Time for Overdue
    paid_df = invoices_df[invoices_df['status'] == 'Paid'].copy()
    paid_df['payment_date'] = _to_datetime(paid_df, 'payment_date')

    # DRCT
    disputed_paid = paid_df[paid_df['dispute_start_date'].notna()].copy()
    disputed_paid['dispute_start_date'] = _to_datetime(
        disputed_paid, 'dispute_start_date')
    if not disputed_paid.empty:
        disputed_paid['resolution_days'] = (
            disputed_paid['payment_date'] - disputed_paid['dispute_start_date']).dt.days
        kpis['DRCT'] = float(round(disputed_paid['resolution_days'].mean(), 2))
    else:
        kpis['DRCT'] = 0.0

    # Average Payment Time for Overdue
    overdue_paid = paid_df[paid_df['days_overdue'] > 0].copy()
    overdue_paid['due_date'] = _to_datetime(overdue_paid, 'due_date')
    if not overdue_paid.empty:
        overdue_paid['payment_lag_days'] = (
            overdue_paid['payment_date'] - overdue_paid['due_date']).dt.days
        kpis['AVG_PAYMENT_TIME_OVERDUE'] = float(
            round(overdue_paid['payment_lag_days'].mean(), 2))
    else:
        kpis['AVG_PAYMENT_TIME_OVERDUE'] = 0.0

    return kpis


def load_dispute_data() -> pd.DataFrame:
    """Loads and merges customer, invoice, and expert knowledge data."""
    customers_path = Path("src/data/customers.csv")
    invoices_path = Path("src/data/invoices_month1.csv")
    expert_path = Path("src/data/expert_knowledge.csv")

    customers_df = pd.read_csv(customers_path)
    invoices_df = pd.read_csv(invoices_path)
    expert_df = pd.read_csv(expert_path)

    merged_df = pd.merge(invoices_df, customers_df,
                         on="company_id", how="left")
    # Use a left merge on invoice_id to keep all disputes, even those without expert knowledge
    final_df = pd.merge(merged_df, expert_df, on="invoice_id", how="left")

    return final_df


def identify_disputed_invoices(df: pd.DataFrame) -> pd.DataFrame:
    """Identifies invoices that are currently in dispute."""
    df['dispute_status'] = df['dispute_status'].fillna('None')
    dispute_filter = (df['status'] == 'Overdue') & (
        df['dispute_status'] != 'None')
    return df[dispute_filter]
