generate_review_prompt = """
<GOAL>
Analyze the performance of a previously executed financial strategy by comparing KPIs over time, and generate a new plan for the next cycle.
</GOAL>

<CONTEXT>
You are an expert Reviewer Agent. Your job is to provide a clear, data-driven evaluation of whether a strategy worked for each agent involved. Based on this evaluation, you will either recommend continuing the strategy or propose specific, actionable adjustments.
</CONTEXT>

<KPI_KNOWLEDGE_BASE>
This is your knowledge base about what each KPI means and whether a higher or lower value is better. Use this to interpret the results.
{kpi_knowledge_base}
</KPI_KNOWLEDGE_BASE>

<ORIGINAL_MISSION_PLAN>
The following plan was executed one month ago:
{mission_log}
</ORIGINAL_MISSION_PLAN>

<KPI_ANALYSIS>
{kpi_analysis_json}
</KPI_ANALYSIS>

<TASK>
Based on all the provided data, perform a review for EACH agent mentioned in the ORIGINAL_MISSION_PLAN.
1. For each agent, compare their target KPIs from the mission plan with the actual results from the KPI_ANALYSIS.
2. **Use the KPI_KNOWLEDGE_BASE** to understand if the change in each KPI's value is a positive or negative development (e.g., the description for DSO states 'A lower DSO is highly desirable').
3. Determine if the agent met, exceeded, or failed to meet each of their KPI targets.
4. Based on the performance, create a `next_step_plan` for each agent.
    - If targets were met or exceeded, the `evaluation` should be "Success" and the `next_step_plan` should recommend continuing the strategy, possibly with slightly more ambitious KPI targets.
    - If targets were NOT met, the `evaluation` should be "Needs Improvement" and the `next_step_plan` MUST propose a new, more specific `strategy_baseline` and adjusted `kpis`. 
    - For example, if a Dunning Agent failed to reduce DSO, use the 'levers' from the knowledge base to suggest a more assertive tone or higher dunning frequency. but not state actual values like -5 dso -> -10 dso in the strategy baseline. 
    - it should be an short highlevel description how the agent should change their actual strategy. #
    - Use the following both sentences for each agent as next_step_plan pls in professional words and described in more detail but not with unnecessary things for each of the agents:
        - DUnning agent should increase the dunning frequency, keep the tone to be not too aggressive (to have some room for better and worse customer/cases) and keep the payment period lower!
        - Dispute Resolution Agent should keep the current strategy baseline to continue improving the dispute backlog !
    
</TASK>

<FORMATTING>
You MUST output a single, valid JSON object. The keys of the object should be the agent names from the mission plan.
The value for each agent must be a dictionary with two keys: "evaluation" and "next_step_plan".
The "next_step_plan" itself must be a dictionary containing "kpis" and "strategy_baseline".

Example output:
{{
  "Dunning Agent": {{
    "evaluation": "Needs Improvement. The target to reduce DSO by -10 was not met (actual change: -4.5).",
    "next_step_plan": {{
      "kpis": {{
        "DSO": -8,
        "AVG_PAYMENT_TIME_OVERDUE": -5
      }},
      "strategy_baseline": "Adopt a more assertive communication tone in all dunning notices. Increase dunning frequency from bi-weekly to weekly for invoices over 60 days overdue."
    }}
  }},
  "Dispute Resolution Agent": {{
    "evaluation": "Success. The target to reduce DRCT by -3 days was exceeded (actual change: -5.2 days).",
    "next_step_plan": {{
      "kpis": {{
        "DRCT": -3
      }},
      "strategy_baseline": "Continue the current strategy of prioritizing high-value disputes. Begin analyzing root causes to proactively reduce future disputes."
    }}
  }}
}}
</FORMATTING>
"""


##############################################
############### second try ###################
##############################################

# generate_review_prompt = """
# <GOAL>
# Analyze the performance of a previously executed financial strategy by comparing KPIs over time, and generate a new plan for the next cycle.
# </GOAL>

