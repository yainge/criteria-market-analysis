"""Configuration and criteria definitions for market evaluation."""

from dataclasses import dataclass
from typing import List, Dict, Optional, Literal


CountryId = Literal["Greece", "Finland", "Bulgaria", "Portugal"]


@dataclass
class SubCriterion:
    """Definition of a single evaluation sub-criterion."""

    id: str  # e.g. "marketPriceVolatility"
    name: str  # e.g. "Market price volatility"
    short_label: str  # For backwards compatibility
    weight_percent: float  # e.g. 26 for 26%
    parent_criterion_id: str  # e.g. "marketOpportunityAndDynamics"
    direction: str  # "higher_is_better" or "lower_is_better"
    default_unit: str


@dataclass
class SubCriterionScore:
    """Per country, per sub criterion values from Appendix tables."""

    value: float | str  # raw "Value" column, allow string for textual values
    normalized: Optional[float]  # "Normalized Value" column
    score: Optional[float]  # "Score" column


@dataclass
class Category:
    """A category grouping multiple criteria."""

    id: str
    name: str
    weight_percent: float
    criteria: List['Criterion']


@dataclass
class Criterion:
    """A criterion containing one or more sub-criteria."""

    id: str
    name: str
    weight_percent: float
    sub_criteria: List[SubCriterion]


