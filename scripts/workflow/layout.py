from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from utils.config import REPO_ROOT


def sanitize_label(label: str) -> str:
    sanitized = []
    for character in label:
        sanitized.append(character if character.isalnum() or character in {"-", "_"} else "_")
    return "".join(sanitized).strip("_")


def comparison_run_name(run_a_label: str, run_b_label: str) -> str:
    return f"{sanitize_label(run_a_label)}_vs_{sanitize_label(run_b_label)}"


@dataclass(frozen=True)
class ArtifactLayout:
    model_name: str
    case_name: str
    ssp_root: Path
    analysis_root: Path | None = None
    artifacts_root: Path | None = None

    @classmethod
    def for_case(
        cls,
        model_name: str,
        case_name: str,
        *,
        artifacts_root: Path,
        build_name: str | None = None,
        analysis_name: str | None = None,
    ) -> "ArtifactLayout":
        # Path rule shared by the registry and the read-only status view: a
        # model build or analysis case is rooted at <analysis>/<build>, while a
        # plain case is rooted at its own directory. The directory need not
        # exist yet.
        if build_name is not None or analysis_name is not None:
            effective_build = build_name or "model"
            effective_analysis = analysis_name or case_name
            return cls(
                model_name=model_name,
                case_name=effective_analysis,
                ssp_root=(
                    artifacts_root
                    / "models"
                    / model_name
                    / effective_analysis
                    / effective_build
                ),
                analysis_root=artifacts_root / "analyses" / model_name / effective_analysis,
                artifacts_root=artifacts_root,
            )
        return cls(
            model_name=model_name,
            case_name=case_name,
            ssp_root=artifacts_root / "models" / model_name / case_name,
            artifacts_root=artifacts_root,
        )

    @classmethod
    def from_ssp_root(cls, ssp_root: Path) -> "ArtifactLayout":
        resolved_root = ssp_root.resolve()
        if not resolved_root.exists():
            raise FileNotFoundError(f"SSP root not found: {resolved_root}")
        return cls(
            model_name=resolved_root.parent.name,
            case_name=resolved_root.name,
            ssp_root=resolved_root,
        )

    @classmethod
    def from_model_root(
        cls,
        model_name: str,
        case_name: str,
        ssp_root: Path,
        analysis_root: Path | None = None,
    ) -> "ArtifactLayout":
        resolved_root = ssp_root.resolve()
        if not resolved_root.exists():
            raise FileNotFoundError(f"SSP root not found: {resolved_root}")
        return cls(
            model_name=model_name,
            case_name=case_name,
            ssp_root=resolved_root,
            analysis_root=analysis_root.resolve() if analysis_root is not None else None,
        )

    @property
    def artifact_root(self) -> Path:
        if self.artifacts_root is not None:
            return self.artifacts_root
        return REPO_ROOT / "artifacts"

    @property
    def simulation_case_root(self) -> Path:
        return (
            self.artifact_root
            / "simulation"
            / sanitize_label(self.model_name)
            / sanitize_label(self.case_name)
        )

    @property
    def comparison_case_root(self) -> Path:
        return (
            self.artifact_root
            / "comparisons"
            / sanitize_label(self.model_name)
            / sanitize_label(self.case_name)
        )

    @property
    def setup_manifest_path(self) -> Path:
        return self.simulation_case_root / "setup.json"

    @property
    def system_structure_path(self) -> Path:
        return self.ssp_root / "SystemStructure.ssd"

    @property
    def resources_dir(self) -> Path:
        return self.ssp_root / "resources"

    @property
    def analysis_descriptor_path(self) -> Path | None:
        if self.analysis_root is None:
            return None
        return self.analysis_root / "analysis.json"

    def simulation_run_dir(self, backend: str) -> Path:
        return self.simulation_case_root / sanitize_label(backend)

    def simulation_manifest_path(self, backend: str) -> Path:
        return self.simulation_run_dir(backend) / "simulation.json"

    def simulation_result_path(self, backend: str) -> Path:
        return self.simulation_run_dir(backend) / "result.csv"

    def simulation_config_path(self, backend: str) -> Path:
        return self.simulation_run_dir(backend) / "config.json"

    def simulation_log_path(self, backend: str) -> Path:
        return self.simulation_run_dir(backend) / "simulation.log"

    def simulation_stdout_path(self, backend: str) -> Path:
        return self.simulation_run_dir(backend) / "stdout.log"

    def comparison_run_dir(self, run_a_backend: str, run_b_backend: str) -> Path:
        return self.comparison_case_root / comparison_run_name(run_a_backend, run_b_backend)

    def comparison_manifest_path(self, run_a_backend: str, run_b_backend: str) -> Path:
        return self.comparison_run_dir(run_a_backend, run_b_backend) / "comparison.json"

    def comparison_metrics_path(self, run_a_backend: str, run_b_backend: str) -> Path:
        return self.comparison_run_dir(run_a_backend, run_b_backend) / "metrics.csv"

    def reference_comparison_dir(self, backend: str, reference_label: str) -> Path:
        return (
            self.comparison_case_root
            / "references"
            / comparison_run_name(backend, reference_label)
        )

    def reference_comparison_manifest_path(self, backend: str, reference_label: str) -> Path:
        return self.reference_comparison_dir(backend, reference_label) / "comparison.json"

    def reference_comparison_metrics_path(self, backend: str, reference_label: str) -> Path:
        return self.reference_comparison_dir(backend, reference_label) / "metrics.csv"

    @property
    def reference_comparison_batch_manifest_path(self) -> Path:
        return self.comparison_case_root / "reference_comparisons.json"

    @property
    def comparison_batch_manifest_path(self) -> Path:
        return self.comparison_case_root / "comparisons.json"
