# 🚀 Quick Start Guide - BFS Fraud Investigation Assistant

## 30-Second Setup

```bash
# 1. Activate environment
source /Software/langenv/bin/activate

# 2. Go to project directory
cd "/home/ubuntu/Desktop/LangChain Demos"

# 3. Run demo to see it in action!
python3 test_demo.py
```

That's it! You'll see 3 example fraud investigations with full agent reasoning.

## Try Interactive Mode

```bash
python3 main.py
```

Choose from 6 investigation options:
1. Quick Customer Investigation
2. Transaction Search
3. Risk Assessment
4. Pattern Analysis
5. Generate Full Report
6. Free-form Query

## Example Investigations

### Fast: Check a customer
```
Query: Get me information about customer CUST004
Expected: Profile, transactions, flagged alerts
Time: ~10 seconds
```

### Medium: Risk assessment
```
Query: Calculate the fraud risk score for customer CUST009
Expected: Risk score (0-100), risk factors, recommendations
Time: ~20 seconds
```

### Deep: Full investigation
```
Query: Investigate customer CUST001 thoroughly - get their profile, search all transactions, analyze patterns, calculate risk score, and generate a report
Expected: Comprehensive fraud investigation report
Time: ~45 seconds
```

## What You Can Ask The Agent

- "Investigate customer X"
- "Find transactions over $5000"
- "Analyze patterns for customer Y"
- "What's the risk score for customer Z?"
- "Create a fraud case for customer X"
- "Give me a full report on customer Y"
- Any combination of the above!

## Files You Need to Know

| File | Purpose |
|---|---|
| `test_demo.py` | Run first - shows 3 examples |
| `main.py` | Interactive CLI - main program |
| `fraud_agent.py` | LangChain agent (core logic) |
| `fraud_tools.py` | Fraud analysis tools |
| `.env` | API configuration |
| `fraud_data/*.csv` | Sample data (customers, transactions, cases) |

## Architecture in 30 Seconds

```
User Input
    ↓
    ├→ LangChain Agent (Claude AI)
    │   ├→ Tool: search_transactions
    │   ├→ Tool: analyze_patterns
    │   ├→ Tool: calculate_risk_score
    │   ├→ Tool: get_customer_info
    │   ├→ Tool: create_investigation_case
    │   └→ Tool: generate_report
    ↓
Formatted Investigation Report
```

The agent intelligently decides which tools to use and in what order!

## Key Features Demonstrated

✅ **Tool Integration**: 6 custom fraud analysis tools  
✅ **Multi-step Analysis**: Agent chains tools together  
✅ **Pattern Detection**: Identifies suspicious behaviors  
✅ **Risk Scoring**: Calculates fraud risk (0-100)  
✅ **Case Management**: Creates investigation cases  
✅ **Report Generation**: Professional formatted reports  

## Troubleshooting

**Q: "Command not found" error?**
A: Run `source /Software/langenv/bin/activate` first

**Q: API error 401?**
A: Check `.env` file has correct API key

**Q: Slow response?**
A: First call takes ~20s, subsequent calls are faster due to caching

**Q: Want to see agent reasoning?**
A: The agent shows its tool usage in the output! Look for "Calling: [tool_name]"

## Next Steps

1. ✅ Run `python3 test_demo.py` to see examples
2. 🎮 Try `python3 main.py` for interactive mode
3. 📖 Read `README.md` for deep dive
4. 💻 Check `fraud_agent.py` to understand how it works
5. 🔧 Customize tools in `fraud_tools.py`

## Pro Tips

- The agent is smart - use natural language, not commands
- Ask multi-part questions - the agent handles complexity
- It remembers investigation context within a session
- You can ask follow-up questions about previous investigations
- Risk scores are color-coded: 🟢 Low, 🟡 Medium, 🟠 High, 🔴 Critical

## Example Full Investigation

```bash
$ python3 main.py
$ Select option: 6 (Free-form Query)
$ Your query: Investigate CUST009 thoroughly. What makes them high risk? Should we suspend their account? Create a case if needed.

$ [Agent processes request...]
$ [Searches customer data]
$ [Analyzes patterns]
$ [Calculates risk]
$ [Creates investigation case]
$ [Generates comprehensive report]
```

---

**You now have a working AI-powered fraud investigation system! 🎉**

For more details, see `README.md`
