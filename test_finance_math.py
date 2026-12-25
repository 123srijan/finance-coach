import unittest
from decimal import Decimal
from datetime import date
from types import SimpleNamespace

from finance_coach.services.finance_math import (
    to_decimal,
    calculate_monthly_summary,
    evaluate_budgets,
    evaluate_goal,
)
from finance_coach.services.insights import generate_insights
from finance_coach.services.csv_export import transactions_to_csv
from finance_coach.services.i18n import get_translator


class TestFinanceServices(unittest.TestCase):
    def test_monthly_summary_and_net_balance(self):
        txs = [
            SimpleNamespace(tx_type="income", category="Salary", amount=Decimal("50000.00")),
            SimpleNamespace(tx_type="expense", category="Food", amount=Decimal("8250.50")),
            SimpleNamespace(tx_type="expense", category="Rent", amount=Decimal("15000.00")),
        ]
        s = calculate_monthly_summary(txs)
        self.assertEqual(s["income"], Decimal("50000.00"))
        self.assertEqual(s["expenses"], Decimal("23250.50"))
        self.assertEqual(s["net_balance"], Decimal("26749.50"))
        self.assertEqual(s["savings_rate"], Decimal("53.5"))
        self.assertEqual(s["category_totals"]["Food"], Decimal("8250.50"))

    def test_zero_income_safe(self):
        txs = [SimpleNamespace(tx_type="expense", category="Food", amount=Decimal("500.00"))]
        s = calculate_monthly_summary(txs)
        self.assertEqual(s["income"], Decimal("0.00"))
        self.assertEqual(s["net_balance"], Decimal("-500.00"))
        self.assertEqual(s["savings_rate"], Decimal("0.0"))

    def test_budget_evaluation(self):
        budgets = [
            SimpleNamespace(id=1, category="Food", limit_amount=Decimal("5000.00")),
            SimpleNamespace(id=2, category="Rent", limit_amount=Decimal("10000.00")),
        ]
        res = evaluate_budgets(budgets, {"Food": Decimal("5500.00"), "Rent": Decimal("8500.00")})
        self.assertTrue(res[0]["overspent"])
        self.assertEqual(res[0]["remaining"], Decimal("-500.00"))
        self.assertFalse(res[1]["overspent"])
        self.assertTrue(res[1]["near_limit"])

    def test_goal_evaluation(self):
        g = evaluate_goal("10000", "2500")
        self.assertEqual(g["remaining"], Decimal("7500.00"))
        self.assertEqual(g["percent_complete"], Decimal("25.0"))

    def test_insights_generation(self):
        cur = {"income": Decimal("40000.00"), "expenses": Decimal("25000.00"), "net_balance": Decimal("15000.00"), "savings_rate": Decimal("37.5")}
        prev = {"income": Decimal("40000.00"), "expenses": Decimal("20000.00"), "net_balance": Decimal("20000.00"), "savings_rate": Decimal("50.0")}
        ins = generate_insights("2026-12", cur, "2026-11", prev, [])
        self.assertTrue(any("increased by 25.0%" in i["title"] for i in ins))

    def test_csv_export(self):
        txs = [SimpleNamespace(tx_date=date(2026, 12, 1), tx_type="expense", category="Food", description="Groceries", amount=Decimal("450.00"))]
        out = transactions_to_csv(txs)
        self.assertIn("Date,Type,Category,Description,Amount", out)
        self.assertIn("2026-12-01,expense,Food,Groceries,450.00", out)

    def test_i18n_en_and_hi(self):
        t_en = get_translator("en")
        t_hi = get_translator("hi")
        self.assertEqual(t_en("app_name"), "Finance Coach")
        self.assertEqual(t_hi("app_name"), "फाइनेंस कोच")


if __name__ == "__main__":
    unittest.main()
