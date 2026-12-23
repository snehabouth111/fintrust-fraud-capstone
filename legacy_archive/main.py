#!/usr/bin/env python3
"""
BFS Fraud Investigation Assistant - CLI Interface
Uses LangChain agents and tools for fraud transaction analysis
"""

import os
import json
from dotenv import load_dotenv
from fraud_agent import FraudInvestigationAgent


def print_header():
    """Print application header"""
    print("\n" + "="*70)
    print("  BFS FRAUD INVESTIGATION ASSISTANT")
    print("  Powered by LangChain & Claude AI")
    print("="*70 + "\n")


def print_menu():
    """Print main menu"""
    print("\n" + "-"*70)
    print("INVESTIGATION OPTIONS:")
    print("-"*70)
    print("1. Quick Customer Investigation")
    print("2. Transaction Search")
    print("3. Risk Assessment")
    print("4. Pattern Analysis")
    print("5. Generate Full Report")
    print("6. Free-form Query")
    print("7. Exit")
    print("-"*70)


def quick_investigation(agent):
    """Quick investigation of a customer"""
    customer_id = input("\nEnter Customer ID (e.g., CUST001): ").strip().upper()
    if not customer_id:
        print("❌ Invalid customer ID")
        return

    query = f"""Please investigate customer {customer_id}. I need you to:
1. Get their customer profile
2. Search their recent transactions
3. Analyze any suspicious patterns
4. Calculate their fraud risk score
5. Provide your assessment and recommendations

Please be thorough and look for any red flags."""

    print("\n🔍 Starting investigation...\n")
    response = agent.investigate(query)
    print("\n" + "="*70)
    print("INVESTIGATION RESULTS:")
    print("="*70)
    print(response)
    print("="*70)


def transaction_search(agent):
    """Search transactions"""
    customer_id = input("\nEnter Customer ID (optional, press Enter to skip): ").strip().upper()
    min_amount = input("Minimum Amount (optional, press Enter to skip): ").strip()
    max_amount = input("Maximum Amount (optional, press Enter to skip): ").strip()
    status = input("Transaction Status (completed/flagged/blocked, optional): ").strip()

    min_amount = float(min_amount) if min_amount else None
    max_amount = float(max_amount) if max_amount else None

    query = f"""Search for transactions with these criteria:
- Customer ID: {customer_id if customer_id else "any"}
- Amount range: ${min_amount if min_amount else "any"} to ${max_amount if max_amount else "any"}
- Status: {status if status else "any"}

Please search and provide details about what you find."""

    print("\n🔍 Searching transactions...\n")
    response = agent.investigate(query)
    print("\n" + "="*70)
    print("SEARCH RESULTS:")
    print("="*70)
    print(response)
    print("="*70)


def risk_assessment(agent):
    """Calculate risk for a customer"""
    customer_id = input("\nEnter Customer ID: ").strip().upper()
    if not customer_id:
        print("❌ Invalid customer ID")
        return

    query = f"""Calculate a comprehensive fraud risk assessment for customer {customer_id}.
Please:
1. Get their customer information
2. Calculate their risk score
3. Identify key risk factors
4. Provide a risk rating (low/medium/high/critical)
5. Recommend appropriate actions"""

    print("\n⚖️ Calculating risk assessment...\n")
    response = agent.investigate(query)
    print("\n" + "="*70)
    print("RISK ASSESSMENT RESULTS:")
    print("="*70)
    print(response)
    print("="*70)


def pattern_analysis(agent):
    """Analyze suspicious patterns"""
    customer_id = input("\nEnter Customer ID: ").strip().upper()
    if not customer_id:
        print("❌ Invalid customer ID")
        return

    query = f"""Perform a detailed pattern analysis for customer {customer_id}.
Look for:
1. High-value transactions
2. International transactions
3. Cryptocurrency activity
4. Unusual transaction times
5. Rapid succession transactions
6. Geographic inconsistencies

Explain what patterns you find and what they might indicate."""

    print("\n🔍 Analyzing patterns...\n")
    response = agent.investigate(query)
    print("\n" + "="*70)
    print("PATTERN ANALYSIS RESULTS:")
    print("="*70)
    print(response)
    print("="*70)


def generate_report(agent):
    """Generate full investigation report"""
    customer_id = input("\nEnter Customer ID: ").strip().upper()
    if not customer_id:
        print("❌ Invalid customer ID")
        return

    query = f"""Generate a comprehensive fraud investigation report for customer {customer_id}.
The report should include:
1. Executive Summary
2. Customer Profile
3. Transaction Analysis
4. Risk Assessment & Score
5. Suspicious Patterns & Red Flags
6. Related Cases & History
7. Findings & Conclusions
8. Recommendations for Action

Be detailed and professional."""

    print("\n📋 Generating report...\n")
    response = agent.investigate(query)
    print("\n" + "="*70)
    print("FRAUD INVESTIGATION REPORT:")
    print("="*70)
    print(response)
    print("="*70)


def free_form_query(agent):
    """Accept free-form investigation query"""
    print("\nEnter your investigation query (type 'DONE' on a new line when finished):")
    print("-"*70)

    lines = []
    while True:
        line = input()
        if line.strip().upper() == "DONE":
            break
        lines.append(line)

    query = "\n".join(lines).strip()
    if not query:
        print("❌ No query entered")
        return

    print("\n🤖 Processing your query...\n")
    response = agent.investigate(query)
    print("\n" + "="*70)
    print("INVESTIGATION RESPONSE:")
    print("="*70)
    print(response)
    print("="*70)


def main():
    """Main CLI loop"""
    load_dotenv(override=True)

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY not found in .env file")
        return

    print_header()
    print("🚀 Initializing Fraud Investigation Agent...")
    print("   Loading tools and establishing connection...\n")

    try:
        agent = FraudInvestigationAgent(api_key=api_key)
        print("✅ Agent initialized successfully!\n")
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        return

    while True:
        print_menu()
        choice = input("\nEnter your choice (1-7): ").strip()

        if choice == "1":
            quick_investigation(agent)
        elif choice == "2":
            transaction_search(agent)
        elif choice == "3":
            risk_assessment(agent)
        elif choice == "4":
            pattern_analysis(agent)
        elif choice == "5":
            generate_report(agent)
        elif choice == "6":
            free_form_query(agent)
        elif choice == "7":
            print("\n👋 Thank you for using BFS Fraud Investigation Assistant!")
            print("="*70 + "\n")
            break
        else:
            print("\n❌ Invalid choice. Please enter a number between 1-7.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
