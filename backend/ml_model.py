import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

FEATURE_NAMES = [
    'income_timing_variance',      # std dev of days between payroll deposits
    'income_amount_variance',       # coefficient of variation of payroll amounts (0-1)
    'days_since_last_payroll',      # days since most recent income deposit
    'days_until_next_autopay',      # days until next scheduled large autopayment
    'projected_balance_at_autopay', # estimated balance when next autopay hits (can be negative)
    'overdraft_risk_score',         # 0-1 composite risk score
    'fees_last_30_days',            # count of fee transactions in last 30 days
    'medical_spend_spike',          # ratio of recent medical to 90-day avg (1.0 = normal)
    'balance_trajectory_slope',     # dollars/day change in balance over 30 days
    'account_age_years',            # account age in years
]

CLASSES = [
    'timing_mismatch',
    'income_disruption',
    'expense_spike',
    'chronic_overdraft_risk',
    'fee_accumulation',
    'medical_financial_stress',
]


def generate_synthetic_training_data(n_samples: int = 500, random_state: int = 42) -> tuple:
    """Generate labeled training data for the friction classifier."""
    rng = np.random.default_rng(random_state)
    X = []
    y = []

    per_class = n_samples // len(CLASSES)

    def clip(val, lo, hi):
        return float(np.clip(val, lo, hi))

    for _ in range(per_class):
        # timing_mismatch: payroll is late, autopay is imminent, balance is tight
        X.append([
            clip(rng.normal(4.0, 1.5), 1.0, 12.0),   # moderate timing variance
            clip(rng.normal(0.05, 0.02), 0.0, 0.25),   # low amount variance
            clip(rng.normal(18.0, 3.0), 10.0, 30.0),   # payroll was recent-ish but off schedule
            clip(rng.normal(1.5, 1.0), 0.0, 5.0),      # autopay very soon
            clip(rng.normal(-200.0, 300.0), -1500.0, 500.0),  # projected balance negative/tight
            clip(rng.normal(0.55, 0.10), 0.3, 0.85),   # moderate overdraft risk
            clip(rng.normal(0.8, 0.7), 0.0, 3.0),      # few fees
            clip(rng.normal(1.0, 0.2), 0.5, 2.0),      # normal medical spend
            clip(rng.normal(-15.0, 20.0), -80.0, 10.0),# slightly negative trajectory
            clip(rng.normal(4.0, 2.0), 0.5, 15.0),     # mid-tenure account
        ])
        y.append('timing_mismatch')

    for _ in range(per_class):
        # income_disruption: no payroll for weeks, balance declining, autopay coming
        X.append([
            clip(rng.normal(12.0, 4.0), 5.0, 25.0),    # high timing variance
            clip(rng.normal(0.4, 0.15), 0.1, 0.8),     # high amount variance
            clip(rng.normal(38.0, 8.0), 20.0, 65.0),   # long time since payroll
            clip(rng.normal(4.0, 2.0), 1.0, 12.0),     # autopay coming soon
            clip(rng.normal(-800.0, 500.0), -3000.0, 200.0),  # very negative projected balance
            clip(rng.normal(0.82, 0.10), 0.6, 1.0),    # high overdraft risk
            clip(rng.normal(0.5, 0.5), 0.0, 2.0),      # few fees
            clip(rng.normal(1.0, 0.2), 0.5, 2.0),      # normal medical
            clip(rng.normal(-45.0, 20.0), -120.0, -5.0), # strongly negative trajectory
            clip(rng.normal(7.0, 3.0), 1.0, 20.0),     # established account
        ])
        y.append('income_disruption')

    for _ in range(per_class):
        # expense_spike: sudden large expense, balance dropped sharply, income otherwise stable
        X.append([
            clip(rng.normal(1.5, 0.8), 0.0, 5.0),      # low timing variance (regular payroll)
            clip(rng.normal(0.04, 0.02), 0.0, 0.15),   # low amount variance
            clip(rng.normal(7.0, 3.0), 1.0, 15.0),     # recent payroll
            clip(rng.normal(8.0, 4.0), 2.0, 20.0),     # autopay not imminent
            clip(rng.normal(-600.0, 400.0), -2000.0, 200.0),  # projected balance tight from spike
            clip(rng.normal(0.50, 0.15), 0.25, 0.80),  # moderate overdraft risk
            clip(rng.normal(0.5, 0.5), 0.0, 2.0),      # few fees
            clip(rng.normal(3.5, 1.0), 1.5, 7.0),      # HIGH medical spike
            clip(rng.normal(-60.0, 20.0), -150.0, -10.0), # negative slope from spike
            clip(rng.normal(3.0, 1.5), 0.5, 10.0),     # mid-tenure
        ])
        y.append('expense_spike')

    for _ in range(per_class):
        # chronic_overdraft_risk: near-zero balance repeatedly, regular income but not enough
        X.append([
            clip(rng.normal(2.0, 1.0), 0.0, 6.0),      # regular payroll timing
            clip(rng.normal(0.06, 0.03), 0.0, 0.20),   # low amount variance
            clip(rng.normal(10.0, 4.0), 3.0, 20.0),    # recent payroll
            clip(rng.normal(2.0, 1.5), 0.0, 7.0),      # autopay soon
            clip(rng.normal(-100.0, 200.0), -800.0, 300.0), # projected balance near zero
            clip(rng.normal(0.68, 0.12), 0.45, 0.95),  # high-ish overdraft risk
            clip(rng.normal(2.5, 1.0), 0.0, 5.0),      # moderate fees (recurring pattern)
            clip(rng.normal(1.0, 0.15), 0.6, 1.8),     # normal medical
            clip(rng.normal(-8.0, 15.0), -50.0, 10.0), # flat/slightly negative
            clip(rng.normal(1.5, 0.8), 0.5, 5.0),      # newer account
        ])
        y.append('chronic_overdraft_risk')

    for _ in range(per_class):
        # fee_accumulation: multiple fees in short window, irregular gig income
        X.append([
            clip(rng.normal(8.0, 3.0), 3.0, 18.0),     # high timing variance (gig income)
            clip(rng.normal(0.35, 0.15), 0.1, 0.70),   # high amount variance (gig)
            clip(rng.normal(5.0, 3.0), 1.0, 12.0),     # recent-ish deposit
            clip(rng.normal(3.0, 2.0), 0.0, 8.0),      # autopay coming
            clip(rng.normal(-300.0, 250.0), -1200.0, 100.0), # tight balance
            clip(rng.normal(0.72, 0.12), 0.5, 0.95),   # high overdraft risk
            clip(rng.normal(4.5, 1.0), 2.0, 8.0),      # MANY fees
            clip(rng.normal(1.0, 0.2), 0.5, 2.0),      # normal medical
            clip(rng.normal(-20.0, 25.0), -100.0, 20.0), # negative trajectory
            clip(rng.normal(3.0, 1.5), 0.5, 8.0),      # mid-tenure
        ])
        y.append('fee_accumulation')

    for _ in range(per_class):
        # medical_financial_stress: escalating medical spend + declining balance + older
        X.append([
            clip(rng.normal(2.0, 1.0), 0.0, 6.0),      # regular payroll
            clip(rng.normal(0.05, 0.02), 0.0, 0.15),   # stable income
            clip(rng.normal(8.0, 3.0), 2.0, 18.0),     # recent payroll
            clip(rng.normal(10.0, 5.0), 3.0, 25.0),    # autopay not immediate
            clip(rng.normal(-400.0, 300.0), -1500.0, 100.0), # projected tight
            clip(rng.normal(0.60, 0.12), 0.35, 0.90),  # moderate-high overdraft risk
            clip(rng.normal(0.5, 0.5), 0.0, 2.0),      # few fees
            clip(rng.normal(4.5, 1.2), 2.0, 8.0),      # HIGH sustained medical spike
            clip(rng.normal(-30.0, 15.0), -80.0, -5.0),# declining balance
            clip(rng.normal(11.0, 4.0), 3.0, 20.0),    # longer tenure
        ])
        y.append('medical_financial_stress')

    # Add noise samples to handle remaining
    remaining = n_samples - len(y)
    for i in range(remaining):
        cls = CLASSES[i % len(CLASSES)]
        idx = y.index(cls)
        noise_sample = np.array(X[idx]) + rng.normal(0, 0.5, len(FEATURE_NAMES))
        X.append(noise_sample.tolist())
        y.append(cls)

    return np.array(X), y


