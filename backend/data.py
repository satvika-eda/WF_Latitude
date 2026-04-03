"""
Mock data for Latitude — 8 customers, each with 90 days of transactions
and a pre-computed friction event.

Reference date: 2026-04-02 (today)
"""
from datetime import date, timedelta
from typing import List, Dict
import copy

TODAY = date(2026, 4, 2)


def d(days_ago: int) -> str:
    return (TODAY - timedelta(days=days_ago)).isoformat()


def upcoming(days: int) -> str:
    return (TODAY + timedelta(days=days)).isoformat()


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------
CUSTOMERS = [
    {
        "id": "cust_001",
        "name": "Maria Santos",
        "age": 31,
        "segment": "retail",
        "account_age_years": 4.2,
        "trust_score": 71.0,
        "trust_direction": "stable",
        "products": ["Checking", "Savings"],
        "account_standing": "Good standing",
        "recent_history_summary": "Consistent bi-weekly payroll customer with stable spending. No prior hardship requests or overdraft events.",
        "current_balance": 820.0,
        "monthly_income": 2800.0,
    },
    {
        "id": "cust_002",
        "name": "James Okafor",
        "age": 45,
        "segment": "premier",
        "account_age_years": 9.1,
        "trust_score": 88.0,
        "trust_direction": "declining",
        "products": ["Premier Checking", "Savings", "Mortgage", "Investment Account"],
        "account_standing": "Premier — Excellent history",
        "recent_history_summary": "Long-tenured premier customer with strong asset base. Six-week income gap detected — likely job transition. Mortgage payment history spotless.",
        "current_balance": 4200.0,
        "monthly_income": 6500.0,
    },
    {
        "id": "cust_003",
        "name": "Priya Mehta",
        "age": 28,
        "segment": "retail",
        "account_age_years": 2.3,
        "trust_score": 66.0,
        "trust_direction": "declining",
        "products": ["Checking", "Savings"],
        "account_standing": "Good standing",
        "recent_history_summary": "Stable salaried customer with consistent direct deposits. Recent $4,200 medical charge has depleted savings reserves.",
        "current_balance": 780.0,
        "monthly_income": 3200.0,
    },
    {
        "id": "cust_004",
        "name": "Robert Tan",
        "age": 62,
        "segment": "premier",
        "account_age_years": 12.7,
        "trust_score": 82.0,
        "trust_direction": "declining",
        "products": ["Premier Checking", "Savings", "Investment Account", "Home Equity Line"],
        "account_standing": "Premier — Long-standing relationship",
        "recent_history_summary": "12-year premier customer. Escalating medical spend and recurring caregiver transfers indicate health-related financial stress. Balance declining steadily.",
        "current_balance": 6200.0,
        "monthly_income": 7800.0,
    },
    {
        "id": "cust_005",
        "name": "Aisha Williams",
        "age": 34,
        "segment": "retail",
        "account_age_years": 3.0,
        "trust_score": 48.0,
        "trust_direction": "declining",
        "products": ["Checking"],
        "account_standing": "Needs attention — recent fee activity",
        "recent_history_summary": "Gig economy worker with irregular income deposits. Four overdraft fees in the last 12 days. High balance volatility consistent with variable income.",
        "current_balance": -42.0,
        "monthly_income": 2400.0,
    },
    {
        "id": "cust_006",
        "name": "Carlos Rivera",
        "age": 39,
        "segment": "small_business",
        "account_age_years": 8.4,
        "trust_score": 79.0,
        "trust_direction": "stable",
        "products": ["Business Checking", "Business Savings", "Business Line of Credit"],
        "account_standing": "Good standing — Premier business relationship",
        "recent_history_summary": "8-year small business customer. Client invoice payment delayed 18 days. Employee payroll processing window at risk.",
        "current_balance": 3100.0,
        "monthly_income": 18000.0,
    },
    {
        "id": "cust_007",
        "name": "Emily Chen",
        "age": 26,
        "segment": "retail",
        "account_age_years": 1.1,
        "trust_score": 55.0,
        "trust_direction": "stable",
        "products": ["Checking", "Student Account"],
        "account_standing": "Fair — monitoring recommended",
        "recent_history_summary": "Newer customer with recurring near-zero balance at autopay dates. Student loan and rent autopay compete on the same date each month, third consecutive month.",
        "current_balance": 310.0,
        "monthly_income": 2100.0,
    },
    {
        "id": "cust_008",
        "name": "David Park",
        "age": 51,
        "segment": "premier",
        "account_age_years": 14.3,
        "trust_score": 94.0,
        "trust_direction": "stable",
        "products": ["Premier Checking", "Savings", "Investment Account", "Mortgage", "CD (18-month)"],
        "account_standing": "Premier — Exemplary history",
        "recent_history_summary": "14-year premier customer. Sudden cessation of $14,000/month payroll deposits 22 days ago. Large savings cushion present. No distress indicators — likely planned retirement or transition.",
        "current_balance": 81265.0,
        "monthly_income": 14000.0,
    },
]

CUSTOMERS_BY_ID = {c["id"]: c for c in CUSTOMERS}


# ---------------------------------------------------------------------------
# Transaction generators
# ---------------------------------------------------------------------------
_tx_id_counter = [0]

def tx(customer_id: str, date_str: str, merchant: str, category: str,
       amount: float, balance_after: float, is_anomaly: bool = False,
       anomaly_type: str = None, notes: str = None) -> dict:
    _tx_id_counter[0] += 1
    return {
        "id": f"tx_{_tx_id_counter[0]:05d}",
        "customer_id": customer_id,
        "date": date_str,
        "merchant": merchant,
        "category": category,
        "amount": amount,
        "balance_after": balance_after,
        "is_anomaly": is_anomaly,
        "anomaly_type": anomaly_type,
        "notes": notes,
    }


# ---------------------------------------------------------------------------
# Maria Santos — Timing Mismatch
# Payroll bi-weekly (Fridays), last one 3 days late. Rent due tomorrow Apr 3.
# ---------------------------------------------------------------------------
_maria_txs = [
    # January payroll + expenses
    tx("cust_001", d(90), "Opening Balance", "balance", 0.0, 2140.0),
    tx("cust_001", d(89), "Employer Direct Deposit", "payroll", 2800.0, 4940.0),
    tx("cust_001", d(89), "SF Rent — Autopay", "rent", -1400.0, 3540.0),
    tx("cust_001", d(88), "PG&E Electric", "utilities", -87.0, 3453.0),
    tx("cust_001", d(86), "Safeway", "groceries", -64.0, 3389.0),
    tx("cust_001", d(84), "AT&T Mobile", "utilities", -55.0, 3334.0),
    tx("cust_001", d(83), "Peet's Coffee", "dining", -12.0, 3322.0),
    tx("cust_001", d(81), "Target", "shopping", -43.0, 3279.0),
    tx("cust_001", d(79), "Netflix", "subscriptions", -18.0, 3261.0),
    tx("cust_001", d(76), "Whole Foods", "groceries", -72.0, 3189.0),
    tx("cust_001", d(75), "Employer Direct Deposit", "payroll", 2800.0, 5989.0),
    tx("cust_001", d(74), "Gas Station", "gas", -52.0, 5937.0),
    tx("cust_001", d(72), "Restaurant", "dining", -34.0, 5903.0),
    tx("cust_001", d(70), "Safeway", "groceries", -58.0, 5845.0),
    tx("cust_001", d(68), "Amazon", "shopping", -29.0, 5816.0),
    tx("cust_001", d(66), "Hulu", "subscriptions", -8.0, 5808.0),
    tx("cust_001", d(64), "Walgreens", "shopping", -22.0, 5786.0),
    # February
    tx("cust_001", d(62), "Employer Direct Deposit", "payroll", 2800.0, 8586.0),
    tx("cust_001", d(62), "SF Rent — Autopay", "rent", -1400.0, 7186.0),
    tx("cust_001", d(61), "PG&E Electric", "utilities", -91.0, 7095.0),
    tx("cust_001", d(59), "Whole Foods", "groceries", -67.0, 7028.0),
    tx("cust_001", d(57), "AT&T Mobile", "utilities", -55.0, 6973.0),
    tx("cust_001", d(55), "Target", "shopping", -38.0, 6935.0),
    tx("cust_001", d(53), "Gas Station", "gas", -49.0, 6886.0),
    tx("cust_001", d(51), "Chipotle", "dining", -15.0, 6871.0),
    tx("cust_001", d(49), "Amazon", "shopping", -62.0, 6809.0),
    tx("cust_001", d(48), "Employer Direct Deposit", "payroll", 2800.0, 9609.0),
    tx("cust_001", d(47), "Netflix", "subscriptions", -18.0, 9591.0),
    tx("cust_001", d(45), "Safeway", "groceries", -74.0, 9517.0),
    tx("cust_001", d(43), "Gas Station", "gas", -54.0, 9463.0),
    tx("cust_001", d(41), "Restaurant", "dining", -44.0, 9419.0),
    # March
    tx("cust_001", d(35), "Employer Direct Deposit", "payroll", 2800.0, 12219.0),
    tx("cust_001", d(35), "SF Rent — Autopay", "rent", -1400.0, 10819.0),
    tx("cust_001", d(34), "PG&E Electric", "utilities", -83.0, 10736.0),
    tx("cust_001", d(32), "Safeway", "groceries", -61.0, 10675.0),
    tx("cust_001", d(30), "AT&T Mobile", "utilities", -55.0, 10620.0),
    tx("cust_001", d(28), "Gas Station", "gas", -47.0, 10573.0),
    tx("cust_001", d(26), "Target", "shopping", -55.0, 10518.0),
    tx("cust_001", d(24), "Whole Foods", "groceries", -69.0, 10449.0),
    tx("cust_001", d(23), "Hulu", "subscriptions", -8.0, 10441.0),
    tx("cust_001", d(21), "Amazon", "shopping", -34.0, 10407.0),
    tx("cust_001", d(20), "Chipotle", "dining", -17.0, 10390.0),
    # Monthly savings transfer — Maria moves excess to savings, keeping checking lean
    tx("cust_001", d(19), "Transfer to Wells Fargo Savings", "transfer", -9800.0, 590.0),
    tx("cust_001", d(18), "Gas Station", "gas", -49.0, 541.0),
    tx("cust_001", d(16), "Whole Foods", "groceries", -71.0, 470.0),
    tx("cust_001", d(14), "Comcast Internet", "utilities", -55.0, 415.0),
    # Expected bi-weekly payroll (Friday March 20) — NOT RECEIVED on time
    tx("cust_001", d(13), "Target", "shopping", -44.0, 371.0,
       is_anomaly=True, anomaly_type="expected_payroll_missing",
       notes="Expected bi-weekly payroll did not arrive on March 20. Balance declining while waiting."),
    tx("cust_001", d(12), "Safeway", "groceries", -62.0, 309.0),
    tx("cust_001", d(11), "Chipotle", "dining", -20.0, 289.0),
    tx("cust_001", d(11), "Gas Station", "gas", -38.0, 251.0),
    tx("cust_001", d(10), "Walgreens", "shopping", -46.0, 205.0),
    # Late payroll arrives March 23 — 3 days late (expected March 20)
    tx("cust_001", d(10), "Employer Direct Deposit — DELAYED", "payroll", 2800.0, 3005.0,
       is_anomaly=True, anomaly_type="payroll_timing_anomaly",
       notes="Payroll 3 days late vs. historical schedule (expected 2026-03-20)"),
    tx("cust_001", d(10), "Chase Sapphire — Credit Card", "transfer", -1350.0, 1655.0),
    tx("cust_001", d(10), "Safeway", "groceries", -82.0, 1573.0),
    tx("cust_001", d(10), "Gas Station", "gas", -51.0, 1522.0),
    tx("cust_001", d(9), "Target", "shopping", -95.0, 1427.0),
    tx("cust_001", d(9), "Amazon", "shopping", -44.0, 1383.0),
    tx("cust_001", d(8), "PG&E Electric", "utilities", -91.0, 1292.0),
    tx("cust_001", d(7), "Netflix", "subscriptions", -18.0, 1274.0),
    tx("cust_001", d(6), "Restaurant", "dining", -78.0, 1196.0),
    tx("cust_001", d(5), "Whole Foods", "groceries", -71.0, 1125.0),
    tx("cust_001", d(4), "AT&T Mobile", "utilities", -55.0, 1070.0),
    tx("cust_001", d(3), "Online Shopping", "shopping", -55.0, 1015.0),
    tx("cust_001", d(2), "Online Shopping", "shopping", -129.0, 886.0),
    tx("cust_001", d(1), "Safeway", "groceries", -66.0, 820.0,
       is_anomaly=True, anomaly_type="balance_threshold",
       notes="Balance $820 — rent autopay of $1,400 due April 3 will overdraft by $580"),
]

