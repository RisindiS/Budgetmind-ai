from typing import Dict, Optional
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun


@tool
def BudgetAnalyser(income: float, expenses: Dict[str, float]) -> str:
    """Analyses income vs expenses and gives a full budget breakdown.
    Args:
        income: Monthly income in dollars.
        expenses: Dictionary of category names to amounts e.g. {"Rent": 900, "Food": 400}.
    """
    if income <= 0:
        return "Please provide a valid monthly income."

    total = sum(expenses.values())
    remaining = income - total
    rate = (remaining / income) * 100

    lines = [
        "📊 Budget Analysis\n",
        f"💵 Income:    ${income:,.2f}",
        f"🛒 Spent:     ${total:,.2f}",
        f"💰 Remaining: ${remaining:,.2f} ({rate:.1f}%)\n",
        "Breakdown:"
    ]
    for cat, amt in sorted(expenses.items(), key=lambda x: x[1], reverse=True):
        pct = amt / income * 100
        lines.append(f"  {cat}: ${amt:,.2f} ({pct:.1f}%)")

    needs = income * 0.50
    wants = income * 0.30
    savings = income * 0.20
    lines.append(f"\n📐 50/30/20 Rule: Needs=${needs:,.0f} | Wants=${wants:,.0f} | Savings=${savings:,.0f}")

    if rate >= 20:
        lines.append("✅ Excellent! You are saving over 20%!")
    elif rate > 0:
        shortfall = income * 0.20 - remaining
        lines.append(f"⚠️ Try to cut ${shortfall:,.2f}/month to reach 20% savings.")
    else:
        lines.append("🚨 You are spending more than you earn! Urgent action needed.")

    return "\n".join(lines)


@tool
def SavingsPlanner(
    income: float,
    monthly_savings: float,
    goal_amount: float,
    goal_name: Optional[str] = "My Goal"
) -> str:
    """Creates a personalised savings plan with milestones and timeline.
    Args:
        income: Monthly income in dollars.
        monthly_savings: Amount saved per month in dollars.
        goal_amount: Target savings goal in dollars.
        goal_name: Name of the savings goal e.g. 'Emergency Fund'.
    """
    if monthly_savings <= 0 or goal_amount <= 0:
        return "Please provide valid savings and goal amounts."

    months = goal_amount / monthly_savings
    weekly = monthly_savings / 4.33
    rate = monthly_savings / income * 100 if income > 0 else 0

    lines = [
        f"🎯 Savings Plan: {goal_name}\n",
        f"💰 Goal:            ${goal_amount:,.2f}",
        f"📅 Monthly savings: ${monthly_savings:,.2f} ({rate:.1f}% of income)",
        f"📆 Weekly savings:  ${weekly:,.2f}",
        f"\n⏱️ Time to reach goal: {months:.1f} months",
        "\n🗺️ Milestones:"
    ]
    for pct, emoji in [(0.25, "🥉"), (0.5, "🥈"), (0.75, "🥇"), (1.0, "🏆")]:
        lines.append(f"  {emoji} {int(pct*100)}% = ${goal_amount*pct:,.2f} → Month {goal_amount*pct/monthly_savings:.1f}")

    lines.append(f"\n✅ Tip: Automate your ${monthly_savings:,.2f} transfer on payday!")
    return "\n".join(lines)


@tool
def SpendingAlertCheck(income: float, expenses: Dict[str, float]) -> str:
    """Checks each spending category against healthy budget benchmarks and flags overspending.
    Args:
        income: Monthly income in dollars.
        expenses: Dictionary of category names to amounts e.g. {"Rent": 900, "Food": 400}.
    """
    LIMITS = {
        "rent": 0.30, "housing": 0.30, "food": 0.15, "groceries": 0.12,
        "transport": 0.15, "entertainment": 0.10, "subscriptions": 0.05, "shopping": 0.10
    }

    alerts, ok = [], []
    for cat, amt in expenses.items():
        key = next((k for k in LIMITS if k in cat.lower()), None)
        if key:
            pct = amt / income
            if pct > LIMITS[key]:
                alerts.append(f"🚨 {cat}: ${amt:,.2f} ({pct*100:.1f}%) exceeds {LIMITS[key]*100:.0f}% limit")
            else:
                ok.append(f"✅ {cat}: ${amt:,.2f} — within budget")

    result = ["⚡ Spending Alert Check\n"]
    if alerts:
        result += ["🔴 Overspending:"] + alerts
    else:
        result.append("✅ No overspending detected!")
    if ok:
        result += ["\n🟢 Within Budget:"] + ok
    result.append("\n💡 Tip: Reduce each overspent category by 10% next month!")
    return "\n".join(result)


