import re
from typing import Optional, Dict
import math

# Regex for parsing user messages
AMOUNT_RE = re.compile(r"(?:(?:KES|KSh|Ksh|kes|shs|sh)\s?)?(\d{2,9}(?:[,\.]\d{1,2})?)")
DURATION_RE = re.compile(r"(\d+)\s*(month|months|week|weeks|year|years|day|days)")
GOAL_RE = re.compile(r"for (.+)$", re.IGNORECASE)

# --- NLU: Intent detection ---
def predict_intent(text: str) -> str:
    t = text.lower()
    if any(w in t for w in ["loan", "borrow", "microloan"]):
        return "apply_loan"
    if any(w in t for w in ["save", "savings", "save up"]):
        return "save_money"
    if any(w in t for w in ["budget", "spend", "expenses"]):
        return "budget_help"
    if any(w in t for w in ["advice", "help", "how to"]):
        return "financial_advice"
    return "unknown"

# --- Extract entities from user text ---
def extract_entities(text: str) -> Dict:
    ents = {}
    m = AMOUNT_RE.search(text)
    if m:
        amt = m.group(1).replace(",", "")
        try:
            ents["amount"] = float(amt)
        except:
            pass
    m2 = DURATION_RE.search(text)
    if m2:
        ents["duration_value"] = int(m2.group(1))
        ents["duration_unit"] = m2.group(2)
    m3 = GOAL_RE.search(text)
    if m3:
        goal = m3.group(1).strip()
        goal = re.sub(r'[?.!]$', '', goal)
        ents["goal"] = goal
    return ents

# --- Savings plan ---
def generate_savings_plan(income: Optional[float], amount: float, duration_value: int, duration_unit: str):
    if duration_unit.startswith("week"):
        months = max(1, math.ceil(duration_value / 4))
    elif duration_unit.startswith("year"):
        months = duration_value * 12
    elif duration_unit.startswith("day"):
        months = max(1, math.ceil(duration_value / 30))
    else:
        months = max(1, duration_value)

    monthly_required = amount / months
    plan = {
        "goal_amount": amount,
        "timeline_months": months,
        "monthly_required": round(monthly_required, 2),
    }
    if income:
        percent = (monthly_required / income) * 100 if income > 0 else None
        plan["percent_of_income"] = round(percent, 2) if percent is not None else None
        plan["advice"] = "If monthly_required exceeds 50% of income, consider extending timeline or reducing target."
    else:
        plan["advice"] = "Provide monthly income to get personalized percent-of-income suggestion."
    return plan

# --- Microloan recommendation ---
def recommend_microloan(user_income: Optional[float], amount: float, purpose: Optional[str] = None):
    rec = {"recommended_type": "informal", "rationale": "", "sample_terms": {}}
    if user_income and user_income > 0:
        ratio = amount / user_income
        if ratio <= 0.5:
            rec["recommended_type"] = "mobile_loan"
            rec["rationale"] = "Loan amount is <=50% of monthly income — mobile loans may be accessible but often with higher rates."
            rec["sample_terms"] = {"approx_interest_pct_per_month": 5.0, "tenure_months": 1}
        elif ratio <= 3:
            rec["recommended_type"] = "microfinance_institution"
            rec["rationale"] = "Loan amount requires an MFI or small bank product with longer tenor."
            rec["sample_terms"] = {"approx_interest_pct_per_annum": 18.0, "tenure_months": 6}
        else:
            rec["recommended_type"] = "group_mfi_or_collateral"
            rec["rationale"] = "Large loan relative to income; consider group lending, collateral, or guarantors."
            rec["sample_terms"] = {"approx_interest_pct_per_annum": 20.0, "tenure_months": 12}
    else:
        rec["recommended_type"] = "mobile_loan_or_mfi"
        rec["rationale"] = "Provide income info to get accurate recommendation. Start small with mobile loans or MFI."
        rec["sample_terms"] = {"approx_interest_pct_per_month": 5.0}
    if purpose:
        rec["purpose_note"] = f"Because your purpose is '{purpose}', consider lenders that support business or education loans."
    return rec

# --- Handle message ---
def handle_message(user_income: Optional[float], message: str) -> Dict:
    intent = predict_intent(message)
    entities = extract_entities(message)
    reply = "Sorry, I couldn't understand. Can you rephrase?"
    suggestion = None

    if intent == "save_money":
        amount = entities.get("amount")
        dur_val = entities.get("duration_value", 1)
        dur_unit = entities.get("duration_unit", "months")
        if not amount:
            reply = "How much do you want to save and by when? (e.g., 'Save 10000 in 6 months')"
        else:
            plan = generate_savings_plan(user_income, amount, dur_val, dur_unit)
            reply = f"I created a savings plan: Save {plan['monthly_required']} per month for {plan['timeline_months']} month(s)."
            suggestion = {"plan": plan}

    elif intent == "apply_loan":
        amount = entities.get("amount", 0)
        purpose = entities.get("goal")
        rec = recommend_microloan(user_income, amount, purpose)
        reply = f"I recommend: {rec['recommended_type']}. {rec.get('rationale')}"
        suggestion = {"recommendation": rec}

    elif intent == "budget_help":
        reply = "Let's build a simple budget. Tell me your monthly income and main expense categories (e.g., rent, food, transport)."

    elif intent == "financial_advice":
        reply = "Start by tracking all income and expenses for one month. Save at least a small amount regularly, even KES 50 weekly helps build a habit."

    else:
        reply = "I can help with saving plans, loan recommendations, budgeting, and basic financial tips. Try: 'I want to save 5000 in 3 months' or 'I need a loan of 20000 for business'."

    return {
        "reply": reply,
        "intent": intent,
        "entities": entities,
        "suggestion": suggestion
    }
