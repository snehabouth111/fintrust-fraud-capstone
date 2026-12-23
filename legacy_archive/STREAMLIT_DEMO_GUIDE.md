# 🎬 Streamlit App Demo Guide

Step-by-step walkthrough of the fraud investigation assistant web UI.

## 🚀 Start the App

```bash
source /Software/langenv/bin/activate
cd "/home/ubuntu/Desktop/LangChain Demos"
streamlit run app.py
```

⏱️ **Wait 10-15 seconds for the app to initialize**

Your browser will open at: http://localhost:8501

## 📺 Demo Scenario

Let's investigate a suspicious customer account.

### Step 1: Quick Customer Lookup (30 seconds)

1. App opens with sidebar on left
2. Mode is set to "Quick Lookup"
3. Enter customer ID: **CUST004**
4. Click "Search"
5. ✅ See Sarah Davis's profile:
   - Name: Sarah Davis
   - Risk Level: HIGH
   - Account Age: 180 days
   - Account Status: FLAGGED
   - Transaction Count: 3
   - Total Volume: $12,500

### Step 2: Search Transactions (30 seconds)

1. Switch mode to "Transaction Search" (sidebar dropdown)
2. Leave Customer ID blank
3. Set Min Amount: **2000**
4. Set Max Amount: **10000**
5. Status: **flagged**
6. Click "Search Transactions"
7. ✅ See 2 flagged high-value transactions:
   - $10,000 crypto transaction blocked
   - $2,000 wire transfer flagged

### Step 3: Risk Assessment (45 seconds)

1. Switch to "Risk Assessment"
2. Enter: **CUST009**
3. Click "Calculate Risk"
4. ✅ See risk score: **100/100** 🚨 CRITICAL
   - Gauge chart shows critical red
   - Risk factors listed:
     - New account (< 90 days)
     - Account suspended
     - High-value transactions
     - International activity
     - Cryptocurrency transactions
     - Unusual hours
     - System blocks

### Step 4: Pattern Analysis (30 seconds)

1. Switch to "Pattern Analysis"
2. Enter: **CUST001**
3. Click "Analyze Patterns"
4. ✅ See patterns detected:
   - ⚠️ Found 1 high-value transaction (>$2000)
   - 🌍 Found 1 international transaction
   - 🚫 1 transaction blocked by system
   - 🌙 Unusual activity during night hours

### Step 5: Generate Full Report (60 seconds)

1. Switch to "Generate Report"
2. Enter: **CUST004**
3. Click "Generate Report"
4. ✅ Comprehensive report with sections:

   **Top Section:**
   - Title: "Fraud Investigation Report - Sarah Davis"
   - Report generated timestamp
   - Customer CUST004

   **Metrics:**
   - Risk Score: 80
   - Risk Level: HIGH
   - Account Status: flagged

   **Risk Gauge Chart:**
   - Visual representation of score

   **Key Risk Factors:**
   - Pre-existing risk level: high
   - Account flagged
   - 2 open investigation cases

   **Detected Patterns:**
   - Found 1 high-value transaction (>$2000)
   - Found 1 international transaction
   - 2 transactions blocked/flagged

   **Transaction Summary (expandable):**
   - Total Transactions: 3
   - Total Volume: $12,500.00
   - Flagged Count: 2

   **Open Cases (expandable):**
   - Case ID: CASE001
   - Description: Suspicious international transactions
   - Status: open

   **Recommendation:**
   - HIGH: Detailed investigation recommended. Monitor transactions closely.

### Step 6: Free-form Query (60+ seconds)

1. Switch to "Free-form Query"
2. Enter query:
   ```
   Investigate CUST009 thoroughly. Calculate their risk score, 
   analyze patterns, and tell me if we should suspend the account.
   ```
3. Click "Submit Query"
4. ✅ See AI-powered response:
   - Analysis of customer CUST009
   - Risk factors identified
   - Patterns detected
   - Recommendation for action
   - May include case creation

## 🎯 Key Features to Notice

### 📱 Sidebar Features
- **Mode Selector** - Dropdown to switch investigation types
- **Quick Links** - 3 sample customer buttons:
  - CUST001 (green) - Clean account
  - CUST004 (orange) - High risk
  - CUST009 (red) - Critical risk
- **Investigation History** - Last 5 investigations listed
- **System Status** - Shows if agent is ready
- **Visual Indicators** - Color-coded risk levels

### 📊 UI Components You'll See

