import pandas as pd
import json
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent / "fraud_data"

class FraudAnalysisTools:
    """Tools for fraud investigation and transaction analysis"""

    def __init__(self):
        self.customers = pd.read_csv(DATA_DIR / "customers.csv")
        self.transactions = pd.read_csv(DATA_DIR / "transactions.csv")
        self.cases = pd.read_csv(DATA_DIR / "fraud_cases.csv")
        self.investigation_log = []

    def search_transactions(self, customer_id: str = None, min_amount: float = None,
                          max_amount: float = None, status: str = None) -> str:
        """Search transactions by customer, amount range, or status"""
        results = self.transactions.copy()

        if customer_id:
            results = results[results['customer_id'] == customer_id]
        if min_amount is not None:
            results = results[results['amount'] >= min_amount]
        if max_amount is not None:
            results = results[results['amount'] <= max_amount]
        if status:
            results = results[results['status'] == status]

        if len(results) == 0:
            return json.dumps({"status": "success", "count": 0, "transactions": []})

        return json.dumps({
            "status": "success",
            "count": len(results),
            "transactions": results.to_dict('records')
        })

    def get_customer_info(self, customer_id: str) -> str:
        """Get customer profile and risk assessment"""
        customer = self.customers[self.customers['customer_id'] == customer_id]

        if customer.empty:
            return json.dumps({"status": "error", "message": f"Customer {customer_id} not found"})

        cust_data = customer.iloc[0].to_dict()
        cust_transactions = self.transactions[self.transactions['customer_id'] == customer_id]

        return json.dumps({
            "status": "success",
            "customer": cust_data,
            "transaction_count": len(cust_transactions),
            "total_volume": float(cust_transactions['amount'].sum()),
            "flagged_transactions": len(cust_transactions[cust_transactions['status'] != 'completed'])
        })

    def analyze_patterns(self, customer_id: str) -> str:
        """Detect suspicious patterns in customer transactions"""
        cust_txns = self.transactions[self.transactions['customer_id'] == customer_id]

        if cust_txns.empty:
            return json.dumps({"status": "success", "patterns": [], "risk_indicators": []})

        patterns = []
        risk_indicators = []

        # High-value transactions
        high_value = cust_txns[cust_txns['amount'] > 2000]
        if len(high_value) > 0:
            patterns.append(f"Found {len(high_value)} high-value transactions (>$2000)")
            risk_indicators.append("high_value_activity")

        # International transactions
        intl_txns = cust_txns[cust_txns['country'] != 'USA']
        if len(intl_txns) > 0:
            patterns.append(f"Found {len(intl_txns)} international transactions")
            risk_indicators.append("international_activity")

        # Cryptocurrency activity
        crypto = cust_txns[cust_txns['category'] == 'Cryptocurrency']
        if len(crypto) > 0:
            patterns.append(f"Cryptocurrency activity detected: {len(crypto)} transactions")
            risk_indicators.append("crypto_activity")

        # Blocked/flagged transactions
        blocked = cust_txns[cust_txns['status'] != 'completed']
        if len(blocked) > 0:
            patterns.append(f"{len(blocked)} transactions blocked or flagged by system")
            risk_indicators.append("system_blocks")

        # Unusual hours (after 2 AM)
        cust_txns = cust_txns.copy()
        cust_txns['hour'] = pd.to_datetime(cust_txns['timestamp']).dt.hour
        night_txns = cust_txns[cust_txns['hour'] >= 2]
        night_txns = night_txns[night_txns['hour'] <= 5]
        if len(night_txns) > 0:
            patterns.append(f"Unusual activity during night hours: {len(night_txns)} transactions")
            risk_indicators.append("unusual_hours")

        return json.dumps({
            "status": "success",
            "customer_id": customer_id,
            "patterns": patterns,
            "risk_indicators": risk_indicators,
            "total_transactions": len(cust_txns)
        })

    def calculate_risk_score(self, customer_id: str) -> str:
        """Calculate fraud risk score for a customer (0-100)"""
        customer = self.customers[self.customers['customer_id'] == customer_id]
        if customer.empty:
            return json.dumps({"status": "error", "message": f"Customer {customer_id} not found"})

        cust = customer.iloc[0]
        score = 0
        factors = []

        # Account age factor
        if cust['account_age_days'] < 90:
            score += 25
            factors.append("New account (< 90 days)")
        elif cust['account_age_days'] < 365:
            score += 15
            factors.append("Relatively new account (< 1 year)")

        # Risk level factor
        risk_map = {'very_high': 30, 'high': 20, 'medium': 10, 'low': 0}
        score += risk_map.get(cust['risk_level'], 0)
        if cust['risk_level'] != 'low':
            factors.append(f"Pre-existing risk level: {cust['risk_level']}")

        # Account status
        if cust['account_status'] == 'suspended':
            score += 25
            factors.append("Account suspended")
        elif cust['account_status'] == 'flagged':
            score += 15
            factors.append("Account flagged")

        # Transaction patterns
        patterns_result = json.loads(self.analyze_patterns(customer_id))
        risk_indicators = patterns_result.get('risk_indicators', [])
        score += len(risk_indicators) * 10

        # Open fraud cases
        open_cases = self.cases[(self.cases['customer_id'] == customer_id) &
                                (self.cases['status'] == 'open')]
        if len(open_cases) > 0:
            score += 20
            factors.append(f"Open fraud case(s): {len(open_cases)}")

        score = min(score, 100)

        return json.dumps({
            "status": "success",
            "customer_id": customer_id,
            "risk_score": score,
            "risk_level": "critical" if score >= 80 else "high" if score >= 60 else "medium" if score >= 40 else "low",
            "risk_factors": factors
        })

    def create_investigation_case(self, customer_id: str, description: str) -> str:
        """Create a new fraud investigation case"""
        case_id = f"CASE{str(len(self.cases) + 1).zfill(3)}"

        new_case = {
            'case_id': case_id,
            'customer_id': customer_id,
            'description': description,
            'status': 'open',
            'created_date': datetime.now().strftime('%Y-%m-%d'),
            'assigned_to': 'System_Investigation'
        }

        self.investigation_log.append(new_case)

        return json.dumps({
            "status": "success",
            "case_id": case_id,
            "customer_id": customer_id,
            "description": description,
            "message": f"Investigation case {case_id} created successfully"
        })

    def generate_report(self, customer_id: str) -> str:
        """Generate comprehensive fraud investigation report"""
        customer_info = json.loads(self.get_customer_info(customer_id))
        patterns = json.loads(self.analyze_patterns(customer_id))
        risk_score = json.loads(self.calculate_risk_score(customer_id))

        if customer_info.get("status") == "error":
            return json.dumps({"status": "error", "message": f"Customer {customer_id} not found"})

        cust_cases = self.cases[self.cases['customer_id'] == customer_id]

        report = {
            "status": "success",
            "report_generated": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "customer_id": customer_id,
            "customer_name": customer_info['customer']['name'],
            "account_status": customer_info['customer']['account_status'],
            "risk_score": risk_score['risk_score'],
            "risk_level": risk_score['risk_level'],
            "key_risk_factors": risk_score['risk_factors'],
            "detected_patterns": patterns['patterns'],
            "transaction_summary": {
                "total_transactions": customer_info['transaction_count'],
                "total_volume": customer_info['total_volume'],
                "flagged_count": customer_info['flagged_transactions']
            },
            "open_cases": len(cust_cases[cust_cases['status'] == 'open']),
            "case_details": cust_cases[cust_cases['status'] == 'open'].to_dict('records') if len(cust_cases) > 0 else [],
            "recommendation": self._get_recommendation(risk_score['risk_score'])
        }

        return json.dumps(report)

    def _get_recommendation(self, score: int) -> str:
        """Get investigation recommendation based on risk score"""
        if score >= 80:
            return "CRITICAL: Immediate investigation required. Consider account suspension."
        elif score >= 60:
            return "HIGH: Detailed investigation recommended. Monitor transactions closely."
        elif score >= 40:
            return "MEDIUM: Review customer activity. Additional verification may be needed."
        else:
            return "LOW: Standard monitoring. No immediate action required."