@tool
def FinanceTips(category: str) -> str:
    """Returns actionable financial tips for a given topic.
    Args:
        category: Topic keyword — one of: saving, budgeting, investing, debt, emergency.
    """
    tips = {
        "saving": [
            "💰 Pay yourself first — automate savings on payday",
            "🏦 Use a High-Yield Savings Account (4-5% APY)",
            "☕ Cutting $5/day on coffee = $1,800/year saved",
            "📱 Cancel unused subscriptions every month",
        ],
        "budget": [
            "📊 Use the 50/30/20 rule: 50% needs, 30% wants, 20% savings",
            "📱 Track every expense for 30 days to find leaks",
            "📅 Do a weekly 10-minute money review",
        ],
        "invest": [
            "📈 Start with S&P 500 index funds (avg 10% annual return)",
            "🔄 Compound interest doubles money every 7 years at 10%",
            "⏰ Time in market beats timing the market",
        ],
        "debt": [
            "⚡ Pay highest-interest debt first (avalanche method)",
            "💳 Credit card debt at 20%+ is a financial emergency",
            "📞 Call creditors — they often reduce rates if you ask",
        ],
        "emergency": [
            "🛡️ Build 3-6 months of expenses as an emergency fund",
            "🎯 Start with just $1,000 — it prevents most crises",
            "🏦 Keep it in a separate savings account",
        ],
    }
    cat = category.lower()
    matched = []
    for key, vals in tips.items():
        if key in cat or cat in key:
            matched.extend(vals)
    if not matched:
        matched = tips["budget"] + tips["saving"]

    result = [f"💡 Finance Tips: {category.title()}\n"]
    result.extend([f"{i+1}. {t}" for i, t in enumerate(matched[:6])])
    result.append("\n🌟 Small consistent actions beat occasional big moves!")
    return "\n".join(result)


@tool
def InvestmentAdvisor(
    income: float,
    monthly_surplus: float,
    risk_tolerance: str = "medium",
    age: int = 30
) -> str:
    """Gives personalised investment advice based on risk profile and surplus income.
    Args:
        income: Monthly income in dollars.
        monthly_surplus: Amount available to invest each month.
        risk_tolerance: Risk level — 'low', 'medium', or 'high'.
        age: Investor's age in years.
    """
    profiles = {
        "low":    {"stocks": 40, "bonds": 50, "cash": 10},
        "medium": {"stocks": max(10, 110 - age), "bonds": min(80, age), "cash": 10},
        "high":   {"stocks": min(90, 120 - age), "bonds": max(5, age - 20), "cash": 5},
    }
    risk = risk_tolerance.lower()
    p = profiles.get(risk, profiles["medium"])
    inv = monthly_surplus * 0.7
    fv = inv * 12 * (((1 + 0.08) ** 10 - 1) / 0.08)

    lines = [
        f"📈 Investment Strategy: {risk.title()} Risk\n",
        f"💵 Monthly to invest: ${inv:,.2f}",
        f"\n🗂️ Allocation:",
        f"  📊 Stocks: {p['stocks']}% → ${inv * p['stocks']/100:,.2f}/month",
        f"  🏛️ Bonds:  {p['bonds']}% → ${inv * p['bonds']/100:,.2f}/month",
        f"  💵 Cash:   {p['cash']}% → ${inv * p['cash']/100:,.2f}/month",
    ]
    if risk == "low":
        lines.append("\n📌 Suggested: BND (bonds), HYSA, I-Bonds, TIPS")
    elif risk == "medium":
        lines.append("\n📌 Suggested: VOO (S&P500), VTI, VXUS, BND")
    else:
        lines.append("\n📌 Suggested: QQQ, VGT, growth stocks, REITs")

    lines.append(f"\n💹 10-Year Projection (8% return): ${fv:,.2f}")
    lines.append("⚠️ Educational only — consult a financial advisor for personalised planning.")
    return "\n".join(lines)


_search = DuckDuckGoSearchRun()


@tool
def FinanceNewsSearch(query: str) -> str:
    """Searches the web for current financial news, interest rates, or market data.
    Args:
        query: Search query string e.g. 'Sri Lanka inflation rate 2025'.
    """
    return _search.run(query)


def get_tools():
    return [BudgetAnalyser, SavingsPlanner, SpendingAlertCheck, FinanceTips, InvestmentAdvisor, FinanceNewsSearch]