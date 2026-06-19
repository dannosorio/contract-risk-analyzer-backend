"""Risk catalog and scoring primitives.

This module is the single source of truth for the contract risk taxonomy. The
LLM only classifies clauses into these categories and severities; the numeric
risk level is computed deterministically from this catalog (see
``risk_scoring_service``).
"""

from dataclasses import dataclass
from enum import StrEnum


class RiskSeverity(StrEnum):
    """Severity assigned by the LLM to an individual risk."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskBand(StrEnum):
    """Aggregated, deterministic risk band for the whole contract."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskCategory(StrEnum):
    """Domain risk categories supported by the analyzer."""

    PAYMENT_TERMS = "payment_terms"
    PENALTIES = "penalties"
    LIABILITY = "liability"
    INDEMNIFICATION = "indemnification"
    TERMINATION = "termination"
    AUTO_RENEWAL = "auto_renewal"
    CONFIDENTIALITY = "confidentiality"
    DATA_PRIVACY = "data_privacy"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    WARRANTY = "warranty"
    LEGAL_COMPLIANCE = "legal_compliance"
    DISPUTE_RESOLUTION = "dispute_resolution"
    GOVERNING_LAW = "governing_law"
    FORCE_MAJEURE = "force_majeure"
    DEADLINES = "deadlines"
    SCOPE_AMBIGUITY = "scope_ambiguity"
    NON_COMPETE = "non_compete"
    OTHER = "other"


# Severity -> normalized weight (0..1).
SEVERITY_WEIGHTS: dict[RiskSeverity, float] = {
    RiskSeverity.LOW: 0.25,
    RiskSeverity.MEDIUM: 0.5,
    RiskSeverity.HIGH: 0.8,
    RiskSeverity.CRITICAL: 1.0,
}


@dataclass(frozen=True)
class RiskCategoryDefinition:
    """Catalog entry describing a risk category."""

    category: RiskCategory
    label_es: str
    weight: float  # relative importance of the category (0..1)
    description: str


# Catalog: relative importance per category drives the deterministic score.
RISK_CATALOG: dict[RiskCategory, RiskCategoryDefinition] = {
    RiskCategory.PAYMENT_TERMS: RiskCategoryDefinition(
        RiskCategory.PAYMENT_TERMS,
        "Condiciones de pago",
        0.8,
        "Plazos, montos, intereses y condiciones económicas de pago.",
    ),
    RiskCategory.PENALTIES: RiskCategoryDefinition(
        RiskCategory.PENALTIES,
        "Penalizaciones",
        0.9,
        "Multas, penas convencionales y sanciones por incumplimiento.",
    ),
    RiskCategory.LIABILITY: RiskCategoryDefinition(
        RiskCategory.LIABILITY,
        "Responsabilidad",
        1.0,
        "Límites o exclusiones de responsabilidad y asignación de riesgos.",
    ),
    RiskCategory.INDEMNIFICATION: RiskCategoryDefinition(
        RiskCategory.INDEMNIFICATION,
        "Indemnización",
        0.95,
        "Obligaciones de indemnizar y mantener indemne a la contraparte.",
    ),
    RiskCategory.TERMINATION: RiskCategoryDefinition(
        RiskCategory.TERMINATION,
        "Terminación",
        0.85,
        "Causales, efectos y consecuencias de la terminación del contrato.",
    ),
    RiskCategory.AUTO_RENEWAL: RiskCategoryDefinition(
        RiskCategory.AUTO_RENEWAL,
        "Renovación automática",
        0.6,
        "Renovaciones tácitas o automáticas y plazos de aviso.",
    ),
    RiskCategory.CONFIDENTIALITY: RiskCategoryDefinition(
        RiskCategory.CONFIDENTIALITY,
        "Confidencialidad",
        0.7,
        "Obligaciones de confidencialidad y tratamiento de información.",
    ),
    RiskCategory.DATA_PRIVACY: RiskCategoryDefinition(
        RiskCategory.DATA_PRIVACY,
        "Privacidad de datos",
        0.85,
        "Protección de datos personales y cumplimiento normativo asociado.",
    ),
    RiskCategory.INTELLECTUAL_PROPERTY: RiskCategoryDefinition(
        RiskCategory.INTELLECTUAL_PROPERTY,
        "Propiedad intelectual",
        0.8,
        "Titularidad, licencias y cesión de derechos de propiedad intelectual.",
    ),
    RiskCategory.WARRANTY: RiskCategoryDefinition(
        RiskCategory.WARRANTY,
        "Garantías",
        0.7,
        "Garantías otorgadas, exclusiones y alcance de las mismas.",
    ),
    RiskCategory.LEGAL_COMPLIANCE: RiskCategoryDefinition(
        RiskCategory.LEGAL_COMPLIANCE,
        "Cumplimiento legal",
        0.9,
        "Cumplimiento de leyes, regulaciones y licencias aplicables.",
    ),
    RiskCategory.DISPUTE_RESOLUTION: RiskCategoryDefinition(
        RiskCategory.DISPUTE_RESOLUTION,
        "Resolución de disputas",
        0.65,
        "Arbitraje, jurisdicción y mecanismos de resolución de conflictos.",
    ),
    RiskCategory.GOVERNING_LAW: RiskCategoryDefinition(
        RiskCategory.GOVERNING_LAW,
        "Ley aplicable",
        0.55,
        "Legislación que rige el contrato y su interpretación.",
    ),
    RiskCategory.FORCE_MAJEURE: RiskCategoryDefinition(
        RiskCategory.FORCE_MAJEURE,
        "Fuerza mayor",
        0.6,
        "Eventos de fuerza mayor y sus efectos sobre las obligaciones.",
    ),
    RiskCategory.DEADLINES: RiskCategoryDefinition(
        RiskCategory.DEADLINES,
        "Plazos",
        0.7,
        "Plazos de entrega, hitos y consecuencias por retrasos.",
    ),
    RiskCategory.SCOPE_AMBIGUITY: RiskCategoryDefinition(
        RiskCategory.SCOPE_AMBIGUITY,
        "Ambigüedad de alcance",
        0.75,
        "Definiciones imprecisas del alcance que generan interpretación abierta.",
    ),
    RiskCategory.NON_COMPETE: RiskCategoryDefinition(
        RiskCategory.NON_COMPETE,
        "No competencia",
        0.7,
        "Restricciones de no competencia y no captación.",
    ),
    RiskCategory.OTHER: RiskCategoryDefinition(
        RiskCategory.OTHER,
        "Otros",
        0.5,
        "Riesgos que no encajan en las categorías anteriores.",
    ),
}


def category_weight(category: RiskCategory) -> float:
    """Return the relative weight of a risk category."""
    return RISK_CATALOG[category].weight


def severity_weight(severity: RiskSeverity) -> float:
    """Return the normalized weight of a severity level."""
    return SEVERITY_WEIGHTS[severity]