# ---------------------------------------------------------------------------
# James Okafor — Income Disruption (Critical)
# Last payroll 6 weeks ago. Mortgage due in 4 days.
# ---------------------------------------------------------------------------
_james_txs = [
    tx("cust_002", d(90), "Opening Balance", "balance", 0.0, 18500.0),
    tx("cust_002", d(88), "Employer Direct Deposit", "payroll", 6500.0, 25000.0),
    tx("cust_002", d(87), "Mortgage — Chase Home Loans", "rent", -2800.0, 22200.0),
    tx("cust_002", d(86), "ComEd Electric", "utilities", -145.0, 22055.0),
    tx("cust_002", d(84), "Whole Foods", "groceries", -210.0, 21845.0),
    tx("cust_002", d(82), "AT&T", "utilities", -95.0, 21750.0),
    tx("cust_002", d(80), "Gas Station", "gas", -82.0, 21668.0),
    tx("cust_002", d(78), "Restaurant", "dining", -125.0, 21543.0),
    tx("cust_002", d(76), "Amazon", "shopping", -180.0, 21363.0),
    tx("cust_002", d(74), "Employer Direct Deposit", "payroll", 6500.0, 27863.0),
    tx("cust_002", d(73), "Mortgage — Chase Home Loans", "rent", -2800.0, 25063.0),
    tx("cust_002", d(72), "ComEd Electric", "utilities", -138.0, 24925.0),
    tx("cust_002", d(70), "Whole Foods", "groceries", -195.0, 24730.0),
    tx("cust_002", d(68), "Golf Club Membership", "subscriptions", -350.0, 24380.0),
    tx("cust_002", d(66), "AT&T", "utilities", -95.0, 24285.0),
    tx("cust_002", d(64), "Target", "shopping", -234.0, 24051.0),
    tx("cust_002", d(62), "Employer Direct Deposit", "payroll", 6500.0, 30551.0),
    tx("cust_002", d(62), "Mortgage — Chase Home Loans", "rent", -2800.0, 27751.0),
    tx("cust_002", d(60), "ComEd Electric", "utilities", -142.0, 27609.0),
    tx("cust_002", d(58), "Whole Foods", "groceries", -220.0, 27389.0),
    tx("cust_002", d(56), "Gas Station", "gas", -79.0, 27310.0),
    tx("cust_002", d(54), "Restaurant", "dining", -98.0, 27212.0),
    tx("cust_002", d(52), "Amazon", "shopping", -145.0, 27067.0),
    tx("cust_002", d(50), "Golf Club Membership", "subscriptions", -350.0, 26717.0),
    # Last payroll — 6 weeks ago (42 days ago = March 20 approx)
    tx("cust_002", d(42), "Employer Direct Deposit", "payroll", 6500.0, 33217.0,
       is_anomaly=True, anomaly_type="last_payroll_before_gap",
       notes="Final payroll before 6-week income gap. Next expected payroll missing."),
    tx("cust_002", d(42), "Mortgage — Chase Home Loans", "rent", -2800.0, 30417.0),
    tx("cust_002", d(40), "ComEd Electric", "utilities", -138.0, 30279.0),
    tx("cust_002", d(38), "Whole Foods", "groceries", -187.0, 30092.0),
    tx("cust_002", d(36), "AT&T", "utilities", -95.0, 29997.0),
    tx("cust_002", d(34), "Gas Station", "gas", -76.0, 29921.0),
    tx("cust_002", d(32), "Target", "shopping", -156.0, 29765.0),
    tx("cust_002", d(30), "Restaurant", "dining", -88.0, 29677.0),
    # No payroll — spending continues, balance declining
    tx("cust_002", d(28), "Whole Foods", "groceries", -202.0, 29475.0),
    tx("cust_002", d(27), "Golf Club Membership", "subscriptions", -350.0, 29125.0),
    tx("cust_002", d(25), "Amazon", "shopping", -129.0, 28996.0),
    tx("cust_002", d(23), "Gas Station", "gas", -84.0, 28912.0),
    tx("cust_002", d(21), "Restaurant", "dining", -112.0, 28800.0),
    tx("cust_002", d(18), "ComEd Electric", "utilities", -141.0, 28659.0),
    # MISSED PAYROLL detection point (should have arrived ~d(14))
    tx("cust_002", d(14), "AT&T", "utilities", -95.0, 28564.0,
       is_anomaly=True, anomaly_type="expected_payroll_missing",
       notes="Expected payroll deposit did not arrive — income gap now 4 weeks"),
    tx("cust_002", d(12), "Whole Foods", "groceries", -195.0, 28369.0),
    tx("cust_002", d(10), "Gas Station", "gas", -81.0, 28288.0),
    tx("cust_002", d(8), "Target", "shopping", -98.0, 28190.0),
    tx("cust_002", d(6), "Restaurant", "dining", -77.0, 28113.0),
    tx("cust_002", d(4), "Whole Foods", "groceries", -184.0, 27929.0),
    tx("cust_002", d(2), "Golf Club Membership", "subscriptions", -350.0, 27579.0,
       is_anomaly=True, anomaly_type="balance_trajectory",
       notes="Balance declining $700+/week with no income. Mortgage due in 4 days."),
    # Monthly investment contribution — premier customer continues contributions despite income gap
    tx("cust_002", d(2), "Vanguard — Monthly Investment", "transfer", -23300.0, 4279.0),
    tx("cust_002", d(1), "Gas Station", "gas", -79.0, 4200.0),
    # Mortgage due d(-4) = April 6
]

# ---------------------------------------------------------------------------
# Priya Mehta — Expense Spike (Medical)
# $4,200 medical charge last week. Savings nearly depleted.
# ---------------------------------------------------------------------------
_priya_txs = [
    tx("cust_003", d(90), "Opening Balance", "balance", 0.0, 2800.0),
    tx("cust_003", d(88), "Accenture Payroll", "payroll", 3200.0, 6000.0),
    tx("cust_003", d(87), "Landlord LLC — Rent", "rent", -1650.0, 4350.0),
    tx("cust_003", d(85), "PG&E", "utilities", -72.0, 4278.0),
    tx("cust_003", d(83), "Safeway", "groceries", -55.0, 4223.0),
    tx("cust_003", d(81), "T-Mobile", "utilities", -45.0, 4178.0),
    tx("cust_003", d(79), "Netflix", "subscriptions", -18.0, 4160.0),
    tx("cust_003", d(77), "Trader Joe's", "groceries", -62.0, 4098.0),
    tx("cust_003", d(75), "Gas Station", "gas", -40.0, 4058.0),
    tx("cust_003", d(74), "Accenture Payroll", "payroll", 3200.0, 7258.0),
    tx("cust_003", d(73), "Landlord LLC — Rent", "rent", -1650.0, 5608.0),
    tx("cust_003", d(71), "PG&E", "utilities", -68.0, 5540.0),
    tx("cust_003", d(69), "Target", "shopping", -48.0, 5492.0),
    tx("cust_003", d(67), "Safeway", "groceries", -59.0, 5433.0),
    tx("cust_003", d(65), "T-Mobile", "utilities", -45.0, 5388.0),
    tx("cust_003", d(63), "Amazon", "shopping", -36.0, 5352.0),
    tx("cust_003", d(61), "Accenture Payroll", "payroll", 3200.0, 8552.0),
    tx("cust_003", d(60), "Landlord LLC — Rent", "rent", -1650.0, 6902.0),
    tx("cust_003", d(58), "PG&E", "utilities", -65.0, 6837.0),
    tx("cust_003", d(56), "Trader Joe's", "groceries", -57.0, 6780.0),
    tx("cust_003", d(54), "Gas Station", "gas", -42.0, 6738.0),
    tx("cust_003", d(52), "Restaurant", "dining", -38.0, 6700.0),
    tx("cust_003", d(50), "T-Mobile", "utilities", -45.0, 6655.0),
    tx("cust_003", d(48), "Accenture Payroll", "payroll", 3200.0, 9855.0),
    tx("cust_003", d(47), "Landlord LLC — Rent", "rent", -1650.0, 8205.0),
    tx("cust_003", d(45), "PG&E", "utilities", -71.0, 8134.0),
    tx("cust_003", d(43), "Safeway", "groceries", -61.0, 8073.0),
    tx("cust_003", d(41), "Netflix", "subscriptions", -18.0, 8055.0),
    tx("cust_003", d(39), "Target", "shopping", -52.0, 8003.0),
    tx("cust_003", d(37), "Amazon", "shopping", -44.0, 7959.0),
    tx("cust_003", d(35), "Accenture Payroll", "payroll", 3200.0, 11159.0),
    tx("cust_003", d(34), "Landlord LLC — Rent", "rent", -1650.0, 9509.0),
    tx("cust_003", d(32), "T-Mobile", "utilities", -45.0, 9464.0),
    tx("cust_003", d(30), "Trader Joe's", "groceries", -58.0, 9406.0),
    tx("cust_003", d(28), "Gas Station", "gas", -41.0, 9365.0),
    tx("cust_003", d(26), "Restaurant", "dining", -35.0, 9330.0),
    tx("cust_003", d(24), "Accenture Payroll", "payroll", 3200.0, 12530.0),
    tx("cust_003", d(23), "Landlord LLC — Rent", "rent", -1650.0, 10880.0),
    tx("cust_003", d(21), "PG&E", "utilities", -69.0, 10811.0),
    tx("cust_003", d(19), "Safeway", "groceries", -63.0, 10748.0),
    tx("cust_003", d(18), "T-Mobile", "utilities", -45.0, 10703.0),
    tx("cust_003", d(16), "Target", "shopping", -37.0, 10666.0),
    # MEDICAL SPIKE — $4,200 charge last week
    tx("cust_003", d(7), "UCSF Medical Center", "medical", -4200.0, 6466.0,
       is_anomaly=True, anomaly_type="medical_expense_spike",
       notes="Unexpected medical charge — 4.3x monthly average medical spend"),
    tx("cust_003", d(6), "CVS Pharmacy", "medical", -85.0, 6381.0),
    tx("cust_003", d(5), "Accenture Payroll", "payroll", 3200.0, 9581.0),
    # Savings nearly depleted — transferred from savings to cover
    tx("cust_003", d(4), "Transfer from Savings", "transfer", -8747.0, 834.0,
       is_anomaly=True, anomaly_type="savings_depletion",
       notes="Savings nearly exhausted after covering medical bill. Only $780 buffer remaining."),
    tx("cust_003", d(2), "Trader Joe's", "groceries", -54.0, 780.0),
]