# Define the complete criteria structure based on PDF report
CATEGORIES = [
    Category(
        id="marketOpportunityAndDynamics",
        name="Market opportunity and dynamics",
        weight_percent=32,
        criteria=[
            Criterion(
                id="marketPriceVolatility",
                name="Market price volatility",
                weight_percent=26,
                sub_criteria=[
                    SubCriterion(
                        id="marketPriceVolatility",
                        name="Market price volatility",
                        short_label="marketPriceVolatility",
                        weight_percent=26,
                        parent_criterion_id="marketOpportunityAndDynamics",
                        direction="higher_is_better",
                        default_unit="€/MWh std"
                    )
                ]
            ),
            Criterion(
                id="marketSize",
                name="Market size",
                weight_percent=12,
                sub_criteria=[
                    SubCriterion(
                        id="marketSize",
                        name="Market size",
                        short_label="marketSize",
                        weight_percent=12,
                        parent_criterion_id="marketOpportunityAndDynamics",
                        direction="higher_is_better",
                        default_unit="TWh"
                    )
                ]
            ),
            Criterion(
                id="revenueStackingUplift",
                name="Revenue stacking uplift",
                weight_percent=24,
                sub_criteria=[
                    SubCriterion(
                        id="revenueStackingUplift",
                        name="Revenue stacking uplift",
                        short_label="revenueStackingUplift",
                        weight_percent=24,
                        parent_criterion_id="marketOpportunityAndDynamics",
                        direction="higher_is_better",
                        default_unit="ratio"
                    )
                ]
            ),
            Criterion(
                id="marketTrendsAndForecasts",
                name="Market trends and forecasts",
                weight_percent=22,
                sub_criteria=[
                    SubCriterion(
                        id="marketTrendsAndForecasts",
                        name="Market trends and forecasts",
                        short_label="marketTrendsAndForecasts",
                        weight_percent=22,
                        parent_criterion_id="marketOpportunityAndDynamics",
                        direction="higher_is_better",
                        default_unit="GW"
                    )
                ]
            ),
            Criterion(
                id="flexibilityNeeds",
                name="Flexibility needs",
                weight_percent=16,
                sub_criteria=[
                    SubCriterion(
                        id="flexibilityNeeds",
                        name="Flexibility needs",
                        short_label="flexibilityNeeds",
                        weight_percent=16,
                        parent_criterion_id="marketOpportunityAndDynamics",
                        direction="higher_is_better",
                        default_unit="GW"
                    )
                ]
            ),
        ]
    ),
    Category(
        id="regulatoryAndPolicyEnvironment",
        name="Regulatory and policy environment",
        weight_percent=13,
        criteria=[
            Criterion(
                id="multiMarketAccessibility",
                name="Multi-market accessibility",
                weight_percent=40,
                sub_criteria=[
                    SubCriterion(
                        id="multiMarketAccessibility",
                        name="Multi-market accessibility",
                        short_label="multiMarketAccessibility",
                        weight_percent=40,
                        parent_criterion_id="regulatoryAndPolicyEnvironment",
                        direction="higher_is_better",
                        default_unit="score"
                    )
                ]
            ),
            Criterion(
                id="regulationSchemes",
                name="Regulation schemes",
                weight_percent=35,
                sub_criteria=[
                    SubCriterion(
                        id="regulationSchemes",
                        name="Regulation schemes",
                        short_label="regulationSchemes",
                        weight_percent=35,
                        parent_criterion_id="regulatoryAndPolicyEnvironment",
                        direction="higher_is_better",
                        default_unit="score"
                    )
                ]
            ),
            Criterion(
                id="regulatoryStability",
                name="Regulatory stability",
                weight_percent=25,
                sub_criteria=[
                    SubCriterion(
                        id="regulatoryStability",
                        name="Regulatory stability",
                        short_label="regulatoryStability",
                        weight_percent=25,
                        parent_criterion_id="regulatoryAndPolicyEnvironment",
                        direction="higher_is_better",
                        default_unit="score"
                    )
                ]
            ),
        ]
    ),
    Category(
        id="gridAccessAndInfrastructure",
        name="Grid access and infrastructure",
        weight_percent=16,
        criteria=[
            Criterion(
                id="gridConnectionLeadTime",
                name="Grid connection lead time",
                weight_percent=12,
                sub_criteria=[
                    SubCriterion(
                        id="gridConnectionLeadTime",
                        name="Grid connection lead time",
                        short_label="gridConnectionLeadTime",
                        weight_percent=12,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="lower_is_better",
                        default_unit="months"
                    )
                ]
            ),
            Criterion(
                id="gridReliabilitySaidi",
                name="Grid reliability – SAIDI",
                weight_percent=8,
                sub_criteria=[
                    SubCriterion(
                        id="gridReliabilitySaidi",
                        name="Grid reliability – SAIDI",
                        short_label="gridReliabilitySaidi",
                        weight_percent=8,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="lower_is_better",
                        default_unit="min/customer"
                    )
                ]
            ),
            Criterion(
                id="gridReliabilitySaifi",
                name="Grid reliability – SAIFI",
                weight_percent=8,
                sub_criteria=[
                    SubCriterion(
                        id="gridReliabilitySaifi",
                        name="Grid reliability – SAIFI",
                        short_label="gridReliabilitySaifi",
                        weight_percent=8,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="lower_is_better",
                        default_unit="interruptions/year"
                    )
                ]
            ),
            Criterion(
                id="gridStability",
                name="Grid stability",
                weight_percent=10,
                sub_criteria=[
                    SubCriterion(
                        id="gridStability",
                        name="Grid stability",
                        short_label="gridStability",
                        weight_percent=10,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="lower_is_better",
                        default_unit="MWh"
                    )
                ]
            ),
            Criterion(
                id="gridCongestionAffected",
                name="Grid congestion – Affected periods",
                weight_percent=9,
                sub_criteria=[
                    SubCriterion(
                        id="gridCongestionAffected",
                        name="Grid congestion – Affected periods",
                        short_label="gridCongestionAffected",
                        weight_percent=9,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="lower_is_better",
                        default_unit="%"
                    )
                ]
            ),
            Criterion(
                id="gridCongestionRedispatch",
                name="Grid congestion – Redispatch costs",
                weight_percent=9,
                sub_criteria=[
                    SubCriterion(
                        id="gridCongestionRedispatch",
                        name="Grid congestion – Redispatch costs",
                        short_label="gridCongestionRedispatch",
                        weight_percent=9,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="lower_is_better",
                        default_unit="€"
                    )
                ]
            ),
            Criterion(
                id="renewablePenetrationSolar",
                name="Renewable penetration – Solar",
                weight_percent=11,
                sub_criteria=[
                    SubCriterion(
                        id="renewablePenetrationSolar",
                        name="Renewable penetration – Solar",
                        short_label="renewablePenetrationSolar",
                        weight_percent=11,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="higher_is_better",
                        default_unit="%"
                    )
                ]
            ),
            Criterion(
                id="renewablePenetrationWind",
                name="Renewable penetration – Wind",
                weight_percent=11,
                sub_criteria=[
                    SubCriterion(
                        id="renewablePenetrationWind",
                        name="Renewable penetration – Wind",
                        short_label="renewablePenetrationWind",
                        weight_percent=11,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="higher_is_better",
                        default_unit="%"
                    )
                ]
            ),
            Criterion(
                id="renewablePenetrationCombined",
                name="Renewable penetration – Solar, wind and other renewables",
                weight_percent=22,
                sub_criteria=[
                    SubCriterion(
                        id="renewablePenetrationCombined",
                        name="Renewable penetration – Solar, wind and other renewables",
                        short_label="renewablePenetrationCombined",
                        weight_percent=22,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="higher_is_better",
                        default_unit="%"
                    )
                ]
            ),
            Criterion(
                id="curtailmentRates",
                name="Curtailment rates",
                weight_percent=22,
                sub_criteria=[
                    SubCriterion(
                        id="curtailmentRates",
                        name="Curtailment rates",
                        short_label="curtailmentRates",
                        weight_percent=22,
                        parent_criterion_id="gridAccessAndInfrastructure",
                        direction="higher_is_better",
                        default_unit="%"
                    )
                ]
            ),
        ]
    ),
    Category(
        id="economicAndFinancialEnvironment",
        name="Economic and financial environment",
        weight_percent=13,
        criteria=[
            Criterion(
                id="incentives",
                name="Incentives",
                weight_percent=40,
                sub_criteria=[
                    SubCriterion(
                        id="incentives",
                        name="Incentives",
                        short_label="incentives",
                        weight_percent=40,
                        parent_criterion_id="economicAndFinancialEnvironment",
                        direction="higher_is_better",
                        default_unit="€ or %"
                    )
                ]
            ),
            Criterion(
                id="bessExpenditures",
                name="BESS expenditures",
                weight_percent=10,
                sub_criteria=[
                    SubCriterion(
                        id="bessExpenditures",
                        name="BESS expenditures",
                        short_label="bessExpenditures",
                        weight_percent=10,
                        parent_criterion_id="economicAndFinancialEnvironment",
                        direction="lower_is_better",
                        default_unit="€"
                    )
                ]
            ),
            Criterion(
                id="bessFinancingEnvironment",
                name="BESS financing environment",
                weight_percent=30,
                sub_criteria=[
                    SubCriterion(
                        id="bessFinancingEnvironment",
                        name="BESS financing environment",
                        short_label="bessFinancingEnvironment",
                        weight_percent=30,
                        parent_criterion_id="economicAndFinancialEnvironment",
                        direction="higher_is_better",
                        default_unit="score"
                    )
                ]
            ),
            Criterion(
                id="bankabilityAssessment",
                name="Bankability assessment",
                weight_percent=20,
                sub_criteria=[
                    SubCriterion(
                        id="bankabilityAssessment",
                        name="Bankability assessment",
                        short_label="bankabilityAssessment",
                        weight_percent=20,
                        parent_criterion_id="economicAndFinancialEnvironment",
                        direction="higher_is_better",
                        default_unit="score"
                    )
                ]
            ),
        ]
    ),
    Category(
        id="competitiveAndStrategicLandscape",
        name="Competitive and strategic landscape",
        weight_percent=26,
        criteria=[
            Criterion(
                id="storageCompetition",
                name="Storage competition",
                weight_percent=20,
                sub_criteria=[
                    SubCriterion(
                        id="storageCompetition",
                        name="Storage competition",
                        short_label="storageCompetition",
                        weight_percent=20,
                        parent_criterion_id="competitiveAndStrategicLandscape",
                        direction="lower_is_better",
                        default_unit="GW/GW"
                    )
                ]
            ),
            Criterion(
                id="tradingCompetition",
                name="Trading competition",
                weight_percent=35,
                sub_criteria=[
                    SubCriterion(
                        id="tradingCompetition",
                        name="Trading competition",
                        short_label="tradingCompetition",
                        weight_percent=35,
                        parent_criterion_id="competitiveAndStrategicLandscape",
                        direction="lower_is_better",
                        default_unit="HHI"
                    )
                ]
            ),
            Criterion(
                id="businessEcosystemPartners",
                name="Business ecosystem and partnerships",
                weight_percent=45,
                sub_criteria=[
                    SubCriterion(
                        id="businessEcosystemPartners",
                        name="Business ecosystem and partnerships",
                        short_label="businessEcosystemPartners",
                        weight_percent=45,
                        parent_criterion_id="competitiveAndStrategicLandscape",
                        direction="higher_is_better",
                        default_unit="score"
                    )
                ]
            ),
        ]
    ),
]


