import json
import os
from langchain_core.tools import Tool
from langgraph.prebuilt import create_react_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from fraud_tools import FraudAnalysisTools


class FraudInvestigationAgent:
    """LangChain-based Fraud Investigation Agent"""

    def __init__(self, api_key: str = None, model: str = None, base_url: str = None):
        self.fraud_tools = FraudAnalysisTools()

        if not api_key:
            api_key = os.getenv("ANTHROPIC_API_KEY")
        if not model:
            model = os.getenv("MODEL_NAME", "global.anthropic.claude-sonnet-4-6")
        if not base_url:
            base_url = os.getenv("BASE_URL")

        self.llm = ChatAnthropic(
            api_key=api_key,
            model=model,
            temperature=0.7,
            max_tokens=2048,
            base_url=base_url
        )
        self.tools = self._create_tools()
        self.agent = self._create_agent()

    def _create_tools(self) -> list:
        """Create LangChain tools from fraud analysis functions"""
        tools = [
            Tool(
                name="search_transactions",
                func=self._call_search_transactions,
                description="Search transactions by customer_id, amount range, or status. "
                           "Returns matching transactions with details."
            ),
            Tool(
                name="get_customer_info",
                func=self._call_get_customer_info,
                description="Get customer profile information including account age, "
                           "risk level, and transaction summary."
            ),
            Tool(
                name="analyze_patterns",
                func=self._call_analyze_patterns,
                description="Detect suspicious patterns in customer transactions including "
                           "high-value activity, international transactions, cryptocurrency, "
                           "and unusual hours."
            ),
            Tool(
                name="calculate_risk_score",
                func=self._call_calculate_risk_score,
                description="Calculate fraud risk score (0-100) for a customer based on account "
                           "age, risk level, transaction patterns, and open cases."
            ),
            Tool(
                name="create_investigation_case",
                func=self._call_create_investigation_case,
                description="Create a new fraud investigation case with customer_id and "
                           "description. Returns case_id and confirmation."
            ),
            Tool(
                name="generate_report",
                func=self._call_generate_report,
                description="Generate comprehensive fraud investigation report including risk "
                           "score, patterns, transaction summary, and recommendations."
            ),
        ]
        return tools

    def _call_search_transactions(self, params: str) -> str:
        """Wrapper for search_transactions tool"""
        try:
            args = json.loads(params) if isinstance(params, str) else params
            return self.fraud_tools.search_transactions(**args)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def _call_get_customer_info(self, customer_id: str) -> str:
        """Wrapper for get_customer_info tool"""
        try:
            return self.fraud_tools.get_customer_info(customer_id)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def _call_analyze_patterns(self, customer_id: str) -> str:
        """Wrapper for analyze_patterns tool"""
        try:
            return self.fraud_tools.analyze_patterns(customer_id)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def _call_calculate_risk_score(self, customer_id: str) -> str:
        """Wrapper for calculate_risk_score tool"""
        try:
            return self.fraud_tools.calculate_risk_score(customer_id)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def _call_create_investigation_case(self, params: str) -> str:
        """Wrapper for create_investigation_case tool"""
        try:
            args = json.loads(params) if isinstance(params, str) else params
            return self.fraud_tools.create_investigation_case(**args)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def _call_generate_report(self, customer_id: str) -> str:
        """Wrapper for generate_report tool"""
        try:
            return self.fraud_tools.generate_report(customer_id)
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    def _create_agent(self):
        """Create LangChain agent with tools"""
        return create_react_agent(
            self.llm,
            self.tools
        )

    def investigate(self, query: str, chat_history: list = None) -> str:
        """Run investigation based on user query"""
        from langchain_core.messages import HumanMessage

        if chat_history is None:
            chat_history = []

        messages = chat_history + [HumanMessage(content=query)]

        result = self.agent.invoke({"messages": messages})

        if isinstance(result, dict) and "messages" in result:
            last_message = result["messages"][-1]
            return last_message.content if hasattr(last_message, 'content') else str(last_message)
        return "Investigation completed."

    def get_investigation_log(self) -> list:
        """Get all investigations conducted"""
        return self.fraud_tools.investigation_log
