# 🚀 Streamlit App - Quick Reference Card

## Start the App

```bash
source /Software/langenv/bin/activate
cd "/home/ubuntu/Desktop/LangChain Demos"
streamlit run app.py
```

🌐 Opens at: **http://localhost:8501**

---

## 6 Investigation Modes

| # | Mode | Input | Output | Time |
|---|------|-------|--------|------|
| 1 | **Quick Lookup** | Customer ID | Profile cards | 5s |
| 2 | **Transaction Search** | Filters | Table of txns | 10s |
| 3 | **Risk Assessment** | Customer ID | Risk gauge (0-100) | 15s |
| 4 | **Pattern Analysis** | Customer ID | Patterns + alerts | 10s |
| 5 | **Generate Report** | Customer ID | Full report | 20s |
| 6 | **Free-form Query** | Question | AI response | 30-60s |

---

## Sidebar Navigation

**Quick Links (Click to search):**
- 🟢 CUST001 - John Smith (Clean)
- 🟠 CUST004 - Sarah Davis (High Risk)
- 🔴 CUST009 - William Garcia (Critical)

**Mode Selector:** Dropdown to choose investigation type

**Investigation History:** Shows last 5 investigations

**System Status:** ✓ or ⚠ indicator

---

## Demo Scenario (5 minutes)

1. **Quick Lookup** → Click CUST004 quick link (10s)
2. **Risk Assessment** → Enter CUST009 (15s)
3. **Pattern Analysis** → Enter CUST001 (10s)
4. **Generate Report** → Enter CUST004 (20s)
5. **Free-form Query** → "Investigate CUST009" (30s)

---

## UI Elements

| Element | Used For |
|---------|----------|
| 📥 Text Input | Enter customer ID or query |
| 🔘 Button | Submit investigation |
| 📊 Metric Card | Display key number (risk score) |
| 📈 Gauge Chart | Visual risk score (0-100) |
| 📋 Table | Display transactions |
| ℹ️ Info Box | General information |
| ⚠️ Warning Box | Caution/alerts |
| 🔴 Error Box | Error messages |
| ➕ Expander | Show/hide detailed sections |

---

## Quick Tips

✅ **Click quick links** - Faster than typing IDs

✅ **Use CUST004 or CUST009** - Most interesting data

✅ **First request is slow** - Agent initializes (15s)

✅ **Subsequent requests are fast** - Agent cached

✅ **Investigation history** - Track your work

✅ **Refresh page** - Reset session

---

## Sample Customer Profiles

| ID | Name | Risk | Status | Key Issue |
|----|------|------|--------|-----------|
| CUST001 | John Smith | 🟢 Low | Active | One suspicious txn |
| CUST004 | Sarah Davis | 🟠 High | Flagged | Int'l + crypto |
| CUST009 | William Garcia | 🔴 Critical | Suspended | Crypto ring |

---

## Example Queries

**Quick Lookup:**
```
Customer ID: CUST004
```

**Transaction Search:**
```
Min Amount: 2000
Max Amount: 10000
Status: flagged
```

**Risk Assessment:**
```
Customer ID: CUST009
```

**Pattern Analysis:**
```
Customer ID: CUST001
```

**Free-form Query:**
```
Investigate CUST009 and tell me if we should 
keep their account suspended.
```

---

## Color Coding

🟢 **Green** = Low risk (0-39)
🟡 **Yellow** = Medium risk (40-59)
🟠 **Orange** = High risk (60-79)
🔴 **Red** = Critical risk (80-100)

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Won't connect | Check port 8501 is available |
| API error 401 | Check API key in .env |
| Slow first response | Normal - agent initializes |
| Page takes too long | Agent is processing (wait 30s) |
| Invalid customer | Try CUST001, CUST004, CUST009 |

---

## Keyboard Shortcuts

- **Ctrl+C** - Stop Streamlit server
- **F5** - Refresh page (resets session)
- **Tab** - Navigate between fields
- **Enter** - Submit form/query

---

## File Locations

| What | Where |
|------|-------|
| Main app | `app.py` |
| Documentation | `STREAMLIT_GUIDE.md` |
| Demo guide | `STREAMLIT_DEMO_GUIDE.md` |
| Config | `.streamlit/config.toml` |
| Data | `fraud_data/*.csv` |

---

## Performance

| Action | Time |
|--------|------|
| App startup | 10-15s |
| First investigation | 20-30s |
| Subsequent investigations | 5-15s |
| Report generation | 20s |
| Free-form query | 30-60s |

---

## What Happens Behind the Scenes

```
User Input
    ↓
Streamlit validates
    ↓
Calls fraud_tools.py function
    ↓
Fraud analysis executes
    ↓
Results formatted
    ↓
Display in UI
```

---

## Browser Compatibility

✅ Chrome/Chromium
✅ Firefox
✅ Safari
✅ Edge
✅ Mobile browsers

---

## Frequently Used Commands

```bash
# Start app
streamlit run app.py

# Different port (if 8501 busy)
streamlit run app.py --server.port 8502

# Debug mode
streamlit run app.py --logger.level=debug

# Run CLI instead
python3 main.py

# Run demo
python3 test_demo.py
```

---

## Session Behavior

✅ **Persists during session:**
- Investigation history
- Agent initialization
- Mode selection

❌ **Resets on:**
- Page refresh
- Browser close
- Session timeout (30 min)

---

## Desktop Shortcuts

Save these as bash aliases:

```bash
# Start Streamlit app
alias fraud-app='source /Software/langenv/bin/activate && cd "/home/ubuntu/Desktop/LangChain Demos" && streamlit run app.py'

# Start CLI
alias fraud-cli='source /Software/langenv/bin/activate && cd "/home/ubuntu/Desktop/LangChain Demos" && python3 main.py'

# Run demo
alias fraud-demo='source /Software/langenv/bin/activate && cd "/home/ubuntu/Desktop/LangChain Demos" && python3 test_demo.py'
```

Then just type:
```bash
fraud-app   # Start web UI
fraud-cli   # Start CLI
fraud-demo  # Run demo
```

---

## Support Files

📖 **START_HERE.md** - Project overview
🚀 **QUICKSTART.md** - 30-second setup
📚 **README.md** - Complete documentation
🎬 **STREAMLIT_DEMO_GUIDE.md** - Step-by-step demo
🔧 **STREAMLIT_GUIDE.md** - Feature details

---

## One-Line Launch

```bash
source /Software/langenv/bin/activate && cd "/home/ubuntu/Desktop/LangChain Demos" && streamlit run app.py
```

---

**Ready? Start your investigation! 🔍**

```bash
streamlit run app.py
```

Then open: **http://localhost:8501**

---

**Built with Streamlit + LangChain + Claude AI** ❤️