# ---------------------------------------------------------------------------
# Robert Tan — Medical Financial Stress (High)
# 12-year premier, increasing medical spend, declining balance, caregiver transfers
# ---------------------------------------------------------------------------
_robert_txs = [
    tx("cust_004", d(90), "Opening Balance", "balance", 0.0, 22000.0),
    tx("cust_004", d(88), "Oracle Corp Payroll", "payroll", 7800.0, 29800.0),
    tx("cust_004", d(87), "Mortgage — Wells Fargo", "rent", -3200.0, 26600.0),
    tx("cust_004", d(85), "Edison Electric", "utilities", -185.0, 26415.0),
    tx("cust_004", d(83), "Whole Foods", "groceries", -195.0, 26220.0),
    tx("cust_004", d(81), "AT&T", "utilities", -125.0, 26095.0),
    tx("cust_004", d(79), "Transfer to Caregiver", "transfer", -800.0, 25295.0,
       notes="Regular caregiver payment"),
    tx("cust_004", d(77), "UCSF Medical — Specialist", "medical", -280.0, 25015.0),
    tx("cust_004", d(75), "Gas Station", "gas", -95.0, 24920.0),
    tx("cust_004", d(74), "Oracle Corp Payroll", "payroll", 7800.0, 32720.0),
    tx("cust_004", d(73), "Mortgage — Wells Fargo", "rent", -3200.0, 29520.0),
    tx("cust_004", d(71), "Edison Electric", "utilities", -178.0, 29342.0),
    tx("cust_004", d(69), "Whole Foods", "groceries", -210.0, 29132.0),
    tx("cust_004", d(67), "CVS Pharmacy", "medical", -145.0, 28987.0),
    tx("cust_004", d(65), "AT&T", "utilities", -125.0, 28862.0),
    tx("cust_004", d(63), "Transfer to Caregiver", "transfer", -800.0, 28062.0,
       notes="Regular caregiver payment — weekly"),
    tx("cust_004", d(61), "UCSF Medical — Specialist", "medical", -420.0, 27642.0,
       is_anomaly=True, anomaly_type="medical_spend_increase",
       notes="Medical spend increasing — up 50% from prior visit"),
    tx("cust_004", d(60), "Oracle Corp Payroll", "payroll", 7800.0, 35442.0),
    tx("cust_004", d(59), "Mortgage — Wells Fargo", "rent", -3200.0, 32242.0),
    tx("cust_004", d(57), "Edison Electric", "utilities", -192.0, 32050.0),
    tx("cust_004", d(55), "Whole Foods", "groceries", -225.0, 31825.0),
    tx("cust_004", d(53), "CVS Pharmacy", "medical", -210.0, 31615.0),
    tx("cust_004", d(51), "Transfer to Caregiver", "transfer", -800.0, 30815.0),
    tx("cust_004", d(49), "Stanford Medical Center", "medical", -680.0, 30135.0,
       is_anomaly=True, anomaly_type="medical_spend_increase",
       notes="New medical provider — specialist referral pattern"),
    tx("cust_004", d(47), "AT&T", "utilities", -125.0, 30010.0),
    tx("cust_004", d(46), "Oracle Corp Payroll", "payroll", 7800.0, 37810.0),
    tx("cust_004", d(45), "Mortgage — Wells Fargo", "rent", -3200.0, 34610.0),
    tx("cust_004", d(43), "Whole Foods", "groceries", -235.0, 34375.0),
    tx("cust_004", d(41), "Transfer to Caregiver", "transfer", -1200.0, 33175.0,
       is_anomaly=True, anomaly_type="caregiver_transfer_increase",
       notes="Caregiver payment increased 50% — from $800 to $1,200"),
    tx("cust_004", d(39), "Stanford Medical Center", "medical", -890.0, 32285.0,
       is_anomaly=True, anomaly_type="medical_spend_increase",
       notes="Medical spend up 70% vs. 60-day average"),
    tx("cust_004", d(37), "CVS Pharmacy", "medical", -345.0, 31940.0),
    tx("cust_004", d(35), "Gas Station", "gas", -98.0, 31842.0),
    tx("cust_004", d(33), "Oracle Corp Payroll", "payroll", 7800.0, 39642.0),
    tx("cust_004", d(32), "Mortgage — Wells Fargo", "rent", -3200.0, 36442.0),
    tx("cust_004", d(30), "Edison Electric", "utilities", -188.0, 36254.0),
    tx("cust_004", d(28), "Transfer to Caregiver", "transfer", -1200.0, 35054.0),
    tx("cust_004", d(26), "Stanford Medical Center", "medical", -1150.0, 33904.0,
       is_anomaly=True, anomaly_type="medical_spend_spike",
       notes="Largest single medical charge in 90-day window — 3.1x prior average"),
    tx("cust_004", d(24), "CVS Pharmacy", "medical", -380.0, 33524.0),
    tx("cust_004", d(22), "Whole Foods", "groceries", -215.0, 33309.0),
    tx("cust_004", d(20), "Oracle Corp Payroll", "payroll", 7800.0, 41109.0),
    tx("cust_004", d(19), "Mortgage — Wells Fargo", "rent", -3200.0, 37909.0),
    tx("cust_004", d(17), "AT&T", "utilities", -125.0, 37784.0),
    tx("cust_004", d(15), "Transfer to Caregiver", "transfer", -1200.0, 36584.0),
    tx("cust_004", d(13), "Stanford Medical Center", "medical", -1340.0, 35244.0,
       is_anomaly=True, anomaly_type="medical_spend_spike",
       notes="Sustained high medical spend — 60-day trajectory sharply elevated"),
    tx("cust_004", d(11), "CVS Pharmacy", "medical", -410.0, 34834.0),
    tx("cust_004", d(9), "Gas Station", "gas", -92.0, 34742.0),
    tx("cust_004", d(7), "Oracle Corp Payroll", "payroll", 7800.0, 42542.0),
    tx("cust_004", d(6), "Mortgage — Wells Fargo", "rent", -3200.0, 39342.0),
    tx("cust_004", d(4), "Transfer to Caregiver", "transfer", -1200.0, 38142.0),
    tx("cust_004", d(2), "Stanford Medical Center", "medical", -1480.0, 36662.0,
       is_anomaly=True, anomaly_type="medical_spend_spike"),
    tx("cust_004", d(1), "Vanguard — Quarterly Rebalance", "transfer", -30000.0, 6662.0),
    tx("cust_004", d(1), "CVS Pharmacy", "medical", -462.0, 6200.0),
]

# ---------------------------------------------------------------------------
# Aisha Williams — Fee Accumulation (Critical)
# 4 overdraft fees in 12 days, gig worker income
# ---------------------------------------------------------------------------
_aisha_txs = [
    tx("cust_005", d(90), "Opening Balance", "balance", 0.0, 420.0),
    tx("cust_005", d(88), "Uber Earnings", "income", 680.0, 1100.0),
    tx("cust_005", d(86), "Apartment — Autopay", "rent", -950.0, 150.0),
    tx("cust_005", d(84), "PG&E", "utilities", -62.0, 88.0),
    tx("cust_005", d(82), "DoorDash Earnings", "income", 340.0, 428.0),
    tx("cust_005", d(80), "Safeway", "groceries", -48.0, 380.0),
    tx("cust_005", d(78), "T-Mobile", "utilities", -45.0, 335.0),
    tx("cust_005", d(76), "Uber Earnings", "income", 520.0, 855.0),
    tx("cust_005", d(74), "Gas Station", "gas", -52.0, 803.0),
    tx("cust_005", d(72), "Target", "shopping", -68.0, 735.0),
    tx("cust_005", d(70), "DoorDash Earnings", "income", 410.0, 1145.0),
    tx("cust_005", d(68), "Apartment — Autopay", "rent", -950.0, 195.0),
    tx("cust_005", d(66), "PG&E", "utilities", -58.0, 137.0),
    tx("cust_005", d(64), "Uber Earnings", "income", 760.0, 897.0),
    tx("cust_005", d(62), "Safeway", "groceries", -55.0, 842.0),
    tx("cust_005", d(60), "Gas Station", "gas", -49.0, 793.0),
    tx("cust_005", d(58), "Amazon", "shopping", -38.0, 755.0),
    tx("cust_005", d(56), "DoorDash Earnings", "income", 290.0, 1045.0),
    tx("cust_005", d(54), "T-Mobile", "utilities", -45.0, 1000.0),
    tx("cust_005", d(52), "Uber Earnings", "income", 615.0, 1615.0),
    tx("cust_005", d(50), "Apartment — Autopay", "rent", -950.0, 665.0),
    tx("cust_005", d(48), "PG&E", "utilities", -61.0, 604.0),
    tx("cust_005", d(46), "Safeway", "groceries", -52.0, 552.0),
    tx("cust_005", d(44), "DoorDash Earnings", "income", 185.0, 737.0),
    tx("cust_005", d(42), "Gas Station", "gas", -50.0, 687.0),
    tx("cust_005", d(40), "Uber Earnings", "income", 430.0, 1117.0),
    tx("cust_005", d(38), "Target", "shopping", -72.0, 1045.0),
    tx("cust_005", d(36), "Safeway", "groceries", -49.0, 996.0),
    tx("cust_005", d(34), "DoorDash Earnings", "income", 155.0, 1151.0),
    tx("cust_005", d(32), "Apartment — Autopay", "rent", -950.0, 201.0),
    tx("cust_005", d(30), "T-Mobile", "utilities", -45.0, 156.0),
    tx("cust_005", d(28), "PG&E", "utilities", -60.0, 96.0),
    # Gig income slow — balance tipping toward overdraft
    tx("cust_005", d(26), "Uber Earnings", "income", 195.0, 291.0),
    tx("cust_005", d(24), "Safeway", "groceries", -54.0, 237.0),
    tx("cust_005", d(22), "Gas Station", "gas", -48.0, 189.0),
    tx("cust_005", d(21), "Netflix — Autopay", "subscriptions", -18.0, 171.0),
    # FIRST OVERDRAFT FEE — March 21
    tx("cust_005", d(12), "DoorDash Earnings", "income", 120.0, 291.0),
    tx("cust_005", d(12), "WF Overdraft Fee", "fee", -35.0, 256.0,
       is_anomaly=True, anomaly_type="overdraft_fee",
       notes="Overdraft fee #1 — insufficient funds at debit point"),
    tx("cust_005", d(11), "Safeway", "groceries", -50.0, 206.0),
    # SECOND OVERDRAFT FEE
    tx("cust_005", d(10), "Spotify — Autopay", "subscriptions", -10.0, 196.0),
    tx("cust_005", d(10), "WF Overdraft Fee", "fee", -35.0, 161.0,
       is_anomaly=True, anomaly_type="overdraft_fee",
       notes="Overdraft fee #2 — consecutive fee accumulation"),
    tx("cust_005", d(8), "Uber Earnings", "income", 85.0, 246.0),
    tx("cust_005", d(7), "Gas Station", "gas", -51.0, 195.0),
    # THIRD OVERDRAFT FEE
    tx("cust_005", d(6), "Amazon — Autopay", "shopping", -42.0, 153.0),
    tx("cust_005", d(6), "WF Overdraft Fee", "fee", -35.0, 118.0,
       is_anomaly=True, anomaly_type="overdraft_fee",
       notes="Overdraft fee #3 — 4 fees in 7 days"),
    tx("cust_005", d(4), "DoorDash Earnings", "income", 95.0, 213.0),
    tx("cust_005", d(3), "T-Mobile", "utilities", -45.0, 168.0),
    # FOURTH OVERDRAFT FEE — within 12 days
    tx("cust_005", d(2), "GrubHub Delivery", "dining", -52.0, 116.0),
    tx("cust_005", d(1), "Safeway", "groceries", -52.0, 64.0),
    tx("cust_005", d(1), "Amazon Prime — Monthly", "subscriptions", -71.0, -7.0),
    tx("cust_005", d(1), "WF Overdraft Fee", "fee", -35.0, -42.0,
       is_anomaly=True, anomaly_type="overdraft_fee",
       notes="Overdraft fee #4 in 12 days — account now negative"),
]

