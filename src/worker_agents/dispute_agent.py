from langchain_core.output_parsers import JsonOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from pathlib import Path
import pandas as pd
import datetime
import json

from utils import load_dispute_data, identify_disputed_invoices
from .prompts import dispute_resolution_prompt_template

LOG_DIR = Path("src/logs/dispute_agent")


def _generate_resolution_plan(invoice_data: pd.Series, kpis: dict, strategy_baseline: str, history: list):
    """Uses an LLM to generate a resolution plan for a single dispute."""
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.3)
    prompt = PromptTemplate.from_template(dispute_resolution_prompt_template)
    chain = prompt | llm | JsonOutputParser()

    plan = chain.invoke({
        "kpis": json.dumps(kpis),
        "strategy_baseline": strategy_baseline,
        "invoice_id": invoice_data.get('invoice_id', 'N/A'),
        "company_name": invoice_data.get('company_name', 'N/A'),
        "importance_level": invoice_data.get('importance_level', 'N/A'),
        "payment_history_score": invoice_data.get('payment_history_score', 'N/A'),
        "dispute_status": invoice_data.get('dispute_status', 'N/A'),
        "dispute_reason_detail": invoice_data.get('dispute_reason_detail', 'No specific reason provided.'),
        "expert_name": invoice_data.get('expert_name', 'None'),
        "expert_guideline": invoice_data.get('resolution_guideline', 'None'),
        "previous_correspondence": json.dumps(history, indent=2) if history else "No previous actions on this case."
    })
    return plan


def run_dispute_process(kpis: dict, strategy_baseline: str) -> list[str]:
    """The main function to be called by the graph for dispute resolution."""
    summary_for_graph_output = []

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    all_data_df = load_dispute_data()
    disputed_invoices_df = identify_disputed_invoices(all_data_df)

    summary_for_graph_output.append(
        f"Dispute Resolution Agent identified {len(disputed_invoices_df)} invoices to resolve."
    )

    for i in range(len(disputed_invoices_df)):
        invoice_row = disputed_invoices_df.iloc[i]
        invoice_id = invoice_row['invoice_id']
        log_path = LOG_DIR / f"{invoice_id}.json"

        try:
            with open(log_path, 'r') as f:
                case_history = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            case_history = []

        new_resolution_step = _generate_resolution_plan(
            invoice_row, kpis, strategy_baseline, case_history
        )

        new_resolution_step['timestamp'] = datetime.datetime.now().isoformat()

        case_history.append(new_resolution_step)

        with open(log_path, 'w') as f:
            json.dump(case_history, f, indent=2)

        email_part = new_resolution_step.get('email_to_customer', {})
        log_entry = (
            f"--- RESOLUTION STEP FOR {invoice_id} ---\n"
            f"Action Type: {new_resolution_step.get('action_type')}\n"
            f"Internal Summary: {new_resolution_step.get('summary')}\n"
            f"--- Email to Customer ---\n"
            f"Subject: {email_part.get('subject', 'N/A')}\n"
            f"Body: {email_part.get('body', 'N/A')}\n"
        )
        summary_for_graph_output.append(log_entry)

    return summary_for_graph_output