| Component | Where | Purpose |
|-----------|-------|---------|
| **Input Fields** | Top of mode | Enter search criteria |
| **Buttons** | Input area | Trigger actions |
| **Metric Cards** | Results area | Display key numbers |
| **Gauge Charts** | Risk Assessment | Visual risk score |
| **Tables** | Transaction Search | Sortable transaction list |
| **Alert Boxes** | Throughout | Warnings, errors, info |
| **Expanders** | Report | Hide/show sections |
| **Progress Spinners** | During processing | "Loading..." indication |

### 🎨 Color Coding

- 🟢 **Green** - Low risk (0-39)
- 🟡 **Yellow** - Medium risk (40-59)
- 🟠 **Orange** - High risk (60-79)
- 🔴 **Red** - Critical risk (80-100)

## 💡 Tips & Tricks

### Faster Demo
1. Use quick links in sidebar instead of typing IDs
2. Use CUST004 for moderate risk (faster processing)
3. Use CUST009 only for full demos (most data)

### Behind the Scenes
When you click a button:
1. Input is validated
2. Spinner shows "Processing..."
3. Tool is called from fraud_tools.py
4. Result is formatted for display
5. Investigation added to history

### Session Persistence
- Investigation history stays during session
- Session resets when you refresh page
- Agent stays cached (no reinit)

### Mobile Friendly
- Works on tablets and phones
- Sidebar collapses on small screens
- Touch-friendly buttons
- Responsive tables

## 🎬 Advanced Demo Scenarios

### Scenario 1: Account Compromise Investigation
```
1. Quick Lookup → CUST001 (seems normal)
2. Risk Assessment → CUST001 (low score)
3. Transaction Search → min: 2000, max: 10000 (find anomalies)
4. See $2500 Nigeria transaction at 2:30 AM
5. Pattern Analysis → CUST001
6. Generate Report → CUST001 (to document finding)
```

### Scenario 2: Cryptocurrency Ring Investigation
```
1. Transaction Search → status: flagged, min: 5000
2. See multiple crypto transactions
3. Risk Assessment → for each customer involved
4. Pattern Analysis → confirm crypto patterns
5. Free-form Query → "Find all customers with crypto patterns"
6. Generate Report → for high-risk customers
```

### Scenario 3: International Fraud Network
```
1. Transaction Search → (leave filters blank)
2. Look for international transactions
3. Pattern Analysis → customers with international activity
4. Risk Assessment → calculate scores
5. Generate Report → for each suspicious customer
6. Free-form Query → "What fraud ring patterns do you see?"
```

## ⏱️ Timing Guide

| Task | Time |
|------|------|
| App startup | 10-15s |
| Quick Lookup | 5s |
| Transaction Search | 10s |
| Risk Assessment | 15s |
| Pattern Analysis | 10s |
| Generate Report | 20s |
| Free-form Query | 30-60s |

*Timings are typical - actual may vary based on API latency*

## 🐛 What to Do If...

### ...the app won't start
```
Error: "No module named 'streamlit'"
Solution: 
  source /Software/langenv/bin/activate
  pip install streamlit
```

### ...you get an API error
```
Error: "AuthenticationError: 401"
Solution:
  1. Check .env file has correct API key
  2. Verify key hasn't expired
  3. Check BASE_URL is correct
```

### ...results take too long
```
Waiting > 60 seconds
Likely cause: First API call initializing
Solution: This is normal for first request
```

### ...can't connect to localhost:8501
```
Error: "Connection refused"
Solution:
  1. Check if Streamlit is still running (it shows "Ready to go")
  2. Try http://127.0.0.1:8501 instead
  3. Check port with: lsof -i :8501
```

## 📸 Expected Screenshots

### Quick Lookup Mode
- 4 metric cards at top
- Blue/purple color scheme
- Clean, minimal layout

### Risk Assessment Mode
- Large gauge chart in center
- Risk level indicator
- Risk factors in list

### Generate Report Mode
- Full-page report layout
- Multiple expandable sections
- Gauge chart + metrics
- Recommendation box at bottom

## ✅ Demo Checklist

Try each of these:
- [ ] Quick lookup a customer (use quick link)
- [ ] Search transactions (use filters)
- [ ] Check risk score (see gauge chart)
- [ ] Analyze patterns (see alerts)
- [ ] Generate full report (see all sections)
- [ ] Ask free-form question (see AI reasoning)
- [ ] Refresh page (see history disappear)
- [ ] Try invalid customer ID (see error message)
- [ ] Use different browsers/devices

## 🎓 Learning Points

This demo shows:
- Streamlit UI framework capabilities
- Real-time agent reasoning
- LangChain integration with web apps
- Claude API in production use
- Fraud detection workflows

## 🎉 You're Ready!

Start exploring your AI-powered fraud investigation system!

```bash
streamlit run app.py
```

**Enjoy! 🚀**