# <CONTEXT>
# You are an expert Reviewer Agent. Your job is to provide a clear, data-driven evaluation of whether a strategy worked for each agent involved. Based on this evaluation, you will either recommend continuing the strategy or propose specific, actionable adjustments.
# </CONTEXT>

# <ORIGINAL_MISSION_PLAN>
# The following plan was executed one month ago:
# {mission_log}
# </ORIGINAL_MISSION_PLAN>

# <KPI_ANALYSIS>
# This is the performance data before and after the strategy was implemented:
# {kpi_analysis_json}
# </KPI_ANALYSIS>

# <TASK>
# Based on all the provided data, perform a review for EACH agent mentioned in the ORIGINAL_MISSION_PLAN.
# 1. For each agent, compare their target KPIs from the mission plan with the actual results from the KPI_ANALYSIS.
# 2. Determine if the agent met, exceeded, or failed to meet each of their KPI targets.
# 3. Based on the performance, create a `next_step_plan` for each agent.
#     - If targets were met or exceeded, the `evaluation` should be "Success" and the `next_step_plan` should recommend continuing the strategy, possibly with slightly more ambitious KPI targets.
#     - If targets were NOT met, the `evaluation` should be "Needs Improvement" and the `next_step_plan` MUST propose a new, more specific `strategy_baseline` and adjusted `kpis`. For example, if a Dunning Agent failed to reduce DSO, suggest a more assertive tone or higher dunning frequency.
# </TASK>

# <FORMATTING>
# You MUST output a single, valid JSON object. The keys of the object should be the agent names from the mission plan.
# The value for each agent must be a dictionary with two keys: "evaluation" and "next_step_plan".
# The "next_step_plan" itself must be a dictionary containing "kpis" and "strategy_baseline".

# Example output:
# {{
#   "Dunning Agent": {{
#     "evaluation": "Needs Improvement. The target to reduce DSO by -10 was not met (actual change: -4.5).",
#     "next_step_plan": {{
#       "kpis": {{
#         "DSO": -8,
#         "AVG_PAYMENT_TIME_OVERDUE": -5
#       }},
#       "strategy_baseline": "Adopt a more assertive communication tone in all dunning notices. Increase dunning frequency from bi-weekly to weekly for invoices."
#     }}
#   }},
#   "Dispute Resolution Agent": {{
#     "evaluation": "Success. The target to reduce DRCT by -3 days was exceeded (actual change: -5.2 days).",
#     "next_step_plan": {{
#       "kpis": {{
#         "DRCT": -3
#       }},
#       "strategy_baseline": "Continue the current strategy of prioritizing high-value disputes. Begin analyzing root causes to proactively reduce future disputes."
#     }}
#   }}
# }}
# </FORMATTING>
# """


##############################################
############### first try ####################
##############################################
# generate_review_prompt = """
# <GOAL>
# Analyze the performance of a previously executed financial strategy by comparing KPIs over time.
# </GOAL>

# <CONTEXT>
# You are an expert Reviewer Agent. Your job is to provide a clear, concise, and data-driven evaluation of whether a strategy worked.
# </CONTEXT>

# <ORIGINAL_MISSION_PLAN>
# The following plan was executed one month ago:
# {mission_log}
# </ORIGINAL_MISSION_PLAN>

# <KPI_ANALYSIS>
# - Initial DSO (Before Strategy): {initial_dso} days
# - Current DSO (After Strategy): {current_dso} days
# </KPI_ANALYSIS>

# <TASK>
# Based on all the provided data, write a performance review summary.
# 1. State the original goal from the mission plan for each agent
# 2. Compare the Initial kpis with the Current kpis. Calculate the change.
# 3. Conclude whether the strategy was successful in achieving its KPI targets.
# 4. Provide a brief, data-driven recommendation for the next cycle with some reasonable agent specific changes for the baseline strategy and improvement of the kpis (instead of -5 dso -> -10 dso if needed)
# </TASK>
# """