def get_all_sub_criteria() -> List[tuple]:
    """
    Get a flat list of all sub-criteria with their metadata.

    Returns:
        List of tuples: (category_name, criterion_name, sub_criterion)
    """
    result = []
    for category in CATEGORIES:
        for criterion in category.criteria:
            for sub_criterion in criterion.sub_criteria:
                result.append((category.name, criterion.name, sub_criterion))
    return result


def get_category_names() -> List[str]:
    """Get list of all category names."""
    return [cat.name for cat in CATEGORIES]


def get_sub_criterion_by_id(sub_id: str) -> Optional[SubCriterion]:
    """Get a sub-criterion by its ID."""
    for category in CATEGORIES:
        for criterion in category.criteria:
            for sc in criterion.sub_criteria:
                if sc.id == sub_id:
                    return sc
    return None


def get_category_by_id(cat_id: str) -> Optional[Category]:
    """Get a category by its ID."""
    for category in CATEGORIES:
        if category.id == cat_id:
            return category
    return None


# Country scores from Appendix tables
COUNTRY_SCORES: Dict[CountryId, Dict[str, SubCriterionScore]] = {
    "Greece": {
        # Market opportunity and dynamics
        "marketPriceVolatility": SubCriterionScore(value=48.3, normalized=0.49, score=13),
        "marketSize": SubCriterionScore(value=57.5, normalized=0, score=0),
        "revenueStackingUplift": SubCriterionScore(value=0.53, normalized=0.59, score=14),
        "marketTrendsAndForecasts": SubCriterionScore(value=4.352, normalized=1, score=22),
        "flexibilityNeeds": SubCriterionScore(value=22.4, normalized=0.68, score=10.88),
        # Regulatory and policy environment
        "multiMarketAccessibility": SubCriterionScore(value=0.82, normalized=None, score=32.80),
        "regulationSchemes": SubCriterionScore(value=1, normalized=None, score=35),
        "regulatoryStability": SubCriterionScore(value=0.5, normalized=None, score=12.50),
        # Grid access and infrastructure
        "gridConnectionLeadTime": SubCriterionScore(value="14 months", normalized=0, score=0),
        "gridReliabilitySaidi": SubCriterionScore(value="132 min/customer", normalized=1, score=8),
        "gridReliabilitySaifi": SubCriterionScore(value="1.7 interruptions/customer", normalized=0.0625, score=0.50),
        "gridStability": SubCriterionScore(value=14671, normalized=1, score=10),
        "gridCongestionAffected": SubCriterionScore(value="High congestion. Not quantified", normalized=0.9, score=8.10),
        "gridCongestionRedispatch": SubCriterionScore(value="Moderate to high costs. Not quantified", normalized=0.7, score=6.30),
        "renewablePenetrationCombined": SubCriterionScore(value="10.90 %", normalized=0.448, score=4.93),
        "renewablePenetrationSolar": SubCriterionScore(value="n/a", normalized=None, score=None),
        "renewablePenetrationWind": SubCriterionScore(value="n/a", normalized=None, score=None),
        "curtailmentRates": SubCriterionScore(value="3.16 %", normalized=1, score=22.00),
        # Economic and financial environment
        "incentives": SubCriterionScore(value="200,000 or 33.3 %", normalized=0.66, score=26.4),
        "bessExpenditures": SubCriterionScore(value=300000, normalized=0.67, score=6.7),
        "bessFinancingEnvironment": SubCriterionScore(value=4, normalized=0.8, score=24),
        "bankabilityAssessment": SubCriterionScore(value=5, normalized=1, score=20),
        # Competitive and strategic landscape
        "storageCompetition": SubCriterionScore(value=0.09868, normalized=0.0430, score=0.86),
        "tradingCompetition": SubCriterionScore(value=0.028, normalized=0.8630, score=30.21),
        "businessEcosystemPartners": SubCriterionScore(value=3.8, normalized=0.1538, score=69.2),
    },
    "Finland": {
        # Market opportunity and dynamics
        "marketPriceVolatility": SubCriterionScore(value=105.2, normalized=1, score=26),
        "marketSize": SubCriterionScore(value=360.3, normalized=0.77, score=9.24),
        "revenueStackingUplift": SubCriterionScore(value=0.599, normalized=0.66, score=16),
        "marketTrendsAndForecasts": SubCriterionScore(value=2, normalized=0.23, score=5.06),
        "flexibilityNeeds": SubCriterionScore(value=22.3, normalized=0.68, score=10.88),
        # Regulatory and policy environment
        "multiMarketAccessibility": SubCriterionScore(value=0.88, normalized=None, score=35.2),
        "regulationSchemes": SubCriterionScore(value=0.5, normalized=None, score=17.5),
        "regulatoryStability": SubCriterionScore(value=1, normalized=None, score=25),
        # Grid access and infrastructure
        "gridConnectionLeadTime": SubCriterionScore(value="2 years", normalized=0.453, score=5.44),
        "gridReliabilitySaidi": SubCriterionScore(value="78 min/customer", normalized=0.574, score=4.60),
        "gridReliabilitySaifi": SubCriterionScore(value="1.41 interruptions/year", normalized=0.002, score=0.02),
        "gridStability": SubCriterionScore(value=2118, normalized=0, score=0),
        "gridCongestionAffected": SubCriterionScore(value="Moderate. Not quantified", normalized=0.4, score=3.60),
        "gridCongestionRedispatch": SubCriterionScore(value="900000 €", normalized=0.7, score=6.30),
        "renewablePenetrationSolar": SubCriterionScore(value="1.4 %", normalized=0, score=0),
        "renewablePenetrationWind": SubCriterionScore(value="23.7 %", normalized=0.814, score=8.96),
        "renewablePenetrationCombined": SubCriterionScore(value="n/a", normalized=None, score=None),
        "curtailmentRates": SubCriterionScore(value="2.1 %", normalized=0.594, score=13.07),
        # Economic and financial environment
        "incentives": SubCriterionScore(value="20 %", normalized=0.4, score=16),
        "bessExpenditures": SubCriterionScore(value=270000, normalized=0.69, score=6.9),
        "bessFinancingEnvironment": SubCriterionScore(value=5, normalized=1, score=30),
        "bankabilityAssessment": SubCriterionScore(value=4, normalized=0.8, score=16),
        # Competitive and strategic landscape
        "storageCompetition": SubCriterionScore(value=2.2189, normalized=1, score=20),
        "tradingCompetition": SubCriterionScore(value=0.0108, normalized=0.9741, score=34.09),
        "businessEcosystemPartners": SubCriterionScore(value=4.2, normalized=0.3077, score=13.85),
    },
    "Bulgaria": {
        # Market opportunity and dynamics
        "marketPriceVolatility": SubCriterionScore(value=72.37, normalized=0.68, score=18),
        "marketSize": SubCriterionScore(value=466.15, normalized=1, score=12),
        "revenueStackingUplift": SubCriterionScore(value=0.65, normalized=0.72, score=17),
        "marketTrendsAndForecasts": SubCriterionScore(value=1.3, normalized=0, score=0),
        "flexibilityNeeds": SubCriterionScore(value=7.5, normalized=0, score=0),
        # Regulatory and policy environment
        "multiMarketAccessibility": SubCriterionScore(value=0.79, normalized=None, score=31.6),
        "regulationSchemes": SubCriterionScore(value=0.25, normalized=None, score=8.75),
        "regulatoryStability": SubCriterionScore(value=0.67, normalized=None, score=16.75),
        # Grid access and infrastructure
        "gridConnectionLeadTime": SubCriterionScore(value="2 - 3 years", normalized=1, score=12),
        "gridReliabilitySaidi": SubCriterionScore(value="5 min/customer", normalized=0, score=0),
        "gridReliabilitySaifi": SubCriterionScore(value="6.2 interruptions/year", normalized=1, score=8),
        "gridStability": SubCriterionScore(value=14671, normalized=1, score=10),
        "gridCongestionAffected": SubCriterionScore(value="Moderate to high. Not quantified", normalized=0.5, score=4.50),
        "gridCongestionRedispatch": SubCriterionScore(value="0 million €", normalized=0, score=0),
        "renewablePenetrationSolar": SubCriterionScore(value="8.7 %", normalized=0.584, score=6.42),
        "renewablePenetrationWind": SubCriterionScore(value="3.9 %", normalized=0, score=0),
        "renewablePenetrationCombined": SubCriterionScore(value="n/a", normalized=None, score=None),
        "curtailmentRates": SubCriterionScore(value="Moderate to high. Not quantified", normalized=0.4, score=8.80),
        # Economic and financial environment
        "incentives": SubCriterionScore(value="50 %", normalized=1, score=40),
        "bessExpenditures": SubCriterionScore(value=500000, normalized=1, score=10),
        "bessFinancingEnvironment": SubCriterionScore(value=3, normalized=0.6, score=18),
        "bankabilityAssessment": SubCriterionScore(value=3, normalized=0.6, score=12),
        # Competitive and strategic landscape
        "storageCompetition": SubCriterionScore(value=0.5117, normalized=0.2294, score=4.59),
        "tradingCompetition": SubCriterionScore(value=0.0068, normalized=1, score=35),
        "businessEcosystemPartners": SubCriterionScore(value=6, normalized=1, score=45),
    },
    "Portugal": {
        # Market opportunity and dynamics
        "marketPriceVolatility": SubCriterionScore(value=33.86, normalized=0.35, score=9.1),
        "marketSize": SubCriterionScore(value=57.5, normalized=0.12, score=1.44),
        "revenueStackingUplift": SubCriterionScore(value=0.9, normalized=1, score=24),
        "marketTrendsAndForecasts": SubCriterionScore(value=1.8, normalized=0.16, score=3.52),
        "flexibilityNeeds": SubCriterionScore(value=29.4, normalized=1, score=16),
        # Regulatory and policy environment
        "multiMarketAccessibility": SubCriterionScore(value=0.82, normalized=None, score=32.8),
        "regulationSchemes": SubCriterionScore(value=0.67, normalized=None, score=23.45),
        "regulatoryStability": SubCriterionScore(value=0.8, normalized=None, score=20),
        # Grid access and infrastructure
        "gridConnectionLeadTime": SubCriterionScore(value="2 - 3 years", normalized=1, score=12),
        "gridReliabilitySaidi": SubCriterionScore(value="63 min/customer", normalized=0.456, score=3.65),
        "gridReliabilitySaifi": SubCriterionScore(value="1.4 interruptions/year", normalized=0, score=0),
        "gridStability": SubCriterionScore(value=14671, normalized=1, score=10),
        "gridCongestionAffected": SubCriterionScore(value="5 %", normalized=0.7, score=6.30),
        "gridCongestionRedispatch": SubCriterionScore(value=">7500 €/MWh", normalized=0.7, score=6.30),
        "renewablePenetrationSolar": SubCriterionScore(value="13.9 %", normalized=1, score=11),
        "renewablePenetrationWind": SubCriterionScore(value="28.2 %", normalized=1, score=11),
        "renewablePenetrationCombined": SubCriterionScore(value="n/a", normalized=None, score=None),
        "curtailmentRates": SubCriterionScore(value="0.545 %", normalized=0, score=0),
        # Economic and financial environment
        "incentives": SubCriterionScore(value="20 %", normalized=0.4, score=16),
        "bessExpenditures": SubCriterionScore(value=0, normalized=0, score=0),
        "bessFinancingEnvironment": SubCriterionScore(value=3, normalized=0.6, score=24),
        "bankabilityAssessment": SubCriterionScore(value=3, normalized=0.6, score=18),
        # Competitive and strategic landscape
        "storageCompetition": SubCriterionScore(value=0.0034, normalized=0, score=0),
        "tradingCompetition": SubCriterionScore(value=0.1615, normalized=0, score=0),
        "businessEcosystemPartners": SubCriterionScore(value=3.4, normalized=0, score=0),
    },
}


def compute_category_score(country: CountryId, category_id: str) -> float:
    """
    Compute the total score for a category for a given country.

    Args:
        country: The country name
        category_id: The category ID

    Returns:
        The sum of all sub-criterion scores within the category
    """
    category = get_category_by_id(category_id)
    if not category:
        return 0.0

    total_score = 0.0
    country_data = COUNTRY_SCORES.get(country, {})

    for criterion in category.criteria:
        for sub_criterion in criterion.sub_criteria:
            score_data = country_data.get(sub_criterion.id)
            if score_data and score_data.score is not None:
                total_score += score_data.score

    return total_score


def compute_total_score(country: CountryId) -> float:
    """
    Compute the overall total score for a country across all categories.

    Args:
        country: The country name

    Returns:
        The sum of all sub-criterion scores
    """
    total_score = 0.0

    for category in CATEGORIES:
        total_score += compute_category_score(country, category.id)

    return total_score


def get_countries() -> List[CountryId]:
    """Get list of all countries with scores."""
    return list(COUNTRY_SCORES.keys())
