# 🎨 Streamlit Web UI - BFS Fraud Investigation Assistant

A modern web-based interface for the fraud investigation system using Streamlit.

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Virtual environment `/Software/langenv/` activated
- API key configured in `.env`

### Launch the App

```bash
# 1. Activate environment
source /Software/langenv/bin/activate

# 2. Navigate to project
cd "/home/ubuntu/Desktop/LangChain Demos"

# 3. Run Streamlit
streamlit run app.py
```

The app will open at: **http://localhost:8501**

## 🎯 Features

### 6 Investigation Modes

#### 1. **Quick Lookup** 🔍
- Search customer by ID
- View customer profile in summary cards
- See transaction count and total volume
- Check flagged transaction count

**Best for:** Quick customer overview

#### 2. **Transaction Search** 💰
- Filter by customer ID
- Filter by amount range
- Filter by status (completed, flagged, blocked)
- View results in sortable table
- Export-ready format

**Best for:** Finding specific transactions

#### 3. **Risk Assessment** ⚖️
- Calculate fraud risk score (0-100)
- Visual gauge chart display
- List of risk factors
- Color-coded risk level

**Best for:** Understanding customer risk

#### 4. **Pattern Analysis** 🔍
- Detect suspicious patterns
- Show all detected patterns
- List risk indicators
- Get suspicious activity summary

**Best for:** Finding fraudulent behavior

#### 5. **Generate Report** 📋
- Comprehensive investigation report
- Risk score and metrics
- Detected patterns section
- Transaction summary
- Open cases list
- AI-powered recommendations

**Best for:** Detailed investigation documentation

#### 6. **Free-form Query** 💬
- Natural language queries
- Uses Claude AI agent
- Multi-step reasoning
- Complex investigation support

**Best for:** Custom investigations

## 🎨 UI Components

### Sidebar Features
- 📱 Investigation mode selector
- 🔗 Quick links to sample customers:
  - CUST001 (John Smith) - Clean account
  - CUST004 (Sarah Davis) - High risk
  - CUST009 (William Garcia) - Critical risk
- 📜 Investigation history (last 5)
- ✅ System status indicator

### Main Content Area
- **Input Sections** - Mode-specific input controls
- **Results Display** - Formatted output with charts/tables
- **Status Indicators** - Processing spinners and messages
- **Error Handling** - User-friendly error messages

### Visual Elements
- 🎯 Metric cards for key values
- 📊 Plotly gauge chart for risk scores
- 📈 DataFrames for transaction tables
- 🎨 Color-coded risk levels
- ⚠️ Alert boxes for warnings/errors

## 📊 Sample Data

The app works with 3 built-in datasets:

### Customers
```
CUST001 - John Smith (Low risk, active)
CUST002 - Emma Johnson (Low risk, active)
CUST003 - Michael Brown (Medium risk, active)
CUST004 - Sarah Davis (High risk, flagged) ⚠️
CUST005 - Robert Wilson (Low risk, active)
CUST006 - Lisa Anderson (High risk, flagged) ⚠️
CUST007 - James Taylor (Low risk, active)
CUST008 - Jennifer Martinez (Medium risk, active)
CUST009 - William Garcia (Critical risk, suspended) 🚨
CUST010 - Mary Rodriguez (Low risk, active)
```

### Transactions
- 20 sample transactions
- Mix of normal and suspicious activity
- International transactions
- High-value transfers
- Cryptocurrency activity
- Unusual hours

### Fraud Cases
- 5 active investigation cases
- Status tracking
- Investigator assignment

## 🔧 How to Use Each Mode

### Quick Lookup
1. Select "Quick Lookup" from sidebar
2. Enter customer ID (e.g., CUST004)
3. Click "Search"
4. View profile metrics instantly

### Transaction Search
1. Select "Transaction Search"
2. (Optional) Enter customer ID
3. (Optional) Set amount range
4. (Optional) Select status filter
5. Click "Search Transactions"
6. View results in sortable table

### Risk Assessment
1. Select "Risk Assessment"
2. Enter customer ID
3. Click "Calculate Risk"
4. View gauge chart and risk factors

### Pattern Analysis
1. Select "Pattern Analysis"
2. Enter customer ID
3. Click "Analyze Patterns"
4. View detected patterns
5. See risk indicators

