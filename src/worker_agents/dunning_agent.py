from langchain_core.output_parsers import JsonOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
import pandas as pd
import json

from utils import load_dunning_data, identify_dunnable_invoices
from .prompts import dunning_email_prompt_template


from .prompts import dunning_email_prompt_template


def _generate_dunning_email(invoice_data: pd.Series, kpis: dict, strategy_baseline: str):
    """Uses an LLM to generate a dunning email for a single invoice."""
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.5)
    prompt = PromptTemplate.from_template(dunning_email_prompt_template)
    chain = prompt | llm | JsonOutputParser()

    email_content = chain.invoke({
        "kpis": json.dumps(kpis),
        "strategy_baseline": strategy_baseline,
        "dunning_level_plus_one": invoice_data['dunning_level'] + 1,
        "company_name": invoice_data['company_name'],
        "importance_level": invoice_data['importance_level'],
        "payment_history_score": invoice_data['payment_history_score'],
        "invoice_id": invoice_data['invoice_id'],
        "invoice_amount": invoice_data['invoice_amount'],
        "due_date": invoice_data['due_date'],
        "days_overdue": invoice_data['days_overdue']
    })

    return f"--- EMAIL FOR {invoice_data['company_name']} ({invoice_data['invoice_id']}) ---\nSubject: {email_content.get('subject')}\nBody: {email_content.get('body')}\n"


def run_dunning_process(kpis: dict, strategy_baseline: str) -> list[str]:
    """
    The main function to be called by the graph. It orchestrates the dunning steps.
    """
    summary = []

    all_data_df = load_dunning_data()

    dunnable_invoices_df = identify_dunnable_invoices(all_data_df)
    summary.append(
        f"Dunning Agent identified {len(dunnable_invoices_df)} invoices to chase.")

    for i in range(len(dunnable_invoices_df)):
        email = _generate_dunning_email(
            dunnable_invoices_df.iloc[i], kpis, strategy_baseline)
        summary.append(email)

    return summary
