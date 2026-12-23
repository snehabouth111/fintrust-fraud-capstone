#!/usr/bin/env python3
"""
BFS Fraud Investigation Assistant - Streamlit Web UI
Modern web interface for AI-powered fraud investigation
"""

import streamlit as st
import os
import json
import pandas as pd
from dotenv import load_dotenv
from fraud_agent import FraudInvestigationAgent
from fraud_tools import FraudAnalysisTools
import plotly.graph_objects as go

# Load environment variables
load_dotenv(override=True)

# Page configuration
st.set_page_config(
    page_title="BFS Fraud Investigation Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        padding: 20px;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin: 10px 0;
    }
    .risk-critical { background-color: #ffcccc; color: #cc0000; }
    .risk-high { background-color: #ffe6cc; color: #ff6600; }
    .risk-medium { background-color: #ffffcc; color: #ff9900; }
    .risk-low { background-color: #ccffcc; color: #009900; }
    </style>
    """, unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables"""
    if "investigation_history" not in st.session_state:
        st.session_state.investigation_history = []
    if "current_mode" not in st.session_state:
        st.session_state.current_mode = "Quick Lookup"
    if "fraud_agent" not in st.session_state:
        st.session_state.fraud_agent = None
    if "fraud_tools" not in st.session_state:
        st.session_state.fraud_tools = None
    if "agent_ready" not in st.session_state:
        st.session_state.agent_ready = False


@st.cache_resource
def initialize_agent():
    """Initialize and cache the fraud investigation agent"""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None, None

    try:
        tools = FraudAnalysisTools()
        agent = FraudInvestigationAgent(api_key=api_key)
        return agent, tools
    except Exception as e:
        st.error(f"Error initializing agent: {e}")
        return None, None


def get_risk_color(score):
    """Get color based on risk score"""
    if score >= 80:
        return "🔴 CRITICAL"
    elif score >= 60:
        return "🟠 HIGH"
    elif score >= 40:
        return "🟡 MEDIUM"
    else:
        return "🟢 LOW"


def display_risk_gauge(score):
    """Display risk score as a gauge chart"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        title={'text': "Fraud Risk Score"},
        delta={'reference': 50},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 40], 'color': "#ccffcc"},
                {'range': [40, 60], 'color': "#ffffcc"},
                {'range': [60, 80], 'color': "#ffe6cc"},
                {'range': [80, 100], 'color': "#ffcccc"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig.update_layout(height=400)
    return fig


def quick_lookup_mode():
    """Quick lookup customer by ID"""
    st.header("🔍 Quick Customer Lookup")

    col1, col2 = st.columns([3, 1])
    with col1:
        customer_id = st.text_input("Enter Customer ID", placeholder="e.g., CUST001", key="lookup_cid")
    with col2:
        search_btn = st.button("Search", key="lookup_btn")

    if search_btn and customer_id:
        if st.session_state.fraud_tools:
            try:
                with st.spinner("Searching customer..."):
                    result_json = st.session_state.fraud_tools.get_customer_info(customer_id)
                    result = json.loads(result_json)

                    if result["status"] == "success":
                        customer = result["customer"]
                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric("Name", customer["name"])
                        with col2:
                            st.metric("Risk Level", customer["risk_level"].upper())
                        with col3:
                            st.metric("Account Age", f"{customer['account_age_days']} days")
                        with col4:
                            st.metric("Status", customer["account_status"])

                        st.divider()
                        st.subheader("Transaction Summary")
                        tcol1, tcol2, tcol3 = st.columns(3)
                        with tcol1:
                            st.metric("Total Transactions", result["transaction_count"])
                        with tcol2:
                            st.metric("Total Volume", f"${result['total_volume']:,.2f}")
                        with tcol3:
                            st.metric("Flagged", result["flagged_transactions"])

                        st.session_state.investigation_history.append({
                            "type": "Quick Lookup",
                            "customer": customer_id,
                            "timestamp": pd.Timestamp.now()
                        })
                    else:
                        st.error(f"Customer not found: {customer_id}")
            except Exception as e:
                st.error(f"Error: {e}")
    elif search_btn:
        st.warning("Please enter a customer ID")


def transaction_search_mode():
    """Search and filter transactions"""
    st.header("💰 Transaction Search")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        cust_id = st.text_input("Customer ID (optional)", placeholder="CUST001", key="txn_cid")
    with col2:
        min_amt = st.number_input("Min Amount", value=0.0, key="txn_min")
    with col3:
        max_amt = st.number_input("Max Amount", value=10000.0, key="txn_max")
    with col4:
        status = st.selectbox("Status", ["", "completed", "flagged", "blocked"], key="txn_status")

    search_btn = st.button("Search Transactions", key="txn_btn")

    if search_btn:
        if st.session_state.fraud_tools:
            try:
                with st.spinner("Searching transactions..."):
                    result_json = st.session_state.fraud_tools.search_transactions(
                        customer_id=cust_id if cust_id else None,
                        min_amount=min_amt if min_amt > 0 else None,
                        max_amount=max_amt if max_amt > 0 else None,
                        status=status if status else None
                    )
                    result = json.loads(result_json)

                    if result["status"] == "success":
                        txns = result["transactions"]
                        if txns:
                            df = pd.DataFrame(txns)
                            st.metric("Found Transactions", result["count"])
                            st.dataframe(
                                df,
                                use_container_width=True,
                                height=400,
                                hide_index=True
                            )
                            st.session_state.investigation_history.append({
                                "type": "Transaction Search",
                                "count": result["count"],
                                "timestamp": pd.Timestamp.now()
                            })
                        else:
                            st.info("No transactions found matching criteria")
                    else:
                        st.error("Error searching transactions")
            except Exception as e:
                st.error(f"Error: {e}")


def risk_assessment_mode():
    """Calculate and display risk assessment"""
    st.header("⚖️ Risk Assessment")

    customer_id = st.text_input("Enter Customer ID", placeholder="CUST001", key="risk_cid")

    if st.button("Calculate Risk", key="risk_btn"):
        if customer_id and st.session_state.fraud_tools:
            try:
                with st.spinner("Calculating risk score..."):
                    result_json = st.session_state.fraud_tools.calculate_risk_score(customer_id)
                    result = json.loads(result_json)

                    if result["status"] == "success":
                        score = result["risk_score"]
                        risk_level = result["risk_level"]

                        col1, col2 = st.columns([2, 1])
                        with col1:
                            st.plotly_chart(display_risk_gauge(score), use_container_width=True)
                        with col2:
                            st.metric("Risk Level", get_risk_color(score))
                            st.markdown("**Risk Factors:**")
                            for factor in result["risk_factors"]:
                                st.write(f"• {factor}")

                        st.session_state.investigation_history.append({
                            "type": "Risk Assessment",
                            "customer": customer_id,
                            "score": score,
                            "timestamp": pd.Timestamp.now()
                        })
                    else:
                        st.error("Customer not found")
            except Exception as e:
                st.error(f"Error: {e}")
        elif not customer_id:
            st.warning("Please enter a customer ID")


def pattern_analysis_mode():
    """Analyze transaction patterns"""
    st.header("🔍 Pattern Analysis")

    customer_id = st.text_input("Enter Customer ID", placeholder="CUST001", key="pattern_cid")

    if st.button("Analyze Patterns", key="pattern_btn"):
        if customer_id and st.session_state.fraud_tools:
            try:
                with st.spinner("Analyzing patterns..."):
                    result_json = st.session_state.fraud_tools.analyze_patterns(customer_id)
                    result = json.loads(result_json)

                    if result["status"] == "success":
                        st.metric("Total Transactions", result["total_transactions"])

                        if result["patterns"]:
                            st.subheader("🚨 Detected Patterns")
                            for pattern in result["patterns"]:
                                st.warning(pattern)

                            st.subheader("⚠️ Risk Indicators")
                            cols = st.columns(len(result["risk_indicators"]) or 1)
                            for i, indicator in enumerate(result["risk_indicators"]):
                                with cols[i]:
                                    st.info(indicator)
                        else:
                            st.success("No suspicious patterns detected")

                        st.session_state.investigation_history.append({
                            "type": "Pattern Analysis",
                            "customer": customer_id,
                            "patterns_found": len(result["patterns"]),
                            "timestamp": pd.Timestamp.now()
                        })
                    else:
                        st.error("Customer not found")
            except Exception as e:
                st.error(f"Error: {e}")
        elif not customer_id:
            st.warning("Please enter a customer ID")


def generate_report_mode():
    """Generate comprehensive investigation report"""
    st.header("📋 Generate Report")

    customer_id = st.text_input("Enter Customer ID", placeholder="CUST001", key="report_cid")

    if st.button("Generate Report", key="report_btn"):
        if customer_id and st.session_state.fraud_tools:
            try:
                with st.spinner("Generating report..."):
                    result_json = st.session_state.fraud_tools.generate_report(customer_id)
                    report = json.loads(result_json)

                    if report["status"] == "success":
                        st.title(f"Fraud Investigation Report - {report['customer_name']}")
                        st.write(f"**Report Generated:** {report['report_generated']}")
                        st.write(f"**Customer ID:** {report['customer_id']}")

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Risk Score", report["risk_score"])
                        with col2:
                            st.metric("Risk Level", report["risk_level"].upper())
                        with col3:
                            st.metric("Account Status", report["account_status"])

                        st.divider()

                        col1, col2 = st.columns([2, 1])
                        with col1:
                            st.plotly_chart(display_risk_gauge(report["risk_score"]), use_container_width=True)
                        with col2:
                            st.subheader("Key Risk Factors")
                            for factor in report["key_risk_factors"]:
                                st.write(f"• {factor}")

                        st.divider()

                        st.subheader("🔍 Detected Patterns")
                        if report["detected_patterns"]:
                            for pattern in report["detected_patterns"]:
                                st.warning(pattern)
                        else:
                            st.success("No suspicious patterns detected")

                        st.divider()

                        with st.expander("📊 Transaction Summary"):
                            for key, value in report["transaction_summary"].items():
                                st.write(f"**{key.replace('_', ' ').title()}:** {value}")

                        with st.expander("📁 Open Cases"):
                            if report["case_details"]:
                                for case in report["case_details"]:
                                    st.write(f"**Case ID:** {case['case_id']}")
                                    st.write(f"**Description:** {case['description']}")
                                    st.write("---")
                            else:
                                st.info("No open cases")

                        st.divider()
                        st.subheader("📌 Recommendation")
                        st.info(report["recommendation"])

                        st.session_state.investigation_history.append({
                            "type": "Generate Report",
                            "customer": customer_id,
                            "risk_score": report["risk_score"],
                            "timestamp": pd.Timestamp.now()
                        })
                    else:
                        st.error("Customer not found")
            except Exception as e:
                st.error(f"Error: {e}")
        elif not customer_id:
            st.warning("Please enter a customer ID")


def freeform_query_mode():
    """Free-form natural language queries using the agent"""
    st.header("💬 Free-form Query")

    query = st.text_area(
        "Ask any investigation question:",
        placeholder="e.g., Investigate customer CUST004 and create a case if fraud is detected",
        height=100,
        key="freeform_query"
    )

    if st.button("Submit Query", key="freeform_btn"):
        if query and st.session_state.fraud_agent:
            try:
                with st.spinner("Processing your query..."):
                    response = st.session_state.fraud_agent.investigate(query)
                    st.markdown("### Investigation Result")
                    st.markdown(response)

                    st.session_state.investigation_history.append({
                        "type": "Free-form Query",
                        "query": query[:50] + "..." if len(query) > 50 else query,
                        "timestamp": pd.Timestamp.now()
                    })
            except Exception as e:
                st.error(f"Error processing query: {e}")
        elif not query:
            st.warning("Please enter a query")
        elif not st.session_state.fraud_agent:
            st.error("Agent not initialized")


def sidebar():
    """Create sidebar with navigation and options"""
    with st.sidebar:
        st.markdown("# 🔍 BFS Fraud Assistant")
        st.markdown("---")

        st.markdown("## Investigation Mode")
        mode = st.selectbox(
            "Select investigation type:",
            [
                "Quick Lookup",
                "Transaction Search",
                "Risk Assessment",
                "Pattern Analysis",
                "Generate Report",
                "Free-form Query"
            ],
            index=0,
            key="mode_selector"
        )
        st.session_state.current_mode = mode

        st.markdown("---")
        st.markdown("## Quick Links")

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("CUST001", help="John Smith"):
                st.session_state.lookup_cid = "CUST001"
        with col2:
            if st.button("CUST004", help="Sarah Davis"):
                st.session_state.lookup_cid = "CUST004"
        with col3:
            if st.button("CUST009", help="William Garcia"):
                st.session_state.lookup_cid = "CUST009"

        st.markdown("---")
        st.markdown("## Investigation History")
        if st.session_state.investigation_history:
            for i, inv in enumerate(reversed(st.session_state.investigation_history[-5:])):
                st.write(f"{i+1}. {inv['type']}")
                st.caption(inv.get('customer', inv.get('query', '')))
        else:
            st.info("No investigations yet")

        st.markdown("---")
        st.markdown("## System Status")
        if st.session_state.agent_ready:
            st.success("✓ Agent Ready")
        else:
            st.warning("⚠ Agent Loading...")

        st.markdown("---")
        st.caption("Built with Streamlit + LangChain + Claude AI")


def main():
    """Main application"""
    init_session_state()

    # Initialize agent
    if not st.session_state.fraud_agent:
        with st.spinner("Initializing fraud investigation agent..."):
            agent, tools = initialize_agent()
            st.session_state.fraud_agent = agent
            st.session_state.fraud_tools = tools
            if agent and tools:
                st.session_state.agent_ready = True

    if not st.session_state.fraud_agent:
        st.error("❌ Failed to initialize agent. Check your API key in .env file.")
        return

    # Sidebar
    sidebar()

    # Main content
    if st.session_state.current_mode == "Quick Lookup":
        quick_lookup_mode()
    elif st.session_state.current_mode == "Transaction Search":
        transaction_search_mode()
    elif st.session_state.current_mode == "Risk Assessment":
        risk_assessment_mode()
    elif st.session_state.current_mode == "Pattern Analysis":
        pattern_analysis_mode()
    elif st.session_state.current_mode == "Generate Report":
        generate_report_mode()
    elif st.session_state.current_mode == "Free-form Query":
        freeform_query_mode()


if __name__ == "__main__":
    main()
