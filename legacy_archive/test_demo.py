#!/usr/bin/env python3
"""
Quick demo script to test Fraud Investigation Assistant
"""

import os
from dotenv import load_dotenv
from fraud_agent import FraudInvestigationAgent


def main():
    load_dotenv(override=True)
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY not found in .env file")
        return

    print("="*70)
    print("  BFS FRAUD INVESTIGATION ASSISTANT - DEMO")
    print("="*70)

    print("\n🚀 Initializing agent...")
    agent = FraudInvestigationAgent(api_key=api_key)
    print("✅ Agent ready!\n")

    # Demo 1: Quick customer lookup
    print("-"*70)
    print("DEMO 1: Quick Customer Information")
    print("-"*70)
    query1 = "Get me information about customer CUST004"
    print(f"\n👤 Query: {query1}\n")
    response1 = agent.investigate(query1)
    print(response1)

    # Demo 2: Risk assessment
    print("\n" + "-"*70)
    print("DEMO 2: Risk Assessment for Suspicious Customer")
    print("-"*70)
    query2 = "Calculate the fraud risk score for customer CUST009 and explain what factors contribute to their risk"
    print(f"\n⚠️  Query: {query2}\n")
    response2 = agent.investigate(query2)
    print(response2)

    # Demo 3: Pattern analysis
    print("\n" + "-"*70)
    print("DEMO 3: Transaction Pattern Analysis")
    print("-"*70)
    query3 = "Analyze the transaction patterns for customer CUST001. Look for anything suspicious."
    print(f"\n🔍 Query: {query3}\n")
    response3 = agent.investigate(query3)
    print(response3)

    print("\n" + "="*70)
    print("✅ Demo completed!")
    print("="*70)
    print("\nTo run the interactive CLI, execute: python main.py\n")


if __name__ == "__main__":
    main()
