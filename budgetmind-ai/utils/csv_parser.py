"""
utils/csv_parser.py
────────────────────
Parses uploaded CSV expense files into a clean, normalised DataFrame.

Supported CSV formats:
  Standard:   Date, Category, Description, Amount
  Bank export: Date, Description, Debit, Credit (auto-detected)
  Minimal:    Category, Amount
"""

import io
import pandas as pd
import streamlit as st


# Category auto-detection keyword map
CATEGORY_KEYWORDS = {
    "Rent":          ["rent", "lease", "landlord", "housing", "mortgage"],
    "Groceries":     ["grocery", "groceries", "supermarket", "woolworths", "coles", "aldi", "walmart", "tesco"],
    "Dining":        ["restaurant", "cafe", "coffee", "mcdonalds", "starbucks", "uber eats", "doordash", "zomato", "kfc", "pizza"],
    "Transport":     ["uber", "lyft", "taxi", "bus", "train", "petrol", "fuel", "gas station", "parking", "transit"],
    "Utilities":     ["electricity", "water", "internet", "broadband", "phone", "mobile", "gas bill", "utility"],
    "Entertainment": ["netflix", "spotify", "cinema", "movie", "concert", "amazon prime", "hulu", "youtube premium"],
    "Healthcare":    ["pharmacy", "doctor", "hospital", "medical", "health", "gym", "fitness", "chemist"],
    "Shopping":      ["amazon", "ebay", "clothing", "shoes", "fashion", "zara", "h&m", "target"],
    "Education":     ["tuition", "course", "udemy", "coursera", "books", "school", "university"],
    "Subscriptions": ["subscription", "membership", "annual fee", "monthly fee", "insurance"],
    "Travel":        ["hotel", "airbnb", "flight", "airline", "booking.com", "airfare", "holiday", "vacation"],
    "Savings":       ["savings", "transfer", "deposit", "investment"],
}


def auto_categorise(description: str) -> str:
    """Guess category from description keywords."""
    desc_lower = str(description).lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in desc_lower for kw in keywords):
            return category
    return "Other"


def parse_expenses(uploaded_file) -> pd.DataFrame | None:
    """
    Parse an uploaded CSV file into a standardised expense DataFrame.

    Expected output columns:
        Date        (datetime or string)
        Category    (string)
        Description (string)
        Amount      (float, positive = expense)

    Returns None and shows a Streamlit error on parse failure.
    """
    try:
        content = uploaded_file.read()
        df = pd.read_csv(io.BytesIO(content))
        df.columns = df.columns.str.strip().str.title()

        # ── Detect Amount column ──────────────────────────────────────────────
        amount_col = None
        for col in ["Amount", "Debit", "Spent", "Expense", "Cost", "Price", "Value"]:
            if col in df.columns:
                amount_col = col
                break

        if amount_col is None:
            # Try numeric columns
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            if numeric_cols:
                amount_col = numeric_cols[0]
            else:
                st.error("❌ Could not find an Amount column in your CSV.")
                return None

        # Clean and convert amount
        df[amount_col] = (
            df[amount_col]
            .astype(str)
            .str.replace(r"[$,\s]", "", regex=True)
            .str.replace(r"\((.+)\)", r"-\1", regex=True)   # (100) → -100
        )
        df[amount_col] = pd.to_numeric(df[amount_col], errors="coerce").abs()
        df = df.dropna(subset=[amount_col])
        df = df[df[amount_col] > 0]

        # ── Detect Date column ────────────────────────────────────────────────
        date_col = next((c for c in ["Date", "Transaction Date", "Posted Date", "Time"] if c in df.columns), None)
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce", dayfirst=True)

        # ── Detect Description column ─────────────────────────────────────────
        desc_col = next(
            (c for c in ["Description", "Merchant", "Payee", "Details", "Narration", "Reference"] if c in df.columns),
            None
        )

        # ── Detect or create Category column ─────────────────────────────────
        if "Category" in df.columns:
            # Fill missing categories using auto-detection
            mask = df["Category"].isna() | (df["Category"].astype(str).str.strip() == "")
            if desc_col and mask.any():
                df.loc[mask, "Category"] = df.loc[mask, desc_col].apply(auto_categorise)
        elif desc_col:
            df["Category"] = df[desc_col].apply(auto_categorise)
        else:
            df["Category"] = "Uncategorised"

        # ── Build clean output DataFrame ──────────────────────────────────────
        out = pd.DataFrame()
        out["Date"]        = df[date_col].dt.strftime("%Y-%m-%d") if date_col else "N/A"
        out["Category"]    = df["Category"].astype(str).str.strip().str.title()
        out["Description"] = df[desc_col].astype(str).str[:60] if desc_col else "—"
        out["Amount"]      = df[amount_col].round(2)

        out = out.sort_values("Amount", ascending=False).reset_index(drop=True)
        return out

    except Exception as e:
        st.error(f"❌ Failed to parse CSV: {str(e)}\n\nMake sure your file has columns like: Date, Category, Description, Amount")
        return None


def get_sample_csv() -> str:
    """Returns a sample CSV string for users to download as a template."""
    return """Date,Category,Description,Amount
2024-01-01,Rent,Monthly rent payment,950.00
2024-01-02,Groceries,Woolworths weekly shop,120.50
2024-01-03,Transport,Monthly bus pass,85.00
2024-01-05,Dining,Restaurant dinner,45.00
2024-01-07,Utilities,Electricity bill,95.00
2024-01-08,Entertainment,Netflix subscription,17.99
2024-01-10,Healthcare,Gym membership,35.00
2024-01-12,Groceries,Coles grocery run,88.30
2024-01-14,Dining,Coffee shop,12.50
2024-01-15,Shopping,Online shopping,65.00
2024-01-18,Subscriptions,Spotify premium,11.99
2024-01-20,Transport,Uber ride,18.00
2024-01-22,Dining,Takeaway dinner,28.00
2024-01-25,Groceries,Aldi shop,55.00
2024-01-28,Utilities,Internet bill,69.00
2024-01-30,Entertainment,Movie tickets,30.00
"""
