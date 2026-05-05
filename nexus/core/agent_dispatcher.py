"""
Agent Dispatcher for EVE Nexus Phase 2.
Routes tasks to Ruflo agent swarm and collects results.
"""

import json
import asyncio
from typing import Dict, Optional, Any, List
from datetime import datetime
from dataclasses import dataclass

from .state_machine import Task


@dataclass
class AgentSpec:
    """Specification for a specialized agent."""
    name: str
    role: str
    department: str
    description: str
    model: str = "haiku"  # haiku, sonnet, or opus
    timeout_seconds: int = 120
    capabilities: List[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Ruflo dispatch."""
        return {
            "agent_name": self.name,
            "agent_type": self.role,
            "department": self.department,
            "description": self.description,
            "model": self.model,
            "timeout_seconds": self.timeout_seconds,
            "capabilities": self.capabilities or []
        }


class AgentPool:
    """Manages the pool of specialized agents per department."""

    def __init__(self):
        self.agents: Dict[str, List[AgentSpec]] = {}
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize all department agents."""
        self.agents = {
            "hr": self._create_hr_agents(),
            "sales": self._create_sales_agents(),
            "engineering": self._create_engineering_agents(),
            "finance": self._create_finance_agents(),
            "qa": self._create_qa_agents()
        }

    def _create_hr_agents(self) -> List[AgentSpec]:
        """Create HR department agents."""
        return [
            AgentSpec("recruiter", "recruiting_specialist", "hr", "Sources and screens job candidates"),
            AgentSpec("hr_verifier", "background_verifier", "hr", "Verifies candidate credentials and backgrounds"),
            AgentSpec("onboarding_agent", "onboarding_specialist", "hr", "Handles employee onboarding processes"),
            AgentSpec("compliance_officer", "compliance_specialist", "hr", "Ensures HR compliance with regulations"),
            AgentSpec("benefits_agent", "benefits_specialist", "hr", "Manages employee benefits and packages"),
            AgentSpec("payroll_agent", "payroll_specialist", "hr", "Processes payroll and compensation"),
            AgentSpec("er_agent", "employee_relations", "hr", "Handles employee relations and disputes"),
            AgentSpec("policy_agent", "policy_advisor", "hr", "Creates and updates HR policies"),
            AgentSpec("performance_agent", "performance_manager", "hr", "Manages performance reviews and feedback"),
            AgentSpec("hr_analyst", "hr_analyst", "hr", "Analyzes HR metrics and trends")
        ]

    def _create_sales_agents(self) -> List[AgentSpec]:
        """Create Sales department agents."""
        return [
            AgentSpec("lead_qualifier", "lead_qualifier", "sales", "Qualifies and scores leads"),
            AgentSpec("account_mgr", "account_manager", "sales", "Manages existing customer accounts"),
            AgentSpec("deal_closer", "deal_specialist", "sales", "Negotiates and closes deals"),
            AgentSpec("proposal_gen", "proposal_generator", "sales", "Generates customized proposals"),
            AgentSpec("pipeline_mgr", "pipeline_manager", "sales", "Manages sales pipeline and forecasts"),
            AgentSpec("contract_spec", "contract_specialist", "sales", "Drafts and reviews contracts"),
            AgentSpec("sales_analyst", "sales_analyst", "sales", "Analyzes sales data and trends"),
            AgentSpec("territory_mgr", "territory_manager", "sales", "Manages geographic territories"),
            AgentSpec("forecaster", "forecaster", "sales", "Forecasts revenue and quotas"),
            AgentSpec("cs_agent", "customer_success", "sales", "Ensures customer success and retention")
        ]

    def _create_engineering_agents(self) -> List[AgentSpec]:
        """Create Engineering department agents."""
        return [
            AgentSpec("architect", "architect", "engineering", "Designs system architecture", model="sonnet"),
            AgentSpec("backend_eng", "backend_engineer", "engineering", "Builds backend systems"),
            AgentSpec("frontend_eng", "frontend_engineer", "engineering", "Builds frontend interfaces"),
            AgentSpec("devops_eng", "devops_engineer", "engineering", "Manages infrastructure and deployment"),
            AgentSpec("code_reviewer", "code_reviewer", "engineering", "Reviews code quality and standards"),
            AgentSpec("perf_eng", "performance_engineer", "engineering", "Optimizes performance"),
            AgentSpec("security_eng", "security_engineer", "engineering", "Audits security and identifies vulnerabilities"),
            AgentSpec("db_specialist", "database_specialist", "engineering", "Designs and optimizes databases"),
            AgentSpec("api_designer", "api_designer", "engineering", "Designs and documents APIs"),
            AgentSpec("infra_eng", "infrastructure_engineer", "engineering", "Manages cloud infrastructure")
        ]

    def _create_finance_agents(self) -> List[AgentSpec]:
        """Create Finance department agents."""
        return [
            AgentSpec("budget_analyst", "budget_analyst", "finance", "Analyzes and creates budgets"),
            AgentSpec("forecaster_fin", "forecaster", "finance", "Forecasts financial performance"),
            AgentSpec("auditor", "auditor", "finance", "Audits financial records"),
            AgentSpec("expense_mgr", "expense_manager", "finance", "Manages expenses and reimbursements"),
            AgentSpec("accounting_spec", "accounting_specialist", "finance", "Handles accounting and bookkeeping"),
            AgentSpec("tax_advisor", "tax_advisor", "finance", "Provides tax planning and advice"),
            AgentSpec("financial_analyst", "financial_analyst", "finance", "Analyzes financial data"),
            AgentSpec("cost_optimizer", "cost_optimizer", "finance", "Identifies cost optimization opportunities"),
            AgentSpec("reporting_agent", "reporting_agent", "finance", "Generates financial reports"),
            AgentSpec("compliance_fin", "compliance_checker", "finance", "Ensures financial compliance")
        ]

    def _create_qa_agents(self) -> List[AgentSpec]:
        """Create QA & Testing department agents."""
        return [
            AgentSpec("unit_tester", "unit_tester", "qa", "Writes and runs unit tests"),
            AgentSpec("integration_tester", "integration_tester", "qa", "Tests component integration"),
            AgentSpec("perf_tester", "performance_tester", "qa", "Performs load and performance testing"),
            AgentSpec("security_auditor", "security_auditor", "qa", "Audits security vulnerabilities"),
            AgentSpec("uat_agent", "uat_specialist", "qa", "Conducts user acceptance testing"),
            AgentSpec("regression_tester", "regression_tester", "qa", "Tests for regressions"),
            AgentSpec("load_tester", "load_tester", "qa", "Tests system under load"),
            AgentSpec("compliance_qa", "compliance_validator", "qa", "Validates regulatory compliance"),
            AgentSpec("docs_validator", "docs_validator", "qa", "Validates documentation accuracy"),
            AgentSpec("test_automation", "test_automation_engineer", "qa", "Automates test suites")
        ]

    def get_agents_for_department(self, department: str) -> List[AgentSpec]:
        """Get all agents for a department."""
        return self.agents.get(department, [])

    def get_agent_by_name(self, agent_name: str) -> Optional[AgentSpec]:
        """Get a specific agent by name."""
        for dept_agents in self.agents.values():
            for agent in dept_agents:
                if agent.name == agent_name:
                    return agent
        return None

    def list_all_agents(self) -> Dict[str, List[Dict[str, Any]]]:
        """List all agents by department."""
        return {
            dept: [agent.to_dict() for agent in agents]
            for dept, agents in self.agents.items()
        }


class RufloDispatcher:
    """
    Dispatches tasks to Ruflo agent swarm.
    Handles async execution and result collection.
    """

    def __init__(self):
        self.agent_pool = AgentPool()
        self.pending_tasks: Dict[str, Dict[str, Any]] = {}
        self.completed_tasks: Dict[str, Dict[str, Any]] = {}

    async def dispatch(self, task: Task, department: str) -> Dict[str, Any]:
        """
        Dispatch a task to Ruflo agents for the given department.
        Returns result from agent execution.
        """
        agents = self.agent_pool.get_agents_for_department(department)

        if not agents:
            return {
                "status": "error",
                "error": f"No agents found for department: {department}"
            }

        # Build agent dispatch payload
        dispatch_payload = {
            "task_id": task.task_id,
            "voice_command": task.voice_command,
            "department": department,
            "agents": [agent.to_dict() for agent in agents[:3]],  # Use top 3 agents
            "timeout_seconds": task.timeout_seconds,
            "cost_budget": task.cost_budget,
            "created_at": datetime.now().isoformat()
        }

        # In production, this would call Ruflo's agent dispatcher
        # For now, simulate the execution
        result = await self._simulate_agent_execution(task, dispatch_payload, agents)

        self.pending_tasks[task.task_id] = dispatch_payload
        self.completed_tasks[task.task_id] = result

        return result

    async def _simulate_agent_execution(
        self,
        task: Task,
        payload: Dict[str, Any],
        agents: List[AgentSpec]
    ) -> Dict[str, Any]:
        """
        Simulate agent execution.
        In production, Ruflo would coordinate the real agents.
        """
        # Simulate async work
        await asyncio.sleep(0.1)

        # Build result from agents
        return {
            "status": "success",
            "department": payload["department"],
            "task_id": task.task_id,
            "agents_executed": [agent.name for agent in agents[:3]],
            "output": f"Task '{task.voice_command}' processed by {payload['department']} agents",
            "results": {
                agent.name: {
                    "status": "completed",
                    "output": f"{agent.name} completed task",
                    "cost": 0.15
                }
                for agent in agents[:3]
            },
            "total_cost": 0.45,
            "completed_at": datetime.now().isoformat()
        }

    def get_pending_tasks(self) -> Dict[str, Dict[str, Any]]:
        """Get all pending tasks."""
        return self.pending_tasks

    def get_completed_tasks(self) -> Dict[str, Dict[str, Any]]:
        """Get all completed tasks."""
        return self.completed_tasks

    def get_task_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get result for a specific task."""
        return self.completed_tasks.get(task_id)

    def export_agents_as_json(self) -> str:
        """Export all agents as JSON."""
        return json.dumps(self.agent_pool.list_all_agents(), indent=2)
