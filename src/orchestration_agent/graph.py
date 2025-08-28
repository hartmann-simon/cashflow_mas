from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

from .state import OverarchingState, OverarchingStateInput, OverarchingStateOutput
from .prompts import select_kpis_prompt, generate_agent_plan_prompt
from worker_agents.dunning_agent import run_dunning_process
from worker_agents.dispute_agent import run_dispute_process
from utils import load_kpi_descriptions, calculate_all_kpis

from collections import defaultdict
from pathlib import Path
import pandas as pd
import json

LOG_DIR = Path("src/logs/overarching_agent")

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)
json_parser = JsonOutputParser()


def kpi_translator(state: OverarchingState):
    """
    A single, powerful node that translates the high-level financial goal into
    a list of relevant KPIs and a map of which agents are responsible for them.
    """

    financial_target = state.financial_target
    kpi_descriptions = load_kpi_descriptions()

    prompt = PromptTemplate(
        template=select_kpis_prompt,
        input_variables=["financial_goal", "kpi_descriptions"],
    )
    chain = prompt | llm | json_parser
    selected_kpis = chain.invoke({
        "financial_goal": financial_target,
        "kpi_descriptions": json.dumps(kpi_descriptions, indent=2)
    })

    agent_map = defaultdict(list)
    for kpi in selected_kpis:
        kpi_id = kpi.get("kpi_id")
        relevant_agents = kpi.get("agent_relevance", [])
        for agent_name in relevant_agents:
            if kpi_id not in agent_map[agent_name]:
                agent_map[agent_name].append(kpi_id)

    # Return updates for both state fields
    return {"Identified_KPIs": selected_kpis, "Responsible_Agents_Map": agent_map}


def strategy_planner(state: OverarchingState):
    """
    Generates the plan and saves the log. It no longer prepares payloads.
    """
    available_agents = ["Dunning Agent", "Dispute Resolution Agent"]
    invoices_month1_df = pd.read_csv("src/data/invoices_month1.csv")
    current_kpis = calculate_all_kpis(invoices_month1_df)
    prompt = PromptTemplate(
        template=generate_agent_plan_prompt,
        input_variables=["financial_goal", "agent_map", "selected_kpis",
                         "strategy_evaluation", "available_agents"]
    )
    chain = prompt | llm | json_parser
    final_plan = chain.invoke({
        "financial_goal": state.financial_target,
        "agent_map": json.dumps(state.Responsible_Agents_Map, indent=2),
        "selected_kpis": json.dumps(state.Identified_KPIs, indent=2),
        "strategy_evaluation": state.strategy_evaluation or 'None',
        "available_agents": json.dumps(available_agents),
        "current_kpis_json": json.dumps(current_kpis)
    })

    mission_log = {
        "financial_goal": state.financial_target,
        "final_plan": final_plan
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / "mission_log.json"
    with open(log_path, 'w') as f:
        json.dump(mission_log, f, indent=2)

    return {"final_plan": final_plan}


def human_review(state: OverarchingState):
    """
    A passthrough node to represent a human review checkpoint in the graph.
    It has no functionality other than creating a clear step in the process.
    """
    # This node doesn't need to return anything, as the payloads are already in the state.
    return {}


def dunning_agent(state: OverarchingState):
    """
    A dedicated node that executes the dunning process using its specific instructions.
    """
    task_instructions = state.final_plan["Dunning Agent"]
    summary = run_dunning_process(
        kpis=task_instructions['kpis'],
        strategy_baseline=task_instructions['strategy_baseline']
    )
    return {"agent_execution_summary": summary}


def dispute_agent(state: OverarchingState):
    """A node that executes the dispute resolution process."""
    task_instructions = state.final_plan["Dispute Resolution Agent"]
    summary = run_dispute_process(
        kpis=task_instructions['kpis'],
        strategy_baseline=task_instructions['strategy_baseline']
    )
    return {"agent_execution_summary": summary}


builder = StateGraph(
    OverarchingState,
    input_schema=OverarchingStateInput,
    output_schema=OverarchingStateOutput,
)

builder.add_node("kpi_translator", kpi_translator)
builder.add_node("strategy_planner", strategy_planner)
builder.add_node("dunning_agent", dunning_agent)
builder.add_node("dispute_agent", dispute_agent)
builder.add_node("human_review", human_review)

builder.set_entry_point("kpi_translator")
builder.add_edge("kpi_translator", "strategy_planner")
builder.add_edge("strategy_planner", "human_review")


def should_run_agent(state: OverarchingState):
    """This function now checks the keys in final_plan to decide which agents to run."""
    agent_to_node_map = {
        "Dunning Agent": "dunning_agent",
        "Dispute Resolution Agent": "dispute_agent",
    }

    plan = state.final_plan or {}

    tasks_to_run = [
        agent_to_node_map[agent_name]
        for agent_name in plan.keys()
        if agent_name in agent_to_node_map
    ]
    return tasks_to_run


builder.add_conditional_edges(
    "human_review",
    should_run_agent,
    {
        "dunning_agent": "dunning_agent",
        "dispute_agent": "dispute_agent"
    }
)

builder.add_edge("dunning_agent", END)
builder.add_edge("dispute_agent", END)

graph = builder.compile()