### Generate Report
1. Select "Generate Report"
2. Enter customer ID
3. Click "Generate Report"
4. Scroll through complete report:
   - Metrics at top
   - Risk gauge chart
   - Pattern section
   - Transaction summary
   - Open cases
   - Recommendations

### Free-form Query
1. Select "Free-form Query"
2. Type your investigation question
3. Click "Submit Query"
4. Get AI-powered response

Example queries:
- "Investigate CUST004 thoroughly"
- "Find transactions over $5000 for CUST001"
- "Calculate risk for CUST009 and create a case"
- "What suspicious patterns exist for CUST006?"

## 💾 Session Features

### Investigation History
- Automatically tracks all investigations
- Shows last 5 in sidebar
- Includes timestamp
- Quick reference for recent work

### Session Caching
- Agent initialized once and cached
- Faster subsequent requests
- Reduced API calls
- Session resets on refresh

## 🎨 Customization

### Change Colors
Edit the CSS in `app.py`:
```python
st.markdown("""
    <style>
    .risk-critical { background-color: #ffcccc; }
    ...
    </style>
    """, unsafe_allow_html=True)
```

### Add More Quick Links
In `sidebar()` function, add more buttons:
```python
if st.button("CUST005"):
    st.session_state.lookup_cid = "CUST005"
```

### Modify Investigation Modes
Each mode is a separate function (e.g., `quick_lookup_mode()`)
Easy to add new modes or modify existing ones

## 🐛 Troubleshooting

### App won't start
```bash
streamlit run app.py --logger.level=debug
```

### API Authentication Error
- Check `.env` file has correct key
- Verify `ANTHROPIC_API_KEY` is set
- Check `BASE_URL` is correct

### Agent not initializing
- Check virtual environment is activated
- Verify all dependencies installed
- Check API key is valid

### Slow responses
- First response is slowest (agent init)
- Subsequent calls are faster (cached)
- Agent uses Claude API (normal latency 5-20s)

### Port already in use
```bash
streamlit run app.py --server.port 8502
```

## 📈 Performance Tips

1. **Caching** - Agent is cached with @st.cache_resource
2. **Session State** - Investigation history persists during session
3. **Lazy Loading** - Components load on demand
4. **Streaming** - Large reports stream as they generate

## 🔒 Security

- API keys stored only in `.env` (not in code)
- Session data stored only in browser memory
- No data persisted to disk
- Direct API calls to Anthropic

## 📚 Documentation

- [Main README.md](README.md) - Overall system documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick reference guide
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Technical details
- [STREAMLIT_GUIDE.md](STREAMLIT_GUIDE.md) - This file

## 🎓 Learning Resources

This Streamlit app demonstrates:
- Streamlit page layout and components
- Session state management
- Caching with @st.cache_resource
- Plotly chart integration
- Pandas DataFrame display
- Conditional UI rendering
- Error handling in web apps

## 🚀 Deployment

### Deploy to Streamlit Cloud
```bash
# 1. Push code to GitHub
git push origin main

# 2. Go to share.streamlit.io
# 3. Connect GitHub repo
# 4. Select app.py and branch
# 5. Configure secrets (add .env vars)
```

### Deploy Locally (Docker)
```dockerfile
FROM python:3.12
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD streamlit run app.py
```

## 🎯 Next Steps

1. ✅ Run the app: `streamlit run app.py`
2. 🎮 Try each investigation mode
3. 📊 Generate a full report
4. 💬 Ask a free-form query
5. 🔧 Customize colors/modes for your needs

## 📞 Quick Commands

| Task | Command |
|------|---------|
| Start app | `streamlit run app.py` |
| Debug mode | `streamlit run app.py --logger.level=debug` |
| Different port | `streamlit run app.py --server.port 8502` |
| No browser auto-open | `streamlit run app.py --logger.level=error` |
| Config file | Create `.streamlit/config.toml` |

## 📝 Example Session

1. Open http://localhost:8501
2. Click "CUST009" quick link
3. See customer CUST009 is William Garcia (Critical risk)
4. Switch to "Risk Assessment"
5. Enter CUST009, see risk score 100/100
6. Switch to "Pattern Analysis"
7. See 5 dangerous patterns detected
8. Switch to "Generate Report"
9. See comprehensive fraud report
10. Try "Free-form Query" with: "Create a fraud case for CUST009"

---

**Built with ❤️ using Streamlit, LangChain, and Claude AI**

Enjoy your web-based fraud investigation system! 🚀
