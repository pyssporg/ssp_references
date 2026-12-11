"""Engine-to-engine agreement.

Two backends that apply the same criteria either produce the same trajectory or
they do not. ``match`` and ``mismatch`` say only that; they make no claim that
either trajectory is correct. Correctness is the reference gate's job.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping

from .criteria import CriteriaOutcome, combine_criteria_outcomes

#: A criteria outcome ``pass`` means the trajectories are equal within
#: tolerance; ``fail`` means they are not. Neither is a correctness verdict.
_AGREEMENT_STATUS = {
    "pass": "match",
    "fail": "mismatch",
    "invalid": "invalid",
    "not_evaluated": "not_evaluated",
}

_CRITERIA_STATUS = {
    "match": "pass",
    "mismatch": "fail",
    "invalid": "invalid",
    "not_evaluated": "not_evaluated",
}


@dataclass(frozen=True)
class AgreementOutcome:
    status: str
    reasons: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "reasons": list(self.reasons),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, object] | None) -> "AgreementOutcome":
        payload = data or {}
        return cls(
            status=str(payload.get("status", "not_evaluated")),
            reasons=tuple(str(reason) for reason in payload.get("reasons", [])),
        )


def agreement_from_criteria(outcome: CriteriaOutcome) -> AgreementOutcome:
    return AgreementOutcome(
        status=_AGREEMENT_STATUS.get(outcome.status, outcome.status),
        reasons=outcome.reasons,
    )


def criteria_from_agreement(outcome: AgreementOutcome) -> CriteriaOutcome:
    return CriteriaOutcome(
        status=_CRITERIA_STATUS.get(outcome.status, outcome.status),
        reasons=outcome.reasons,
    )


def combine_agreement_outcomes(
    outcomes: Iterable[AgreementOutcome],
) -> AgreementOutcome:
    return agreement_from_criteria(
        combine_criteria_outcomes(criteria_from_agreement(item) for item in outcomes)
    )
