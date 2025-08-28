from langchain_core.output_parsers import JsonOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langgraph.graph import StateGraph, END
import pandas as pd
from pathlib import Path
import pathlib
import json

from .state import ReviewerState, ReviewerStateInput, ReviewerStateOutput
from .prompts import generate_review_prompt
from utils import calculate_all_kpis, load_kpi_descriptions

LOG_DIR = pathlib.Path("src/logs/review_agent")

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)

json_parser = JsonOutputParser()


def review_agent(state: ReviewerState):
    """
    A single node that performs the entire review process: loading context,
    calculating KPIs, and generating the final review summary.
    """
    # Load Context
    log_path = pathlib.Path("src/logs/overarching_agent/mission_log.json")
    with open(log_path, 'r') as f:
        mission_log = json.load(f)

    invoices_month1_df = pd.read_csv("src/data/invoices_month1.csv")
    invoices_month2_df = pd.read_csv("src/data/invoices_month2.csv")

    # Calculate KPIs
    initial_kpis = calculate_all_kpis(invoices_month1_df)
    current_kpis = calculate_all_kpis(invoices_month2_df)
    kpi_analysis = {
        "initial_kpis": initial_kpis,
        "current_kpis": current_kpis
    }

    # Generate Review
    kpi_knowledge_base = load_kpi_descriptions()
    prompt = PromptTemplate.from_template(generate_review_prompt)
    chain = prompt | llm | json_parser
    review_summary = chain.invoke({
        "mission_log": json.dumps(mission_log, indent=2),
        "kpi_analysis_json": json.dumps(kpi_analysis, indent=2),
        "kpi_knowledge_base": json.dumps(kpi_knowledge_base, indent=2)
    })

    # Save the review log
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    review_log_path = LOG_DIR / "review_log.json"
    with open(review_log_path, 'w') as f:
        json.dump(review_summary, f, indent=2)

    # Return all the final state values at once
    return {
        "mission_log": mission_log,
        "kpi_analysis": kpi_analysis,
        "review_summary": review_summary
    }


def placeholder_function(state):
    """Placeholder function for unused graph nodes."""
    return {}


builder = StateGraph(ReviewerState, input_schema=ReviewerStateInput,
                     output_schema=ReviewerStateOutput)

builder.add_node("review_agent", review_agent)
builder.add_node("strategie_planner", placeholder_function)
builder.add_node("human_review", placeholder_function)
builder.add_node("dunning_agent", placeholder_function)
builder.add_node("dispute_agent", placeholder_function)

builder.set_entry_point("review_agent")
builder.add_edge("review_agent", "strategie_planner")
builder.add_edge("strategie_planner", "human_review")


def should_run_agent(state: ReviewerState):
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
    return ["dunning_agent", "dispute_agent"]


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
