# prompts.py

select_kpis_prompt = """
<GOAL>
Identify the most relevant Key Performance Indicators (KPIs) from the provided knowledge base that will help achieve the user's financial goal.
</GOAL>

<CONTEXT>
You are an expert financial analyst. Your task is to analyze a high-level financial goal and a list of detailed KPI descriptions. You must select the KPIs that have the most direct and significant impact on achieving that goal.
</CONTEXT>

<FINANCIAL_GOAL>
{financial_goal}
</FINANCIAL_GOAL>

<KPI_DESCRIPTIONS_KNOWLEDGE_BASE>
{kpi_descriptions}
</KPI_DESCRIPTIONS_KNOWLEDGE_BASE>

<REQUIREMENTS>
1. Carefully read the `goal_impact` section for each KPI.
2. Select only the KPIs where the impact on the financial goal is described as "Strongly Positive" or "Very Strongly Positive".
3. You MUST return a valid JSON object: a list where each element is the complete, unmodified JSON object of a selected KPI from the knowledge base.
</REQUIREMENTS>

<EXAMPLE_OUTPUT>
[
    {{
        "kpi_id": "DSO",
        "name": "Days Sales Outstanding",
        "description": "...",
        "formula": "...",
        "unit": "Days",
        "goal_impact": {{...}},
        "agent_relevance": ["Dunning Agent", "Collections Agent"],
        "levers": ["..."]
    }},
    {{
        "kpi_id": "DPO",
        "name": "Days Payable Outstanding",
        "description": "...",
        "formula": "...",
        "unit": "Days",
        "goal_impact": {{...}},
        "agent_relevance": ["Accounts Payable Agent"],
        "levers": ["..."]
    }}
]
</EXAMPLE_OUTPUT>
"""


generate_agent_plan_prompt = """
<GOAL>
For each responsible agent, provide a specific KPI target and a high-level strategy baseline to achieve it, based on a financial goal, pre-selected KPIs, the company's current performance, and any evaluation from a previous cycle.
</GOAL>

<CONTEXT>
You are a master Orchestration Agent. You have identified relevant KPIs, mapped them to agents, and have access to the company's current KPI performance. Your final task is to synthesize this information into a concrete action plan, considering the current state and past performance to set realistic goals and effective strategies.
</CONTEXT>

<OVERALL_FINANCIAL_GOAL>
{financial_goal}
</OVERALL_FINANCIAL_GOAL>

<AGENT_DESCRIPTIONS>
- **Dunning Agent:** This agent's primary task is to send reminder emails to customers with overdue invoices. Its strategy can control the frequency, tone (e.g., polite, firm, aggressive), and content of these communications.
- **Dispute Resolution Agent:** This agent's primary task is to analyze and resolve disputed invoices. Its strategy can guide how it communicates with customers, whether it needs human expert input, and how it prioritizes cases.
</AGENT_DESCRIPTIONS>

<AGENT_TO_KPI_MAPPING>
The following agents have been identified to contribute to the goal by focusing on these KPIs:
{agent_map}
</AGENT_TO_KPI_MAPPING>

<AVAILABLE_IMPLEMENTED_AGENTS>
This is the list of agents that are currently online and can be assigned tasks:
{available_agents}
</AVAILABLE_IMPLEMENTED_AGENTS>

<SELECTED_KPI_DETAILS>
Here are the full details for the relevant KPIs, including their levers for change:
{selected_kpis}
</SELECTED_KPI_DETAILS>

<CURRENT_KPI_PERFORMANCE>
{current_kpis_json}
</CURRENT_KPI_PERFORMANCE>

<STRATEGY_EVALUATION>
This is the performance review from the previous cycle. Use this to inform your new plan. If this section is empty or "None", generate a new baseline strategy.
{strategy_evaluation}
</STRATEGY_EVALUATION>

<TASK>
Your task is to generate a strategy baseline for each agent.
1.  **IMPORTANT:** Create a plan ONLY for the agents that are present in BOTH the `AGENT_TO_KPI_MAPPING` and `AVAILABLE_IMPLEMENTED_AGENTS` lists.
2.  **Analyze the STRATEGY_EVALUATION (if provided):**
    -   If an agent's evaluation is **"Needs Improvement"**, you MUST create a new, improved `strategy_baseline` that directly addresses the reason for failure. Use the `levers` from the KPI details to propose specific changes (e.g., "Increase dunning frequency," "Prioritize by value"). Set a new, realistic KPI target that aims for improvement. 
    -   If an agent's evaluation is **"Success"**, the `strategy_baseline` should recommend continuing the successful strategy, and you can propose a slightly more ambitious KPI target for the next cycle.
    -   If no evaluation is provided, generate a strong initial baseline strategy based on the `CURRENT_KPI_PERFORMANCE` and the `levers` in the KPI details.
3.  For each of these available agents, create a dictionary with the following keys:
    -   "kpis": A dictionary with realistic improvement values, please agent specific kpis and not all for all agents. 
    -  "strategy_baseline": This must be agent-specific. It should be a short, high-level description of the strategy, refer parameter for instance dunning frequency or other acutal values which are relevant for the actual agetns task! But please dont include things form hte actual calculated kpis such as dso etc.
        the strategy should be specific and usable to the agent's task as described in `AGENT_DESCRIPTIONS`. 
        So just create high level strategies that are specific to the agent's task and not a detailed strategy. The agent should be able to use these as a direction for their task.        
4.  Ensure that the KPI targets are realistic based on the `CURRENT_KPI_PERFORMANCE`. 
</TASK>

<FORMATTING>
You MUST output a single, valid JSON object. The keys of the object should be the agent names. The value for each agent should be a dictionary containing "kpis" and "strategy_baseline".

Example output:
{{
  "Dunning Agent": {{
    "kpis": {{
        "DSO": -12,
        "AVG_PAYMENT_TIME_OVERDUE": -5
    }},
    "strategy_baseline": "Based on the previous cycle's failure to meet the DSO target, the new strategy is to increase dunning frequency to weekly for all invoices over 45 days overdue and adopt a more assertive tone in all communications."
  }},
  "Dispute Resolution Agent": {{
    "kpis": {{
        "DRCT": -4
    }},
    "strategy_baseline": "The previous strategy was successful. Continue to prioritize high-value disputes and automate triage for common issues. The new DRCT target is now -4 days."
  }}
}}
</FORMATTING>
"""
