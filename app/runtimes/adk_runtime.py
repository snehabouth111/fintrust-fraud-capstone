from __future__ import annotations

import asyncio
import inspect
from typing import Any, AsyncGenerator
from uuid import uuid4

from google.adk.agents import BaseAgent, SequentialAgent
from google.adk.events import Event
from google.adk.events.event_actions import EventActions
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agents import SPECIALIST_NAMES, build_report, run_specialist
from app.core.schemas import CaseRecord, InvestigationReport
from app.tools.read_only import get_case_record


APP_NAME = "fintrust_dispute_investigation"
USER_ID = "fintrust_analyst_workflow"
_SESSIONS: dict[str, dict[str, Any]] = {}


class SpecialistAgent(BaseAgent):
    specialist_name: str

    def __init__(self, specialist_name: str):
        super().__init__(
            name=specialist_name,
            description=f"Typed evidence specialist: {specialist_name}.",
            specialist_name=specialist_name,
        )

    async def _run_async_impl(self, ctx: Any) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        case = CaseRecord.model_validate(state["case"])
        stages = dict(state.get("stages", {}))
        stages[self.specialist_name] = run_specialist(case, self.specialist_name, stages)
        executed_agents = [*state.get("executed_agents", []), self.specialist_name]
        yield Event(
            author=self.name,
            content=types.Content(
                role="model",
                parts=[types.Part(text=f"{self.specialist_name} completed typed evidence analysis.")],
            ),
            actions=EventActions(state_delta={
                "stages": stages,
                "executed_agents": executed_agents,
            }),
            turnComplete=True,
        )


class RequestInputAgent(BaseAgent):
    async def _run_async_impl(self, ctx: Any) -> AsyncGenerator[Event, None]:
        case_id = ctx.session.state["case"]["case_id"]
        gate_request = {
            "type": "request_input",
            "case_id": case_id,
            "message": "Analyst confirmation is required before case routing.",
        }
        yield Event(
            author=self.name,
            content=types.Content(
                role="model",
                parts=[types.Part(text="request_input: analyst confirmation required")],
            ),
            actions=EventActions(state_delta={
                "awaiting_analyst": True,
                "gate_request": gate_request,
            }),
            customMetadata=gate_request,
            turnComplete=True,
        )


class ReviewConfirmationAgent(BaseAgent):
    async def _run_async_impl(self, ctx: Any) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        if not state.get("awaiting_analyst"):
            raise RuntimeError("The ADK session is not awaiting analyst confirmation")
        confirmation = state["pending_review"]
        yield Event(
            author=self.name,
            content=types.Content(
                role="model",
                parts=[types.Part(text="Analyst confirmation recorded; no financial action executed.")],
            ),
            actions=EventActions(state_delta={
                "review_confirmation": confirmation,
                "awaiting_analyst": False,
            }),
            turnComplete=True,
        )


def build_adk_coordinator() -> SequentialAgent:
    specialists = [SpecialistAgent(name) for name in SPECIALIST_NAMES]
    specialists.append(RequestInputAgent(name="request_input_gate"))
    return SequentialAgent(
        name="fintrust_investigation_coordinator",
        description="Coordinates typed dispute evidence specialists and pauses for analyst input.",
        sub_agents=specialists,
    )


async def _run_agent(
    runner: Runner,
    session_id: str,
    message: str,
) -> list[Event]:
    content = types.Content(role="user", parts=[types.Part(text=message)])
    return [
        event async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session_id,
            new_message=content,
        )
    ]


async def _create_session(
    service: InMemorySessionService,
    session_id: str,
    state: dict[str, Any],
) -> Any:
    result = service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=session_id, state=state)
    return await result if inspect.isawaitable(result) else result


async def _get_session(
    service: InMemorySessionService,
    session_id: str,
) -> Any:
    result = service.get_session(app_name=APP_NAME, user_id=USER_ID, session_id=session_id)
    return await result if inspect.isawaitable(result) else result


def _event_trace(events: list[Event]) -> list[str]:
    return list(dict.fromkeys(event.author for event in events))


def run_adk(case_id: str, case_record: CaseRecord | None = None) -> InvestigationReport:
    case = case_record or get_case_record(case_id)
    session_id = f"adk-{case_id}-{uuid4()}"
    service = InMemorySessionService()
    coordinator = build_adk_coordinator()
    runner = Runner(
        app_name=APP_NAME,
        agent=coordinator,
        session_service=service,
    )

    async def execute() -> tuple[list[Event], Any]:
        await _create_session(
            service,
            session_id,
            {
                "case": case.model_dump(mode="json"),
                "stages": {},
                "executed_agents": [],
                "awaiting_analyst": False,
            },
        )
        events = await _run_agent(runner, session_id, f"Investigate case {case_id} for analyst review.")
        session = await _get_session(service, session_id)
        return events, session

    events, session = asyncio.run(execute())
    state = session.state
    if not state.get("awaiting_analyst"):
        raise RuntimeError("ADK RequestInput gate did not pause for analyst review")
    trace = _event_trace(events)
    report = build_report(
        case,
        "adk",
        "adk_request_input",
        state["stages"],
        trace,
        session_id,
    )
    _SESSIONS[session_id] = {
        "service": service,
        "case_id": case_id,
        "trace": trace,
    }
    return report


def resume_adk(
    session_id: str,
    decision: str,
    analyst_id: str,
    rationale: str,
) -> dict[str, Any]:
    session_info = _SESSIONS.get(session_id)
    if session_info is None:
        raise KeyError("No paused ADK session exists for this case")
    service = session_info["service"]
    agent = ReviewConfirmationAgent(name="analyst_confirmation")
    runner = Runner(app_name=APP_NAME, agent=agent, session_service=service)

    async def execute() -> Any:
        session = await _get_session(service, session_id)
        pending_review = {
            "decision": decision,
            "analyst_id": analyst_id,
            "rationale": rationale,
        }
        await service.append_event(
            session,
            Event(
                author="analyst",
                content=types.Content(
                    role="user",
                    parts=[types.Part(text=f"Analyst decision: {decision}. Rationale: {rationale}")],
                ),
                actions=EventActions(state_delta={"pending_review": pending_review}),
            ),
        )
        await _run_agent(runner, session_id, "Resume the pending analyst confirmation.")
        return await _get_session(service, session_id)

    resumed_session = asyncio.run(execute())
    _SESSIONS.pop(session_id, None)
    return resumed_session.state["review_confirmation"]