# Global model instance
_classifier: RandomForestClassifier | None = None
_scaler: StandardScaler | None = None


def train_model() -> None:
    """Train the friction classifier and print evaluation metrics."""
    global _classifier, _scaler

    print("\n" + "=" * 60)
    print("LATITUDE — Friction Classifier Training")
    print("=" * 60)

    X, y = generate_synthetic_training_data(n_samples=500)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    _scaler = StandardScaler()
    X_train_scaled = _scaler.fit_transform(X_train)
    X_test_scaled = _scaler.transform(X_test)

    _classifier = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        class_weight='balanced',
    )
    _classifier.fit(X_train_scaled, y_train)

    y_pred = _classifier.predict(X_test_scaled)
    accuracy = (_classifier.score(X_test_scaled, y_test) * 100)
    print(f"\nHoldout accuracy: {accuracy:.1f}%")

    # Cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    X_scaled_all = _scaler.transform(X)
    cv_scores = cross_val_score(_classifier, X_scaled_all, y, cv=cv, scoring='accuracy')
    print(f"Cross-val (5-fold): {cv_scores.mean()*100:.1f}% ± {cv_scores.std()*100:.1f}%")

    # Classification report
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=CLASSES))

    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred, labels=CLASSES)
    print("Confusion Matrix (rows=actual, cols=predicted):")
    label_short = ['timing', 'income', 'expense', 'overdraft', 'fee', 'medical']
    header = "        " + "  ".join(f"{s:>9}" for s in label_short)
    print(header)
    for i, row in enumerate(cm):
        cells = "  ".join(f"{'['+str(v)+']':>9}" if i == j else f"{v:>9}" for j, v in enumerate(row))
        print(f"  {label_short[i]:>9}  {cells}")

    # Feature importance
    print("\nFeature Importances:")
    importances = sorted(zip(FEATURE_NAMES, _classifier.feature_importances_), key=lambda x: -x[1])
    for name, imp in importances:
        bar = '█' * int(imp * 60)
        print(f"  {name:<35} {imp:.3f}  {bar}")

    print("=" * 60 + "\n")
    evaluate_against_customers()


