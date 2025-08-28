# CashFlow MAS - Multi-Agent Financial Operations System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2.6+-green.svg)](https://github.com/langchain-ai/langgraph)

This repository contains a Proof-of-Concept student project that explores the use of a Multi-Agent System (MAS) to automate financial operations.
The system demonstrates how high-level executive goals, such as cash flow management, revenue optimization, or operational efficiency—can be autonomously translated into measurable KPIs and actionable tasks. These tasks are then delegated to specialized "worker" agents, each representing a distinct organizational role responsible for processes like dunning, dispute resolution, or other targeted financial activities.


## Motivation
Financial operations are often repetitive, rules-driven, and dependent on coordination between multiple organizational roles. This project investigates how multi-agent AI systems could streamline such processes by:
- Translating abstract strategic goals into concrete, measurable actions.
- Delegating tasks across specialized agents to mimic real-world company roles.
- Creating a feedback loop that allows the system to evaluate performance and adapt strategies over time.

Due to the scope and time constraints of this project, the system relies on simulated data and simplified KPIs. As such, the financial metrics and processes represented here are illustrative rather than fully realistic. The focus of the prototype is on demonstrating the feasibility of agent orchestration and adaptive decision-making, rather than on precise financial modeling.

## How It Works

The project uses a local **LangGraph** server to coordinate agent interactions. It is based on the standard [LangGraph Python template](https://github.com/langchain-ai/new-langgraph-project) and can be set up using the [LangGraph Platform tutorial](https://langchain-ai.github.io/langgraph/tutorials/langgraph-platform/local-server/).

The system consists of two core graphs simulating a full **Plan → Act → Measure → Learn** cycle:



1.  **`overarching_agent` – Serves as the orchestrator:** It interprets financial goals, consults a KPI knowledge base to design a strategy, and delegates tasks to worker agents such as the Dunning Agent.

2.  **`review_agent` – Provides the feedback loop:** 
It evaluates outcomes over a simulated time horizon, assesses the effectiveness of the strategy, and generates recommendations for improvement in the next cycle.

This architecture illustrates a system that not only executes tasks but also evaluates and adapts its strategies over time.

## Demo

The screenshot below shows the LangGraph server during the **initiation cycle**.
It demonstrates how the overarching agent translates a financial target into KPIs, formulates a strategy, and delegates tasks to specialized worker agents, such as the Dunning Agent and Dispute Resolution Agent. The outputs of the respective agents are collapsed for clarity.

![LangGraph Execution Screenshot](/assets/screenshot.png)

## Getting Started

1. Create and activate a virtual environment, then install dependencies and the [LangGraph CLI](https://langchain-ai.github.io/langgraph/concepts/langgraph_cli/):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e . "langgraph-cli[inmem]"
```

2. Create a .env file for any required API keys:

```text
LANGSMITH_API_KEY=lsv2...
GOOGLE_API_KEY=AI...

```

3. Start the LangGraph Server.

```shell
langgraph dev
```