# ---------------------------------------------------------------------------
# Carlos Rivera — Timing Mismatch (Small Business, High)
# Invoice delayed, employee payroll at risk
# ---------------------------------------------------------------------------
_carlos_txs = [
    tx("cust_006", d(90), "Opening Balance", "balance", 0.0, 28000.0),
    tx("cust_006", d(88), "Client Invoice — TechCorp", "income", 18000.0, 46000.0),
    tx("cust_006", d(87), "Employee Payroll Run", "payroll", -8500.0, 37500.0),
    tx("cust_006", d(85), "Business Rent — Burlingame", "rent", -3200.0, 34300.0),
    tx("cust_006", d(83), "AT&T Business", "utilities", -280.0, 34020.0),
    tx("cust_006", d(81), "Office Supplies — Staples", "shopping", -145.0, 33875.0),
    tx("cust_006", d(79), "Software Subscriptions", "subscriptions", -320.0, 33555.0),
    tx("cust_006", d(77), "Gas Station", "gas", -95.0, 33460.0),
    tx("cust_006", d(75), "Business Insurance", "insurance", -1200.0, 32260.0),
    tx("cust_006", d(74), "Client Invoice — MediaGroup", "income", 12000.0, 44260.0),
    tx("cust_006", d(73), "Employee Payroll Run", "payroll", -8500.0, 35760.0),
    tx("cust_006", d(71), "Business Rent — Burlingame", "rent", -3200.0, 32560.0),
    tx("cust_006", d(69), "AT&T Business", "utilities", -280.0, 32280.0),
    tx("cust_006", d(67), "Office Supplies", "shopping", -230.0, 32050.0),
    tx("cust_006", d(65), "Software Subscriptions", "subscriptions", -320.0, 31730.0),
    tx("cust_006", d(63), "Client Invoice — StartupXYZ", "income", 9500.0, 41230.0),
    tx("cust_006", d(62), "Employee Payroll Run", "payroll", -8500.0, 32730.0),
    tx("cust_006", d(60), "Business Rent — Burlingame", "rent", -3200.0, 29530.0),
    tx("cust_006", d(58), "Gas Station", "gas", -88.0, 29442.0),
    tx("cust_006", d(56), "AT&T Business", "utilities", -280.0, 29162.0),
    tx("cust_006", d(54), "Client Invoice — TechCorp", "income", 18000.0, 47162.0),
    tx("cust_006", d(53), "Employee Payroll Run", "payroll", -8500.0, 38662.0),
    tx("cust_006", d(51), "Business Rent — Burlingame", "rent", -3200.0, 35462.0),
    tx("cust_006", d(49), "Software Subscriptions", "subscriptions", -320.0, 35142.0),
    tx("cust_006", d(47), "Business Insurance", "insurance", -1200.0, 33942.0),
    tx("cust_006", d(45), "Office Supplies", "shopping", -180.0, 33762.0),
    tx("cust_006", d(43), "Client Invoice — MediaGroup", "income", 12000.0, 45762.0),
    tx("cust_006", d(42), "Employee Payroll Run", "payroll", -8500.0, 37262.0),
    tx("cust_006", d(40), "Business Rent — Burlingame", "rent", -3200.0, 34062.0),
    tx("cust_006", d(38), "AT&T Business", "utilities", -280.0, 33782.0),
    tx("cust_006", d(36), "Gas Station", "gas", -92.0, 33690.0),
    # Expected TechCorp invoice around d(21) — NOT received (delayed)
    tx("cust_006", d(31), "Employee Payroll Run", "payroll", -8500.0, 25190.0),
    tx("cust_006", d(29), "Business Rent — Burlingame", "rent", -3200.0, 21990.0),
    tx("cust_006", d(27), "Software Subscriptions", "subscriptions", -320.0, 21670.0),
    tx("cust_006", d(25), "AT&T Business", "utilities", -280.0, 21390.0),
    tx("cust_006", d(23), "Office Supplies", "shopping", -210.0, 21180.0),
    # Invoice expected but not received — noted anomaly
    tx("cust_006", d(21), "Expected Invoice — NOT RECEIVED", "income", 0.0, 21180.0,
       is_anomaly=True, anomaly_type="expected_invoice_missing",
       notes="TechCorp invoice 18+ days overdue. Normal net-30 terms exceeded."),
    tx("cust_006", d(20), "Employee Payroll Run", "payroll", -8500.0, 12680.0,
       is_anomaly=True, anomaly_type="low_balance_payroll",
       notes="Payroll run on declining balance — next payroll window at risk"),
    tx("cust_006", d(18), "Business Rent — Burlingame", "rent", -3200.0, 9480.0),
    tx("cust_006", d(16), "Gas Station", "gas", -91.0, 9389.0),
    tx("cust_006", d(14), "AT&T Business", "utilities", -280.0, 9109.0),
    tx("cust_006", d(12), "Software Subscriptions", "subscriptions", -320.0, 8789.0),
    tx("cust_006", d(10), "Business Insurance", "insurance", -1200.0, 7589.0),
    tx("cust_006", d(8), "Office Supplies", "shopping", -165.0, 7424.0),
    tx("cust_006", d(7), "Employee Health Benefits — Cigna", "insurance", -2100.0, 5324.0),
    tx("cust_006", d(5), "Contractor Invoice — Design Freelance", "transfer", -1544.0, 3780.0),
    tx("cust_006", d(3), "Office Supplies & Equipment", "shopping", -400.0, 3380.0),
    # Next employee payroll due in ~9 days
    tx("cust_006", d(2), "AT&T Business", "utilities", -280.0, 3100.0,
       is_anomaly=True, anomaly_type="balance_trajectory",
       notes="Balance $3,100 with employee payroll of $8,500 due in 9 days. Invoice still missing."),
]

# ---------------------------------------------------------------------------
# Emily Chen — Chronic Overdraft Risk (Medium)
# Third month of near-zero balance when student loan + rent autopay hit
# ---------------------------------------------------------------------------
_emily_txs = [
    tx("cust_007", d(90), "Opening Balance", "balance", 0.0, 580.0),
    tx("cust_007", d(88), "Employer Payroll", "payroll", 2100.0, 2680.0),
    # Student loan + rent hit same day — month 1
    tx("cust_007", d(87), "Landlord Autopay", "rent", -1100.0, 1580.0),
    tx("cust_007", d(87), "Navient Student Loan", "subscriptions", -380.0, 1200.0,
       is_anomaly=True, anomaly_type="competing_autopays",
       notes="Student loan and rent auto-pay on same date — Month 1 of pattern"),
    tx("cust_007", d(85), "PG&E", "utilities", -58.0, 1142.0),
    tx("cust_007", d(83), "T-Mobile", "utilities", -40.0, 1102.0),
    tx("cust_007", d(81), "Safeway", "groceries", -48.0, 1054.0),
    tx("cust_007", d(79), "Netflix", "subscriptions", -18.0, 1036.0),
    tx("cust_007", d(77), "Gas Station", "gas", -38.0, 998.0),
    tx("cust_007", d(75), "Target", "shopping", -55.0, 943.0),
    tx("cust_007", d(73), "Restaurant", "dining", -28.0, 915.0),
    tx("cust_007", d(72), "Employer Payroll", "payroll", 2100.0, 3015.0),
    tx("cust_007", d(71), "PG&E", "utilities", -55.0, 2960.0),
    tx("cust_007", d(69), "Safeway", "groceries", -51.0, 2909.0),
    tx("cust_007", d(67), "T-Mobile", "utilities", -40.0, 2869.0),
    tx("cust_007", d(65), "Gas Station", "gas", -35.0, 2834.0),
    tx("cust_007", d(63), "Amazon", "shopping", -42.0, 2792.0),
    tx("cust_007", d(61), "Restaurant", "dining", -24.0, 2768.0),
    # Month 2 — same pattern
    tx("cust_007", d(59), "Employer Payroll", "payroll", 2100.0, 4868.0),
    tx("cust_007", d(58), "Landlord Autopay", "rent", -1100.0, 3768.0),
    tx("cust_007", d(58), "Navient Student Loan", "subscriptions", -380.0, 3388.0,
       is_anomaly=True, anomaly_type="competing_autopays",
       notes="Student loan and rent auto-pay on same date — Month 2 of pattern"),
    tx("cust_007", d(56), "PG&E", "utilities", -57.0, 3331.0),
    tx("cust_007", d(54), "T-Mobile", "utilities", -40.0, 3291.0),
    tx("cust_007", d(52), "Safeway", "groceries", -53.0, 3238.0),
    tx("cust_007", d(50), "Gas Station", "gas", -36.0, 3202.0),
    tx("cust_007", d(48), "Target", "shopping", -47.0, 3155.0),
    tx("cust_007", d(46), "Employer Payroll", "payroll", 2100.0, 5255.0),
    tx("cust_007", d(44), "Netflix", "subscriptions", -18.0, 5237.0),
    tx("cust_007", d(42), "Restaurant", "dining", -31.0, 5206.0),
    tx("cust_007", d(40), "Safeway", "groceries", -50.0, 5156.0),
    tx("cust_007", d(38), "Gas Station", "gas", -37.0, 5119.0),
    tx("cust_007", d(36), "Amazon", "shopping", -44.0, 5075.0),
    # Month 3 — same pattern — autopay collision
    tx("cust_007", d(30), "Employer Payroll", "payroll", 2100.0, 7175.0),
    tx("cust_007", d(29), "Landlord Autopay", "rent", -1100.0, 6075.0),
    tx("cust_007", d(29), "Navient Student Loan", "subscriptions", -380.0, 5695.0,
       is_anomaly=True, anomaly_type="competing_autopays",
       notes="Student loan and rent auto-pay on same date — Month 3 of pattern (chronic)"),
    tx("cust_007", d(27), "PG&E", "utilities", -56.0, 5639.0),
    tx("cust_007", d(25), "T-Mobile", "utilities", -40.0, 5599.0),
    tx("cust_007", d(23), "Safeway", "groceries", -52.0, 5547.0),
    tx("cust_007", d(21), "Gas Station", "gas", -36.0, 5511.0),
    tx("cust_007", d(19), "Target", "shopping", -58.0, 5453.0),
    tx("cust_007", d(17), "Employer Payroll", "payroll", 2100.0, 7553.0),
    tx("cust_007", d(15), "Netflix", "subscriptions", -18.0, 7535.0),
    tx("cust_007", d(13), "Restaurant", "dining", -27.0, 7508.0),
    tx("cust_007", d(11), "Safeway", "groceries", -49.0, 7459.0),
    tx("cust_007", d(9), "Gas Station", "gas", -38.0, 7421.0),
    tx("cust_007", d(7), "Amazon", "shopping", -35.0, 7386.0),
    tx("cust_007", d(5), "T-Mobile", "utilities", -40.0, 7346.0),
    tx("cust_007", d(3), "Spring Quarter Tuition — Cal State", "subscriptions", -6981.0, 365.0),
    # Month 4 autopay collision coming — rent + student loan both due around April 3
    tx("cust_007", d(2), "PG&E", "utilities", -55.0, 310.0,
       is_anomaly=True, anomaly_type="pre_collision_balance",
       notes="Balance $310 before rent ($1,100) + student loan ($380) both due April 3. Fourth consecutive month of collision."),
]

