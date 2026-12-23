from __future__ import annotations

from typing import Any, TypedDict
from uuid import uuid4

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.types import Command, interrupt

from app.agents import SPECIALIST_NAMES, build_report, run_specialist
from app.core.schemas import CaseRecord, InvestigationReport
from app.tools.read_only import get_case_record


class InvestigationState(TypedDict, total=False):
    case_id: str
    case: dict[str, Any]
    stages: dict[str, dict[str, Any]]
    executed_agents: list[str]
    report: dict[str, Any]
    session_id: str
    awaiting_analyst: bool
    review: dict[str, Any]


_CHECKPOINTER = MemorySaver()
_RESUMABLE_SESSIONS: set[str] = set()


def _compile_workflow():
    graph = StateGraph(InvestigationState)

    for specialist in SPECIALIST_NAMES:
        def execute(state: InvestigationState, name: str = specialist) -> InvestigationState:
            case = CaseRecord.model_validate(state["case"])
            stages = dict(state.get("stages", {}))
            stages[name] = run_specialist(case, name, stages)
            executed = [*state.get("executed_agents", []), name]
            update: InvestigationState = {"stages": stages, "executed_agents": executed}
            if name == "resolution":
                update["report"] = build_report(
                    case,
                    "langgraph",
                    "langgraph_interrupt",
                    stages,
                    executed,
                    state["session_id"],
                ).model_dump(mode="json")
            return update

        graph.add_node(specialist, execute)

    def analyst_gate(state: InvestigationState) -> InvestigationState:
        review = interrupt({
            "type": "analyst_review",
            "case_id": state["case_id"],
            "session_id": state["session_id"],
            "message": "Investigation is paused for an authorized human analyst.",
        })
        report = dict(state["report"])
        report["awaiting_analyst"] = False
        return {"review": review, "report": report, "awaiting_analyst": False}

    graph.add_node("analyst_gate", analyst_gate)
    graph.set_entry_point(SPECIALIST_NAMES[0])
    for current, following in zip(SPECIALIST_NAMES, (*SPECIALIST_NAMES[1:], "analyst_gate")):
        graph.add_edge(current, following)
    graph.add_edge("analyst_gate", END)
    return graph.compile(checkpointer=_CHECKPOINTER)


_WORKFLOW = _compile_workflow()


def run_langgraph(case_id: str, case_record: CaseRecord | None = None) -> InvestigationReport:
    case = case_record or get_case_record(case_id)
    session_id = f"langgraph-{case_id}-{uuid4()}"
    config = {"configurable": {"thread_id": session_id}}
    state = _WORKFLOW.invoke(
        {
            "case_id": case_id,
            "case": case.model_dump(mode="json"),
            "stages": {},
            "executed_agents": [],
            "session_id": session_id,
            "awaiting_analyst": True,
        },
        config,
    )
    _RESUMABLE_SESSIONS.add(session_id)
    return InvestigationReport.model_validate(state["report"])


def resume_langgraph(
    session_id: str,
    decision: str,
    analyst_id: str,
    rationale: str,
) -> InvestigationReport:
    if session_id not in _RESUMABLE_SESSIONS:
        raise KeyError("No paused LangGraph session exists for this case")
    state = _WORKFLOW.invoke(
        Command(resume={
            "decision": decision,
            "analyst_id": analyst_id,
            "rationale": rationale,
        }),
        {"configurable": {"thread_id": session_id}},
    )
    _RESUMABLE_SESSIONS.remove(session_id)
    return InvestigationReport.model_validate(state["report"])