def evaluate_against_customers() -> None:
    """Run classifier against all 8 real customer feature vectors and report accuracy."""
    from data import FRICTION_EVENTS

    print("\n" + "=" * 60)
    print("LATITUDE — Real Customer Prediction Eval")
    print("=" * 60)

    correct = 0
    for event in FRICTION_EVENTS:
        name = event["customer_name"]
        expected = event["friction_type"]
        confidence_stored = event["classification_confidence"]
        predicted, confidence, probs = classify_friction(event["features"])
        match = predicted == expected
        correct += int(match)
        status = "✓" if match else "✗"
        print(
            f"  {status}  {name:<20}  expected={expected:<25}  "
            f"predicted={predicted:<25}  conf={confidence:.2f}  "
            f"(stored={confidence_stored:.2f})"
        )

    print(f"\n  Result: {correct}/8 correct  ({correct/8*100:.0f}%)")
    print("=" * 60 + "\n")


def classify_friction(features: dict) -> tuple[str, float, dict]:
    """
    Classify friction type from engineered features.
    Returns (friction_type, confidence, class_probabilities).
    """
    if _classifier is None or _scaler is None:
        raise RuntimeError("Model not trained. Call train_model() first.")

    feature_vector = np.array([[features.get(f, 0.0) for f in FEATURE_NAMES]])
    scaled = _scaler.transform(feature_vector)

    predicted_class = _classifier.predict(scaled)[0]
    probabilities = _classifier.predict_proba(scaled)[0]
    confidence = float(np.max(probabilities))

    class_probs = {
        cls: float(prob)
        for cls, prob in zip(_classifier.classes_, probabilities)
    }

    return predicted_class, confidence, class_probs