# ---------------------------------------------------------------------------
# David Park — Income Disruption / Proactive (Low)
# $14k/month stopped 22 days ago. Large savings. Likely retirement.
# ---------------------------------------------------------------------------
_david_txs = [
    tx("cust_008", d(90), "Opening Balance", "balance", 0.0, 62000.0),
    tx("cust_008", d(88), "NVIDIA Corp Payroll", "payroll", 14000.0, 76000.0),
    tx("cust_008", d(87), "Mortgage — Wells Fargo", "rent", -4500.0, 71500.0),
    tx("cust_008", d(85), "SCE Electric", "utilities", -220.0, 71280.0),
    tx("cust_008", d(83), "Whole Foods", "groceries", -285.0, 70995.0),
    tx("cust_008", d(81), "AT&T", "utilities", -185.0, 70810.0),
    tx("cust_008", d(79), "Golf Club", "subscriptions", -500.0, 70310.0),
    tx("cust_008", d(77), "Transfer to Investment", "transfer", -5000.0, 65310.0),
    tx("cust_008", d(75), "Restaurant", "dining", -245.0, 65065.0),
    tx("cust_008", d(74), "NVIDIA Corp Payroll", "payroll", 14000.0, 79065.0),
    tx("cust_008", d(73), "Mortgage — Wells Fargo", "rent", -4500.0, 74565.0),
    tx("cust_008", d(71), "SCE Electric", "utilities", -215.0, 74350.0),
    tx("cust_008", d(69), "Whole Foods", "groceries", -292.0, 74058.0),
    tx("cust_008", d(67), "AT&T", "utilities", -185.0, 73873.0),
    tx("cust_008", d(65), "Amazon", "shopping", -380.0, 73493.0),
    tx("cust_008", d(63), "Transfer to Investment", "transfer", -5000.0, 68493.0),
    tx("cust_008", d(61), "Golf Club", "subscriptions", -500.0, 67993.0),
    tx("cust_008", d(60), "NVIDIA Corp Payroll", "payroll", 14000.0, 81993.0),
    tx("cust_008", d(59), "Mortgage — Wells Fargo", "rent", -4500.0, 77493.0),
    tx("cust_008", d(57), "SCE Electric", "utilities", -218.0, 77275.0),
    tx("cust_008", d(55), "Whole Foods", "groceries", -276.0, 76999.0),
    tx("cust_008", d(53), "AT&T", "utilities", -185.0, 76814.0),
    tx("cust_008", d(51), "Restaurant", "dining", -312.0, 76502.0),
    tx("cust_008", d(49), "Transfer to Investment", "transfer", -5000.0, 71502.0),
    tx("cust_008", d(47), "Amazon", "shopping", -245.0, 71257.0),
    tx("cust_008", d(46), "NVIDIA Corp Payroll", "payroll", 14000.0, 85257.0),
    tx("cust_008", d(45), "Mortgage — Wells Fargo", "rent", -4500.0, 80757.0),
    tx("cust_008", d(43), "SCE Electric", "utilities", -212.0, 80545.0),
    tx("cust_008", d(41), "Whole Foods", "groceries", -268.0, 80277.0),
    tx("cust_008", d(39), "Golf Club", "subscriptions", -500.0, 79777.0),
    tx("cust_008", d(37), "AT&T", "utilities", -185.0, 79592.0),
    tx("cust_008", d(35), "Transfer to Investment", "transfer", -5000.0, 74592.0),
    # LAST PAYROLL — 22 days ago (March 11)
    tx("cust_008", d(22), "NVIDIA Corp Payroll", "payroll", 14000.0, 88592.0,
       is_anomaly=True, anomaly_type="last_payroll_before_gap",
       notes="Final NVIDIA payroll — no further deposits. Likely retirement or transition."),
    tx("cust_008", d(22), "Mortgage — Wells Fargo", "rent", -4500.0, 84092.0),
    tx("cust_008", d(20), "SCE Electric", "utilities", -215.0, 83877.0),
    tx("cust_008", d(18), "Whole Foods", "groceries", -280.0, 83597.0),
    tx("cust_008", d(16), "AT&T", "utilities", -185.0, 83412.0),
    tx("cust_008", d(14), "Golf Club", "subscriptions", -500.0, 82912.0),
    # No payroll — but large cushion
    tx("cust_008", d(12), "Restaurant", "dining", -285.0, 82627.0),
    tx("cust_008", d(10), "Whole Foods", "groceries", -272.0, 82355.0),
    tx("cust_008", d(8), "Amazon", "shopping", -430.0, 81925.0),
    tx("cust_008", d(4), "SCE Electric", "utilities", -210.0, 81715.0),
    tx("cust_008", d(2), "Whole Foods", "groceries", -265.0, 81450.0,
       is_anomaly=True, anomaly_type="income_gap_proactive",
       notes="22-day income gap detected. Large savings cushion (~$81k) present. Proactive care opportunity."),
    tx("cust_008", d(1), "AT&T", "utilities", -185.0, 81265.0),
]

# Compile all transactions
TRANSACTIONS: Dict[str, list] = {
    "cust_001": sorted(_maria_txs, key=lambda x: x["date"]),
    "cust_002": sorted(_james_txs, key=lambda x: x["date"]),
    "cust_003": sorted(_priya_txs, key=lambda x: x["date"]),
    "cust_004": sorted(_robert_txs, key=lambda x: x["date"]),
    "cust_005": sorted(_aisha_txs, key=lambda x: x["date"]),
    "cust_006": sorted(_carlos_txs, key=lambda x: x["date"]),
    "cust_007": sorted(_emily_txs, key=lambda x: x["date"]),
    "cust_008": sorted(_david_txs, key=lambda x: x["date"]),
}


# ---------------------------------------------------------------------------
# Friction Events
# ---------------------------------------------------------------------------
FRICTION_EVENTS = [
    {
        "id": "fe_001",
        "customer_id": "cust_001",
        "customer_name": "Maria Santos",
        "segment": "retail",
        "friction_type": "timing_mismatch",
        "severity": "high",
        "detected_at": d(1) + "T08:14:22",
        "status": "pending",
        "classification_confidence": 0.51,
        "trust_score": 71.0,
        "trust_direction": "stable",
        "features": {
            "income_timing_variance": 3.8,
            "income_amount_variance": 0.02,
            "days_since_last_payroll": 10,
            "days_until_next_autopay": 1,
            "projected_balance_at_autopay": -580.0,
            "overdraft_risk_score": 0.72,
            "fees_last_30_days": 0,
            "medical_spend_spike": 1.0,
            "balance_trajectory_slope": -12.0,
            "account_age_years": 4.2,
        },
        "signals": [
            {
                "type": "Payroll Timing Anomaly",
                "description": "Direct deposit arrived 3 days later than the established bi-weekly Friday schedule",
                "detected_at": d(10) + "T00:01:00",
                "weight": 0.42,
            },
            {
                "type": "Autopay Collision Risk",
                "description": "Rent autopay of $1,400 scheduled for tomorrow. Current balance $820 — projected shortfall of $580",
                "detected_at": d(1) + "T08:14:22",
                "weight": 0.38,
            },
            {
                "type": "Balance Threshold Alert",
                "description": "Balance fell below $1,000 — below the customer's 90-day average low of $1,240",
                "detected_at": d(1) + "T08:14:22",
                "weight": 0.20,
            },
        ],
    },
    {
        "id": "fe_002",
        "customer_id": "cust_002",
        "customer_name": "James Okafor",
        "segment": "premier",
        "friction_type": "income_disruption",
        "severity": "critical",
        "detected_at": d(7) + "T06:30:00",
        "status": "pending",
        "classification_confidence": 0.73,
        "trust_score": 88.0,
        "trust_direction": "declining",
        "features": {
            "income_timing_variance": 14.2,
            "income_amount_variance": 0.0,
            "days_since_last_payroll": 42,
            "days_until_next_autopay": 4,
            "projected_balance_at_autopay": 1400.0,
            "overdraft_risk_score": 0.88,
            "fees_last_30_days": 0,
            "medical_spend_spike": 1.0,
            "balance_trajectory_slope": -52.0,
            "account_age_years": 9.1,
        },
        "signals": [
            {
                "type": "Income Gap Detected",
                "description": "No payroll deposits for 42 days — last deposit was $6,500 on February 20. Six-week gap exceeds any prior pattern.",
                "detected_at": d(14) + "T06:30:00",
                "weight": 0.52,
            },
            {
                "type": "Mortgage Payment at Risk",
                "description": "Mortgage autopay of $2,800 due in 4 days. At current burn rate, balance will be insufficient within 18 days.",
                "detected_at": d(7) + "T06:30:00",
                "weight": 0.32,
            },
            {
                "type": "Balance Trajectory — Negative",
                "description": "Balance declining at $52/day average over 30 days. No income offset detected.",
                "detected_at": d(14) + "T06:30:00",
                "weight": 0.16,
            },
        ],
    },
    {
        "id": "fe_003",
        "customer_id": "cust_003",
        "customer_name": "Priya Mehta",
        "segment": "retail",
        "friction_type": "expense_spike",
        "severity": "medium",
        "detected_at": d(7) + "T14:22:00",
        "status": "pending",
        "classification_confidence": 0.97,
        "trust_score": 66.0,
        "trust_direction": "declining",
        "features": {
            "income_timing_variance": 0.8,
            "income_amount_variance": 0.0,
            "days_since_last_payroll": 7,
            "days_until_next_autopay": 8,
            "projected_balance_at_autopay": -870.0,
            "overdraft_risk_score": 0.61,
            "fees_last_30_days": 0,
            "medical_spend_spike": 4.3,
            "balance_trajectory_slope": -48.0,
            "account_age_years": 2.3,
        },
        "signals": [
            {
                "type": "Medical Expense Spike",
                "description": "Single $4,200 UCSF Medical Center charge — 4.3x this customer's 90-day average medical spend of $980",
                "detected_at": d(7) + "T14:22:00",
                "weight": 0.51,
            },
            {
                "type": "Savings Depletion",
                "description": "Savings account balance dropped from $8,800 to near zero following the medical charge",
                "detected_at": d(4) + "T10:00:00",
                "weight": 0.35,
            },
            {
                "type": "Balance Trajectory — Negative",
                "description": "Net balance trajectory: -$48/day over the last 30 days following the expense event",
                "detected_at": d(7) + "T14:22:00",
                "weight": 0.14,
            },
        ],
    },
    {
        "id": "fe_004",
        "customer_id": "cust_004",
        "customer_name": "Robert Tan",
        "segment": "premier",
        "friction_type": "medical_financial_stress",
        "severity": "high",
        "detected_at": d(2) + "T07:45:00",
        "status": "in_progress",
        "classification_confidence": 0.97,
        "trust_score": 82.0,
        "trust_direction": "declining",
        "features": {
            "income_timing_variance": 1.2,
            "income_amount_variance": 0.01,
            "days_since_last_payroll": 7,
            "days_until_next_autopay": 7,
            "projected_balance_at_autopay": 2800.0,
            "overdraft_risk_score": 0.58,
            "fees_last_30_days": 0,
            "medical_spend_spike": 4.8,
            "balance_trajectory_slope": -35.0,
            "account_age_years": 12.7,
        },
        "signals": [
            {
                "type": "Sustained Medical Spend Escalation",
                "description": "Medical charges have increased from $280/visit to $1,480/visit over 60 days — a 4.8x escalation pattern",
                "detected_at": d(60) + "T07:45:00",
                "weight": 0.45,
            },
            {
                "type": "Caregiver Transfer Increase",
                "description": "Regular caregiver transfers increased 50% — from $800/week to $1,200/week — 41 days ago",
                "detected_at": d(41) + "T07:45:00",
                "weight": 0.30,
            },
            {
                "type": "Balance Trajectory — Declining",
                "description": "Despite stable payroll, net balance declining at $35/day due to increasing medical and caregiver expenses",
                "detected_at": d(30) + "T07:45:00",
                "weight": 0.25,
            },
        ],
    },
    {
        "id": "fe_005",
        "customer_id": "cust_005",
        "customer_name": "Aisha Williams",
        "segment": "retail",
        "friction_type": "fee_accumulation",
        "severity": "critical",
        "detected_at": d(1) + "T09:02:00",
        "status": "pending",
        "classification_confidence": 0.92,
        "trust_score": 48.0,
        "trust_direction": "declining",
        "features": {
            "income_timing_variance": 8.5,
            "income_amount_variance": 0.42,
            "days_since_last_payroll": 4,
            "days_until_next_autopay": 2,
            "projected_balance_at_autopay": -997.0,
            "overdraft_risk_score": 0.91,
            "fees_last_30_days": 4,
            "medical_spend_spike": 1.0,
            "balance_trajectory_slope": -22.0,
            "account_age_years": 3.0,
        },
        "signals": [
            {
                "type": "Fee Accumulation — Critical",
                "description": "4 overdraft fees totaling $140 in 12 days — fee cycle indicates structural cash flow mismatch",
                "detected_at": d(1) + "T09:02:00",
                "weight": 0.55,
            },
            {
                "type": "Irregular Income Pattern",
                "description": "Gig earnings range from $85 to $760 per deposit — 42% coefficient of variation vs. 5% for salaried customers",
                "detected_at": d(14) + "T09:02:00",
                "weight": 0.28,
            },
            {
                "type": "Account Now Negative",
                "description": "Current balance is -$42. Rent autopay of $950 scheduled in 2 days will add another overdraft fee.",
                "detected_at": d(1) + "T09:02:00",
                "weight": 0.17,
            },
        ],
    },
    {
        "id": "fe_006",
        "customer_id": "cust_006",
        "customer_name": "Carlos Rivera",
        "segment": "small_business",
        "friction_type": "timing_mismatch",
        "severity": "high",
        "detected_at": d(2) + "T10:15:00",
        "status": "pending",
        "classification_confidence": 0.51,
        "trust_score": 79.0,
        "trust_direction": "stable",
        "features": {
            "income_timing_variance": 4.5,
            "income_amount_variance": 0.05,
            "days_since_last_payroll": 21,
            "days_until_next_autopay": 9,
            "projected_balance_at_autopay": -5400.0,
            "overdraft_risk_score": 0.76,
            "fees_last_30_days": 0,
            "medical_spend_spike": 1.0,
            "balance_trajectory_slope": -28.0,
            "account_age_years": 8.4,
        },
        "signals": [
            {
                "type": "Invoice Payment Missing",
                "description": "Expected $18,000 TechCorp invoice now 21 days past due date — exceeds net-30 terms by 9 days",
                "detected_at": d(21) + "T10:15:00",
                "weight": 0.48,
            },
            {
                "type": "Employee Payroll at Risk",
                "description": "Next employee payroll run of $8,500 due in 9 days. Current balance $3,100 is insufficient without invoice receipt.",
                "detected_at": d(2) + "T10:15:00",
                "weight": 0.38,
            },
            {
                "type": "Business Cash Flow Deterioration",
                "description": "Business account burn rate: -$28/day. Without invoice, runway is 11 days.",
                "detected_at": d(2) + "T10:15:00",
                "weight": 0.14,
            },
        ],
    },
    {
        "id": "fe_007",
        "customer_id": "cust_007",
        "customer_name": "Emily Chen",
        "segment": "retail",
        "friction_type": "chronic_overdraft_risk",
        "severity": "medium",
        "detected_at": d(2) + "T11:30:00",
        "status": "pending",
        "classification_confidence": 0.50,
        "trust_score": 55.0,
        "trust_direction": "stable",
        "features": {
            "income_timing_variance": 1.5,
            "income_amount_variance": 0.03,
            "days_since_last_payroll": 14,
            "days_until_next_autopay": 1,
            "projected_balance_at_autopay": -1170.0,
            "overdraft_risk_score": 0.71,
            "fees_last_30_days": 0,
            "medical_spend_spike": 1.0,
            "balance_trajectory_slope": -5.0,
            "account_age_years": 1.1,
        },
        "signals": [
            {
                "type": "Chronic Autopay Collision — Month 3",
                "description": "Rent ($1,100) and student loan ($380) auto-pay on the same date — third consecutive month with balance below $500 at collision point",
                "detected_at": d(29) + "T11:30:00",
                "weight": 0.50,
            },
            {
                "type": "Pre-Collision Balance Alert",
                "description": "Current balance $310 ahead of April 3 autopay collision: projected balance -$1,170 if both process on schedule",
                "detected_at": d(2) + "T11:30:00",
                "weight": 0.35,
            },
            {
                "type": "Structural Cash Flow Gap",
                "description": "Monthly fixed obligations ($1,480 rent + loan) consume 70% of take-home pay — leaving $620/month for all variable expenses",
                "detected_at": d(60) + "T11:30:00",
                "weight": 0.15,
            },
        ],
    },
    {
        "id": "fe_008",
        "customer_id": "cust_008",
        "customer_name": "David Park",
        "segment": "premier",
        "friction_type": "income_disruption",
        "severity": "low",
        "detected_at": d(8) + "T08:00:00",
        "status": "pending",
        "classification_confidence": 0.60,
        "trust_score": 94.0,
        "trust_direction": "stable",
        "features": {
            "income_timing_variance": 12.0,
            "income_amount_variance": 0.30,
            "days_since_last_payroll": 22,
            "days_until_next_autopay": 5,
            "projected_balance_at_autopay": 80700.0,
            "overdraft_risk_score": 0.18,
            "fees_last_30_days": 0,
            "medical_spend_spike": 1.0,
            "balance_trajectory_slope": -18.0,
            "account_age_years": 14.3,
        },
        "signals": [
            {
                "type": "Payroll Cessation",
                "description": "Regular $14,000/month NVIDIA payroll deposits have stopped — 22 days since last deposit. No replacement income detected.",
                "detected_at": d(14) + "T08:00:00",
                "weight": 0.60,
            },
            {
                "type": "Proactive Care Signal",
                "description": "Despite income gap, $81,265 account balance and investment portfolio suggest planned transition — likely retirement or career change",
                "detected_at": d(8) + "T08:00:00",
                "weight": 0.25,
            },
            {
                "type": "Wealth Management Opportunity",
                "description": "Customer has $5,000/month transfer to investment account — possible income planning and drawdown strategy discussion opportunity",
                "detected_at": d(8) + "T08:00:00",
                "weight": 0.15,
            },
        ],
    },
]

