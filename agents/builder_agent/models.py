"""
Builder Agent - 데이터 모델
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import json


# ============================================================================
# Process Analysis Models (Advisor Output)
# ============================================================================

@dataclass
class ProcessStep:
    """프로세스의 단일 단계"""
    order: int
    name: str
    description: str
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    is_manual: bool = True
    estimated_time: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "order": self.order,
            "name": self.name,
            "description": self.description,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "is_manual": self.is_manual,
            "estimated_time": self.estimated_time,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProcessStep":
        return cls(**data)


@dataclass
class Inefficiency:
    """프로세스에서 식별된 비효율 요소"""
    location: str  # 어느 단계 또는 단계 사이
    type: str  # manual, bottleneck, redundant, error_prone, etc.
    description: str
    impact: str  # low, medium, high

    def to_dict(self) -> Dict[str, Any]:
        return {
            "location": self.location,
            "type": self.type,
            "description": self.description,
            "impact": self.impact,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Inefficiency":
        return cls(**data)


@dataclass
class Suggestion:
    """개선 제안"""
    target: str  # 무엇을 개선할지
    action: str  # 어떻게 할지
    benefit: str  # 예상 효과
    implementation_complexity: str  # low, medium, high

    def to_dict(self) -> Dict[str, Any]:
        return {
            "target": self.target,
            "action": self.action,
            "benefit": self.benefit,
            "implementation_complexity": self.implementation_complexity,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Suggestion":
        return cls(**data)


@dataclass
class ProcessAnalysis:
    """Advisor 출력 - 프로세스 분석 결과"""
    original_description: str
    identified_steps: List[ProcessStep] = field(default_factory=list)
    inefficiencies: List[Inefficiency] = field(default_factory=list)
    improvement_suggestions: List[Suggestion] = field(default_factory=list)
    required_capabilities: List[str] = field(default_factory=list)
    recommended_tools: List[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_description": self.original_description,
            "identified_steps": [s.to_dict() for s in self.identified_steps],
            "inefficiencies": [i.to_dict() for i in self.inefficiencies],
            "improvement_suggestions": [s.to_dict() for s in self.improvement_suggestions],
            "required_capabilities": self.required_capabilities,
            "recommended_tools": self.recommended_tools,
        }

    @classmethod
    def from_json(cls, json_str: str) -> "ProcessAnalysis":
        data = json.loads(json_str)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProcessAnalysis":
        return cls(
            original_description=data.get("original_description", ""),
            identified_steps=[
                ProcessStep.from_dict(s) for s in data.get("identified_steps", [])
            ],
            inefficiencies=[
                Inefficiency.from_dict(i) for i in data.get("inefficiencies", [])
            ],
            improvement_suggestions=[
                Suggestion.from_dict(s) for s in data.get("improvement_suggestions", [])
            ],
            required_capabilities=data.get("required_capabilities", []),
            recommended_tools=data.get("recommended_tools", []),
        )


# ============================================================================
# Worker Plan Models (Planner Output)
# ============================================================================

@dataclass
class ScriptDefinition:
    """생성할 스크립트 정의"""
    filename: str
    purpose: str
    input_format: str
    output_format: str
    dependencies: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "filename": self.filename,
            "purpose": self.purpose,
            "input_format": self.input_format,
            "output_format": self.output_format,
            "dependencies": self.dependencies,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ScriptDefinition":
        return cls(**data)


@dataclass
class SkillDefinition:
    """생성할 Skill 정의"""
    name: str
    description: str
    scripts: List[ScriptDefinition] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
    is_existing: bool = False  # 이미 존재하는 스킬인지

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "scripts": [s.to_dict() for s in self.scripts],
            "references": self.references,
            "is_existing": self.is_existing,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SkillDefinition":
        scripts = [ScriptDefinition.from_dict(s) for s in data.get("scripts", [])]
        return cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            scripts=scripts,
            references=data.get("references", []),
            is_existing=data.get("is_existing", False),
        )


@dataclass
class PhaseDefinition:
    """Worker 에이전트의 Phase 정의"""
    name: str
    purpose: str
    steps: List[str] = field(default_factory=list)
    skills_used: List[str] = field(default_factory=list)
    error_handling: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "purpose": self.purpose,
            "steps": self.steps,
            "skills_used": self.skills_used,
            "error_handling": self.error_handling,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PhaseDefinition":
        return cls(**data)


@dataclass
class WorkerPlan:
    """Planner 출력 - Worker 에이전트 설계"""
    worker_name: str
    worker_description: str
    phases: List[PhaseDefinition] = field(default_factory=list)
    required_skills: List[SkillDefinition] = field(default_factory=list)
    tools_needed: List[str] = field(default_factory=list)
    model_recommendation: str = "sonnet"  # sonnet, opus, haiku

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "worker_name": self.worker_name,
            "worker_description": self.worker_description,
            "phases": [p.to_dict() for p in self.phases],
            "required_skills": [s.to_dict() for s in self.required_skills],
            "tools_needed": self.tools_needed,
            "model_recommendation": self.model_recommendation,
        }

    @classmethod
    def from_json(cls, json_str: str) -> "WorkerPlan":
        data = json.loads(json_str)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkerPlan":
        return cls(
            worker_name=data.get("worker_name", ""),
            worker_description=data.get("worker_description", ""),
            phases=[PhaseDefinition.from_dict(p) for p in data.get("phases", [])],
            required_skills=[
                SkillDefinition.from_dict(s) for s in data.get("required_skills", [])
            ],
            tools_needed=data.get("tools_needed", []),
            model_recommendation=data.get("model_recommendation", "sonnet"),
        )


# ============================================================================
# Builder Output Models (Worker Builder Output)
# ============================================================================

@dataclass
class SkillPath:
    """생성된 Skill 경로"""
    name: str
    path: str

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "path": self.path}


@dataclass
class ValidationResults:
    """출력 검증 결과"""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "errors": self.errors,
            "warnings": self.warnings,
        }


@dataclass
class BuilderOutput:
    """Worker Builder 출력 - 생성된 아티팩트"""
    worker_agent_path: str
    skills_created: List[SkillPath] = field(default_factory=list)
    validation_results: Optional[ValidationResults] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "worker_agent_path": self.worker_agent_path,
            "skills_created": [s.to_dict() for s in self.skills_created],
            "validation_results": (
                self.validation_results.to_dict() if self.validation_results else None
            ),
        }


# ============================================================================
# Result Models
# ============================================================================

@dataclass
class AdvisorResult:
    """Advisor 서브에이전트 실행 결과"""
    success: bool
    analysis: Optional[ProcessAnalysis] = None
    error: Optional[str] = None


@dataclass
class PlannerResult:
    """Planner 서브에이전트 실행 결과"""
    success: bool
    plan: Optional[WorkerPlan] = None
    error: Optional[str] = None


@dataclass
class WorkerBuilderResult:
    """Worker Builder 서브에이전트 실행 결과"""
    success: bool
    output: Optional[BuilderOutput] = None
    error: Optional[str] = None


@dataclass
class BuilderResult:
    """Builder Agent 최종 결과"""
    success: bool
    analysis: Optional[ProcessAnalysis] = None
    plan: Optional[WorkerPlan] = None
    output: Optional[BuilderOutput] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "analysis": self.analysis.to_dict() if self.analysis else None,
            "plan": self.plan.to_dict() if self.plan else None,
            "output": self.output.to_dict() if self.output else None,
            "error": self.error,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