FRICTION_EVENTS_BY_ID = {fe["id"]: fe for fe in FRICTION_EVENTS}


# ---------------------------------------------------------------------------
# Banker Briefs
# ---------------------------------------------------------------------------
def _make_brief(fe_id: str) -> dict:
    fe = FRICTION_EVENTS_BY_ID[fe_id]
    cust = CUSTOMERS_BY_ID[fe["customer_id"]]
    return {"friction_event_id": fe_id, "customer_id": fe["customer_id"],
            "customer": cust, "friction_event": fe}


BRIEFS_RAW = {
    "fe_001": {
        "id": "brief_001",
        "friction_event_id": "fe_001",
        "customer_id": "cust_001",
        "situation_summary": (
            "Maria Santos is a 4-year retail customer whose bi-weekly payroll of $2,800 "
            "arrived 3 days late this cycle, leaving her with only $820 in her checking "
            "account — $580 short of tomorrow's $1,400 rent autopayment. "
            "This is an isolated timing issue with no prior hardship history; "
            "Maria's income is stable and her account is otherwise in good standing."
        ),
        "classification_confidence": 0.91,
        "friction_type": "timing_mismatch",
        "severity": "high",
        "tone_guidance": {
            "lead_with": "Acknowledge that you're reaching out because you noticed a potential timing issue and want to make sure everything is taken care of before anything processes.",
            "avoid": [
                "Do not say 'overdraft' — frame this as a timing gap, not a failure",
                "Do not ask if she is having financial trouble — this is a system timing issue",
                "Do not list fees or consequences first — lead with the solution",
                "Avoid sounding like a collections call — this is a proactive courtesy call",
            ],
            "suggested_opening": (
                "Hi Maria, this is Sarah from Wells Fargo — I'm calling because I noticed "
                "your payroll deposit landed a few days later than usual this cycle, and I "
                "wanted to reach out before your rent payment processes tomorrow to make "
                "sure we have a plan in place. I have a couple of options that might help."
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Proactive Fee Waiver",
                "description": "Pre-authorize a waiver of any overdraft or NSF fee that results from this specific timing gap. No action needed on the customer's end.",
                "eligible": True,
                "eligibility_reason": "Account age 4+ years with no prior hardship requests or chronic overdraft pattern. Fee waiver is within banker discretion for timing mismatch events.",
                "estimated_impact": "Prevents $35 fee. More importantly, demonstrates proactive care — strong relationship retention signal.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Payment Date Adjustment",
                "description": "Offer to reschedule the rent autopayment by 3–5 days to align with the payroll deposit cycle going forward.",
                "eligible": True,
                "eligibility_reason": "Timing mismatch classification confirmed. Customer's payroll is stable; a one-time date shift resolves the structural conflict.",
                "estimated_impact": "Permanently eliminates this recurring risk for approximately $1,400/month. Structural fix, not a Band-Aid.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Overdraft Protection Line",
                "description": "Introduce a small overdraft protection credit line ($500–$1,000) as a buffer for timing gaps.",
                "eligible": True,
                "eligibility_reason": "Customer has clean credit history and 4-year account tenure. Low risk profile suitable for introductory line.",
                "estimated_impact": "Provides $500–$1,000 safety buffer. Long-term prevention of fee accumulation from timing mismatches.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Hardship Plan",
                "description": "Enroll in Wells Fargo's financial hardship accommodation program for 90-day fee relief.",
                "eligible": False,
                "eligibility_reason": "Severity and situation do not meet hardship threshold — this is a timing issue, not a financial hardship. Offering this would feel disproportionate.",
                "estimated_impact": "Not applicable for this scenario.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_001_1",
                "timestamp": d(1) + "T08:14:22",
                "actor": "system",
                "action": "Friction event detected",
                "details": "Payroll timing anomaly + autopay collision risk identified via ML classifier (confidence: 91%)",
            },
            {
                "id": "audit_001_2",
                "timestamp": d(1) + "T08:14:45",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Brief created for Sarah Chen, Premier Banking. Policy options matched: 3 eligible of 4.",
            },
        ],
    },
    "fe_002": {
        "id": "brief_002",
        "friction_event_id": "fe_002",
        "customer_id": "cust_002",
        "situation_summary": (
            "James Okafor is a 9-year premier customer who has not received a payroll deposit "
            "in 42 days — suggesting a job transition or employment gap. His mortgage payment "
            "of $2,800 is due in 4 days, and while his current balance of $4,200 can cover it, "
            "his account will be under increasing pressure without new income. "
            "His strong 9-year history and investment account suggest this is a transitional "
            "moment, not a chronic problem — and the banker's call will be most effective "
            "if it treats him as the valued premier customer he is."
        ),
        "classification_confidence": 0.96,
        "friction_type": "income_disruption",
        "severity": "critical",
        "tone_guidance": {
            "lead_with": "Lead with acknowledgment of his long relationship and the fact that you're calling to make sure he has everything he needs during what may be a transition period. Frame this as a check-in from a relationship banker, not a risk management call.",
            "avoid": [
                "Do not mention 'risk' or 'concern' — frame as proactive support",
                "Do not ask directly 'are you still employed?' — ask if there has been any change in his situation",
                "Do not lead with the mortgage — lead with your relationship and the offer to help",
                "Avoid language that implies monitoring or surveillance — 'I was looking at your account' should be 'our system flagged something I wanted to personally follow up on'",
            ],
            "suggested_opening": (
                "Good morning James — this is Sarah from your Wells Fargo relationship team. "
                "I'm reaching out personally because I noticed a change in your account activity "
                "and wanted to connect directly. Whether you're in a transition, exploring new "
                "opportunities, or just taking time off, I want to make sure you know what "
                "support we have available and that your accounts are set up to work for you "
                "during this period."
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Proactive Fee Waiver",
                "description": "Pre-authorize fee waivers for any charges that arise during the income gap period.",
                "eligible": True,
                "eligibility_reason": "9-year premier account with zero prior fee history. Fee waiver is standard for premier customers experiencing documented income disruption.",
                "estimated_impact": "Prevents fee accumulation during gap period. Critical for trust preservation with a long-tenure premier customer.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Mortgage Payment Deferral",
                "description": "Offer a 30-day payment deferral on the upcoming mortgage payment while income situation is resolved.",
                "eligible": True,
                "eligibility_reason": "Income disruption classification confirmed. 9-year payment history with zero missed payments — highly eligible for deferral accommodation.",
                "estimated_impact": "Relieves immediate $2,800 pressure. Gives customer 30 days to establish new income or liquidate investments if needed.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Premier Bridge Line of Credit",
                "description": "Offer a temporary premier credit line to bridge the income gap with favorable terms.",
                "eligible": True,
                "eligibility_reason": "Excellent credit profile. Premier segment customers with this history qualify for bridge lines up to $25,000.",
                "estimated_impact": "Provides $25,000 bridge capacity. Prevents balance depletion and gives customer runway for income transition.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Premier Hardship Accommodation Plan",
                "description": "Full 90-day hardship plan: suspended fees, flexible payment terms, assigned relationship manager for weekly check-ins.",
                "eligible": True,
                "eligibility_reason": "Critical severity + 42-day income gap + upcoming mortgage obligation. Premier customer with 9-year history meets all hardship criteria.",
                "estimated_impact": "Comprehensive 90-day relief. Highest-impact option for retaining a premier customer through a difficult transition.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_002_1",
                "timestamp": d(14) + "T06:30:00",
                "actor": "system",
                "action": "Income gap detected",
                "details": "Expected payroll deposit did not arrive. Income gap flag set at 14 days.",
            },
            {
                "id": "audit_002_2",
                "timestamp": d(7) + "T06:30:00",
                "actor": "system",
                "action": "Friction event escalated to high priority",
                "details": "Income gap now 35 days. Mortgage due in 11 days. Severity upgraded to critical.",
            },
            {
                "id": "audit_002_3",
                "timestamp": d(7) + "T06:31:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Brief created for Sarah Chen, Premier Banking. All 4 policy options eligible.",
            },
        ],
    },
    "fe_003": {
        "id": "brief_003",
        "friction_event_id": "fe_003",
        "customer_id": "cust_003",
        "situation_summary": (
            "Priya Mehta is a 2-year retail customer who absorbed an unexpected $4,200 UCSF "
            "Medical Center charge last week — 4.3 times her historical average medical spend. "
            "To cover it, she transferred nearly all of her savings, leaving her with "
            "only $780 in combined balances. Her income is stable and her next paycheck "
            "arrives in one week, but she has no financial cushion if any unexpected "
            "expense arises before then."
        ),
        "classification_confidence": 0.88,
        "friction_type": "expense_spike",
        "severity": "medium",
        "tone_guidance": {
            "lead_with": "Lead with empathy — medical expenses are stressful regardless of income level. Acknowledge that unexpected medical costs can happen to anyone and that you're calling to make sure she has support.",
            "avoid": [
                "Do not lead with account balance numbers — let her share what she wants to share",
                "Do not ask about the nature of the medical issue",
                "Avoid saying 'you're almost out of money' — say 'your buffer is thinner than usual'",
                "Do not offer hardship plan first — start with practical near-term relief",
            ],
            "suggested_opening": (
                "Hi Priya, this is Sarah calling from Wells Fargo. I'm reaching out because "
                "I noticed a larger-than-usual medical charge on your account last week, and "
                "I just want to make sure you know about some options we have available "
                "to help with situations like this — no strings attached, just wanted to "
                "make sure you're aware."
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Fee Waiver — Medical Event",
                "description": "Pre-authorize waiver of any fees incurred within 30 days of the documented medical expense.",
                "eligible": True,
                "eligibility_reason": "Account age 2+ years, no chronic overdraft history. Medical expense spike is a qualifying event for fee waiver under WF policy.",
                "estimated_impact": "Prevents $35–$140 in potential fees during the recovery period. Demonstrates proactive care during a vulnerable moment.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Rent Payment Date Adjustment",
                "description": "Shift rent autopayment date by 7 days to align with next paycheck arrival.",
                "eligible": True,
                "eligibility_reason": "Timing adjustment is structurally appropriate — her paycheck arrives before the shifted date, eliminating the shortfall window.",
                "estimated_impact": "Prevents potential $35 NSF fee. Eliminates $870 balance shortfall risk before next paycheck.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Personal Credit Line Introduction",
                "description": "Offer a $2,000–$5,000 personal line of credit for unexpected expense coverage.",
                "eligible": True,
                "eligibility_reason": "Stable income, 2-year account tenure, clean credit history. Suitable for introductory personal line.",
                "estimated_impact": "Creates a $2,000–$5,000 safety net for future medical or emergency expenses without depleting savings.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Hardship Plan",
                "description": "90-day hardship accommodation for customers in financial distress.",
                "eligible": False,
                "eligibility_reason": "Medium severity with stable income. Hardship plan is available but likely unnecessary — simpler options are more appropriate here.",
                "estimated_impact": "Not recommended as a first option given stable income trajectory.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_003_1",
                "timestamp": d(7) + "T14:22:00",
                "actor": "system",
                "action": "Medical expense spike detected",
                "details": "$4,200 UCSF charge flagged — 4.3x 90-day average. Brief queued.",
            },
            {
                "id": "audit_003_2",
                "timestamp": d(7) + "T14:23:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Brief created for Sarah Chen. 3 of 4 options eligible.",
            },
        ],
    },
    "fe_004": {
        "id": "brief_004",
        "friction_event_id": "fe_004",
        "customer_id": "cust_004",
        "situation_summary": (
            "Robert Tan is a 12-year premier customer whose medical expenses have "
            "escalated from $280 per visit to $1,480 per visit over the past 60 days — "
            "a 4.8x increase likely tied to a health event requiring specialist care. "
            "He is also making regular caregiver transfers that increased 50% six weeks ago. "
            "His income is stable and balance is $6,200, but the combination of escalating "
            "medical costs and caregiver support is producing a steady monthly deficit that "
            "will materially impact his premier standing within 6–9 months if unaddressed."
        ),
        "classification_confidence": 0.93,
        "friction_type": "medical_financial_stress",
        "severity": "high",
        "tone_guidance": {
            "lead_with": "This is a sensitive situation that likely involves a personal health journey. Lead with care, not product. The goal of this call is to let him know the bank has noticed a pattern and is available to support — not to diagnose his situation.",
            "avoid": [
                "Do not reference medical details or ask about health — let him guide the conversation",
                "Do not use the word 'pattern' in a way that sounds like surveillance",
                "Do not lead with financial projections or 'you're spending more than you're saving'",
                "Avoid a clinical or analytical tone — this is a human call",
            ],
            "suggested_opening": (
                "Hello Robert, this is Sarah calling from your Wells Fargo relationship team. "
                "I wanted to reach out personally — I've been reviewing our premier accounts "
                "and noticed some changes in your account activity over the past few months. "
                "I just want to make sure you know that we have resources available, and "
                "I'd love to spend a few minutes understanding if there's anything we can "
                "do to make things easier on the financial side."
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Premier Fee Waiver",
                "description": "Waive all fees on the account for a 90-day period given the documented medical financial stress.",
                "eligible": True,
                "eligibility_reason": "12-year premier customer with zero fee history. Medical stress event qualifies for comprehensive fee waiver.",
                "estimated_impact": "Prevents any fee accumulation during stress period. Demonstrates institutional care for a long-standing premier relationship.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Flexible Payment Scheduling",
                "description": "Restructure autopayment dates and offer a payment holiday on any Wells Fargo products.",
                "eligible": True,
                "eligibility_reason": "Medical financial stress classification. 12-year payment history with zero delinquencies — highly eligible.",
                "estimated_impact": "Reduces monthly fixed obligation pressure. Creates flexibility for medical expense prioritization.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Home Equity Flex Line",
                "description": "Discuss accessing his existing home equity line for medical expense coverage at favorable rates.",
                "eligible": True,
                "eligibility_reason": "Customer holds a Home Equity Line product. Activating for medical expense coverage is a standard premier service.",
                "estimated_impact": "Provides up to $50,000 capacity at HELOC rates (vs. 24%+ medical payment plans). Significant interest savings.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Premier Hardship & Wealth Preservation Plan",
                "description": "Comprehensive 90-day hardship plan with assigned relationship manager, fee suspension, and wealth management review.",
                "eligible": True,
                "eligibility_reason": "High severity, sustained stress pattern over 60 days. 12-year premier customer with significant assets warrants comprehensive support.",
                "estimated_impact": "Full institutional support for a high-value customer navigating a health crisis. Relationship retention at highest risk.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_004_1",
                "timestamp": d(60) + "T07:45:00",
                "actor": "system",
                "action": "Medical spend escalation detected",
                "details": "Medical charges increasing over 30-day window. Monitoring flag set.",
            },
            {
                "id": "audit_004_2",
                "timestamp": d(41) + "T07:45:00",
                "actor": "system",
                "action": "Caregiver transfer increase detected",
                "details": "Caregiver transfers increased 50% — combined medical + caregiver signal elevated to high priority.",
            },
            {
                "id": "audit_004_3",
                "timestamp": d(2) + "T07:45:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Brief created. All 4 policy options eligible for 12-year premier customer.",
            },
            {
                "id": "audit_004_4",
                "timestamp": d(1) + "T14:22:00",
                "actor": "banker",
                "action": "Brief viewed",
                "details": "Sarah Chen reviewed brief. No action taken yet.",
            },
        ],
    },
    "fe_005": {
        "id": "brief_005",
        "friction_event_id": "fe_005",
        "customer_id": "cust_005",
        "situation_summary": (
            "Aisha Williams is a 3-year retail customer and gig economy worker whose "
            "irregular Uber and DoorDash earnings have collided with fixed autopayments, "
            "resulting in 4 overdraft fees totaling $140 in just 12 days. "
            "Her account is currently negative at -$42, and a $950 rent autopay "
            "is scheduled in 2 days — which will trigger a fifth fee. "
            "The root cause is structural: her variable income doesn't align "
            "with her fixed payment schedule, and without intervention, "
            "the fee cycle will worsen each month."
        ),
        "classification_confidence": 0.97,
        "friction_type": "fee_accumulation",
        "severity": "critical",
        "tone_guidance": {
            "lead_with": "Lead with the fact that you want to stop the fees before another one hits — time is of the essence. Be direct but warm. This customer needs action, not just empathy.",
            "avoid": [
                "Do not say 'you've had 4 overdraft fees' as an opener — it sounds like a lecture",
                "Do not imply the situation is her fault — gig income is variable by nature",
                "Do not offer generic financial advice — stick to specific, actionable options",
                "Avoid a clinical list of fees — frame it as 'I'd like to stop this before it happens again'",
            ],
            "suggested_opening": (
                "Hi Aisha, this is Sarah from Wells Fargo. I'm calling because I can see "
                "your account has been hit with some fees this month and there's a payment "
                "scheduled in the next couple of days that I'm worried will trigger another "
                "one. I'd like to walk you through a couple of options that could stop that "
                "from happening — do you have just a few minutes?"
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Fee Waiver — 4 Overdraft Fees",
                "description": "Waive all 4 overdraft fees ($140 total) incurred in the past 12 days as a courtesy reversal for documented gig income timing mismatch.",
                "eligible": True,
                "eligibility_reason": "3-year account history. Fee pattern is attributable to income timing mismatch, not chronic mismanagement. Waiver justified as structural relief.",
                "estimated_impact": "Returns $140 to customer immediately. Brings account to $98 positive — above zero but not enough for rent autopay.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Rent Payment Date Shift",
                "description": "Shift rent autopayment from April 4 to April 10 to allow time for next income deposit.",
                "eligible": True,
                "eligibility_reason": "Timing mismatch is the root cause. A date shift gives income time to arrive before rent processes.",
                "estimated_impact": "Prevents 5th overdraft fee ($35). Gives customer 6 additional days for income to arrive.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Gig Worker Overdraft Protection",
                "description": "Enroll in overdraft protection linked to a small credit line ($300–$500) for gap coverage between gig deposits.",
                "eligible": True,
                "eligibility_reason": "3-year account tenure. Gig income pattern documented. Overdraft protection is the appropriate structural solution.",
                "estimated_impact": "Eliminates overdraft fees permanently for gaps under $500. Long-term fix vs. repeated fee waivers.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Hardship Plan",
                "description": "90-day fee suspension and flexible payment terms for customers in financial distress.",
                "eligible": True,
                "eligibility_reason": "Critical severity, account currently negative, fee accumulation pattern. Hardship criteria met.",
                "estimated_impact": "90-day full fee protection. More appropriate for chronic cases — recommend trying overdraft protection first.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_005_1",
                "timestamp": d(12) + "T09:02:00",
                "actor": "system",
                "action": "First overdraft fee detected",
                "details": "Fee #1 of $35. Monitoring flag set for fee accumulation pattern.",
            },
            {
                "id": "audit_005_2",
                "timestamp": d(10) + "T09:02:00",
                "actor": "system",
                "action": "Fee accumulation threshold reached",
                "details": "Fee #2 detected. 2 fees in 3 days — threshold for brief generation met.",
            },
            {
                "id": "audit_005_3",
                "timestamp": d(6) + "T09:02:00",
                "actor": "system",
                "action": "Critical threshold exceeded",
                "details": "Fee #3 detected. 3 fees in 7 days — severity escalated to critical.",
            },
            {
                "id": "audit_005_4",
                "timestamp": d(1) + "T09:02:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Fee #4. Account negative. Brief generated with critical priority flag.",
            },
        ],
    },
    "fe_006": {
        "id": "brief_006",
        "friction_event_id": "fe_006",
        "customer_id": "cust_006",
        "situation_summary": (
            "Carlos Rivera is an 8-year small business customer whose primary client "
            "(TechCorp) is 21 days late on an $18,000 invoice payment. "
            "His business checking has $3,100 remaining, but employee payroll of $8,500 "
            "is due in 9 days — a $5,400 shortfall unless the invoice arrives. "
            "Carlos has a long, clean relationship with the bank and has never "
            "missed an employee payroll in 8 years. This is an external cash flow timing "
            "issue, not a business health problem."
        ),
        "classification_confidence": 0.89,
        "friction_type": "timing_mismatch",
        "severity": "high",
        "tone_guidance": {
            "lead_with": "Acknowledge that you're a relationship banker calling specifically because you noticed something in his business account and wanted to reach out personally. Small business owners appreciate proactive banker relationships — lead with that.",
            "avoid": [
                "Do not say 'we noticed your balance is low' — say 'I wanted to connect before payroll time'",
                "Do not ask about his clients or business situation in a way that sounds like due diligence",
                "Avoid making this feel like a credit conversation — lead with the relationship, not the product",
                "Do not reference the missing invoice amount specifically — let him share that context",
            ],
            "suggested_opening": (
                "Hi Carlos, this is Sarah from the Wells Fargo business banking team. "
                "I've been your relationship contact for a while now and I wanted to "
                "reach out personally — I can see payroll time is coming up in the next "
                "couple of weeks and I wanted to make sure you have everything you need. "
                "Do you have a few minutes to talk through what we have available?"
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Business Account Fee Waiver",
                "description": "Waive all business account fees for 60 days during the invoice delay period.",
                "eligible": True,
                "eligibility_reason": "8-year business relationship with zero fee history. Invoice delay is an external event, not business mismanagement.",
                "estimated_impact": "Prevents $50–$150 in fees. Meaningful gesture for an 8-year business relationship at a critical moment.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Payroll Float / Deferred Processing",
                "description": "Arrange a 10-day payroll float window to allow the invoice to arrive before the payroll run is processed.",
                "eligible": True,
                "eligibility_reason": "Business timing mismatch with documented invoice delay. 8-year relationship with zero payroll default history.",
                "estimated_impact": "Allows $8,500 payroll to process once invoice arrives. Preserves employee trust and business continuity.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Business Line of Credit Draw",
                "description": "Authorize a draw on his existing $50,000 Business Line of Credit to cover payroll while invoice is pending.",
                "eligible": True,
                "eligibility_reason": "Customer already holds a Business Line of Credit product. Emergency draw for payroll coverage is the designed use case.",
                "estimated_impact": "Covers $8,500 payroll immediately. Interest cost minimal for a 10–14 day bridge. Preserves business reputation.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Business Hardship Plan",
                "description": "90-day business hardship accommodation including fee suspension and flexible credit terms.",
                "eligible": False,
                "eligibility_reason": "Business is healthy — this is an isolated invoice delay, not financial distress. Hardship plan would be disproportionate and may concern the customer unnecessarily.",
                "estimated_impact": "Not recommended for this scenario.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_006_1",
                "timestamp": d(21) + "T10:15:00",
                "actor": "system",
                "action": "Expected invoice not received",
                "details": "Invoice detection model flagged missing regular client payment. Monitoring flag set.",
            },
            {
                "id": "audit_006_2",
                "timestamp": d(2) + "T10:15:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Payroll window risk identified. Brief generated with high priority.",
            },
        ],
    },
    "fe_007": {
        "id": "brief_007",
        "friction_event_id": "fe_007",
        "customer_id": "cust_007",
        "situation_summary": (
            "Emily Chen is a 1-year retail customer whose rent autopayment ($1,100) "
            "and student loan autopayment ($380) both process on the same date each month. "
            "This is the third consecutive month where her balance has been below $500 "
            "when both payments hit — creating a $1,170 shortfall on her current $310 balance. "
            "Her income is consistent, but her fixed monthly obligations consume 70% of "
            "take-home pay, leaving no buffer for the autopay collision date. "
            "A simple date shift would resolve this permanently."
        ),
        "classification_confidence": 0.85,
        "friction_type": "chronic_overdraft_risk",
        "severity": "medium",
        "tone_guidance": {
            "lead_with": "This is a systemic issue that Emily may not have fully noticed — she's been surviving it for 3 months but hasn't resolved it. Lead with the observation that you spotted a pattern and have an easy fix.",
            "avoid": [
                "Do not say 'you've been overdrafting every month' — say 'I noticed a recurring pattern I think I can help with'",
                "Do not make her feel like she's in trouble — this is a structural calendar issue",
                "Avoid discussing her overall budget — stay focused on the autopay date fix",
                "Do not offer a credit line aggressively — she's a newer customer; build the relationship first",
            ],
            "suggested_opening": (
                "Hi Emily, this is Sarah from Wells Fargo. I'm reaching out because I noticed "
                "a pattern in your account over the last few months — it looks like your rent "
                "and student loan both process on the same day, and your paycheck usually "
                "arrives just after. I think there's a simple fix that would take about "
                "two minutes and would completely eliminate this issue going forward — "
                "do you have a moment?"
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Proactive Fee Waiver",
                "description": "Waive any fees triggered by the April 3 autopay collision.",
                "eligible": True,
                "eligibility_reason": "Chronic pattern — not a customer choice. 1-year account with no prior intentional overdraft behavior. Fee waiver appropriate.",
                "estimated_impact": "Prevents $35–$70 in fees from tomorrow's autopay collision.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Student Loan Autopay Date Shift",
                "description": "Shift the student loan autopay from April 3 to April 8 — after her paycheck arrives — to permanently separate the two large autopayments.",
                "eligible": True,
                "eligibility_reason": "Chronic timing mismatch confirmed over 3 months. A date shift is the correct structural fix for this pattern.",
                "estimated_impact": "Permanently eliminates the autopay collision. Most impactful option here — changes the structural problem, not just the symptom.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Student Account Overdraft Protection",
                "description": "Enroll in overdraft protection for the student account to provide a small buffer on autopay dates.",
                "eligible": True,
                "eligibility_reason": "1-year student account. Overdraft protection is available and appropriate as a secondary safety net.",
                "estimated_impact": "Creates a $200–$500 buffer. Less ideal than the date shift, but useful as a secondary protection.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Hardship Plan",
                "description": "90-day hardship accommodation for customers in financial distress.",
                "eligible": False,
                "eligibility_reason": "Medium severity with stable income and a simple structural fix available. Hardship plan not warranted here.",
                "estimated_impact": "Not recommended — simpler options address the root cause.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_007_1",
                "timestamp": d(87) + "T11:30:00",
                "actor": "system",
                "action": "Month 1: Autopay collision detected",
                "details": "Rent + student loan on same date. Balance below $500 at collision point. Monitoring flag set.",
            },
            {
                "id": "audit_007_2",
                "timestamp": d(58) + "T11:30:00",
                "actor": "system",
                "action": "Month 2: Pattern confirmed",
                "details": "Second month autopay collision. Chronic risk flag elevated.",
            },
            {
                "id": "audit_007_3",
                "timestamp": d(29) + "T11:30:00",
                "actor": "system",
                "action": "Month 3: Chronic classification triggered",
                "details": "Third consecutive collision. Brief queued for banker review.",
            },
            {
                "id": "audit_007_4",
                "timestamp": d(2) + "T11:30:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "Month 4 collision imminent (April 3). Brief generated with medium priority.",
            },
        ],
    },
    "fe_008": {
        "id": "brief_008",
        "friction_event_id": "fe_008",
        "customer_id": "cust_008",
        "situation_summary": (
            "David Park is a 14-year premier customer whose $14,000 monthly NVIDIA payroll "
            "stopped 22 days ago with no replacement income detected. "
            "However, his $81,265 checking balance, active investment account, "
            "and CD holdings provide substantial cushion — this is almost certainly "
            "a planned retirement or voluntary transition, not a crisis. "
            "The opportunity here is a proactive wealth management conversation: "
            "helping David structure income from his investment assets "
            "rather than waiting for him to call in a moment of stress."
        ),
        "classification_confidence": 0.82,
        "friction_type": "income_disruption",
        "severity": "low",
        "tone_guidance": {
            "lead_with": "This is a relationship-deepening call, not a risk call. Lead with congratulations or acknowledgment of a life transition. This is likely a celebratory moment for David — treat it that way unless he indicates otherwise.",
            "avoid": [
                "Do not frame this as a 'concern' or 'flag' — this is a life transition check-in",
                "Do not say 'we noticed your income stopped' — say 'I wanted to connect as you move into this new chapter'",
                "Do not lead with any financial products — lead with relationship and congratulations",
                "Avoid any language that implies worry about his finances",
            ],
            "suggested_opening": (
                "Good morning David — this is Sarah from your Wells Fargo relationship team. "
                "I noticed a change in your account that made me think you might be stepping "
                "into an exciting new chapter, and I wanted to personally reach out. "
                "Whether it's retirement, a new venture, or something else entirely, "
                "I'd love to connect and make sure your banking is set up to work "
                "exactly the way you need it going forward."
            ),
        },
        "policy_options": [
            {
                "id": "opt_fee_waiver",
                "title": "Premier Account Fee Waiver",
                "description": "Confirm ongoing fee waiver for premier status maintenance during transition period.",
                "eligible": True,
                "eligibility_reason": "14-year premier customer. Fee waiver is standard for premier accounts regardless of income change.",
                "estimated_impact": "Maintains premier relationship benefits. Prevents any inadvertent fee during transition.",
                "requires_approval": False,
            },
            {
                "id": "opt_payment_reschedule",
                "title": "Autopayment Review & Adjustment",
                "description": "Review and restructure all autopayments to align with new income source (e.g., investment distributions or Social Security).",
                "eligible": True,
                "eligibility_reason": "Income source change warrants autopayment restructuring. Standard premier transition service.",
                "estimated_impact": "Ensures all autopayments align with new income timing from day one of retirement/transition.",
                "requires_approval": False,
            },
            {
                "id": "opt_credit_intro",
                "title": "Wealth Management Income Planning",
                "description": "Connect David with a WF Wealth Management advisor to structure systematic investment withdrawals as replacement income.",
                "eligible": True,
                "eligibility_reason": "Active investment account + CD holdings + high-value premier customer. Wealth transition planning is the correct product here.",
                "estimated_impact": "Optimizes tax efficiency of income drawdown. Preserves wealth while creating structured cash flow. Highest-value option for this scenario.",
                "requires_approval": False,
            },
            {
                "id": "opt_hardship",
                "title": "Hardship Plan",
                "description": "90-day financial hardship accommodation.",
                "eligible": False,
                "eligibility_reason": "Low severity, large savings cushion, no signs of distress. Offering hardship would be inappropriate and potentially offensive to this customer.",
                "estimated_impact": "Not applicable.",
                "requires_approval": True,
                "approval_type": "Manager Approval Required",
            },
        ],
        "audit_log": [
            {
                "id": "audit_008_1",
                "timestamp": d(14) + "T08:00:00",
                "actor": "system",
                "action": "Income gap detected — 14 days",
                "details": "Expected payroll not received. Monitoring flag set. Low severity assigned given large balance.",
            },
            {
                "id": "audit_008_2",
                "timestamp": d(8) + "T08:00:00",
                "actor": "system",
                "action": "Banker brief generated",
                "details": "22-day income gap. Proactive care opportunity identified. Low severity maintained — not a crisis.",
            },
        ],
    },
}
