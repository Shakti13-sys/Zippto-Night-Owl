"""Response models mirroring frontend/lib/types.ts. Unknown fields are rejected."""
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")
Num = float | None
Fmt = Literal["number", "currency", "percent", "decimal"]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Meta(Model):
    source: Literal["api"] = "api"
    validated: bool
    generatedAt: str


class Envelope(Model, Generic[T]):
    data: T
    meta: Meta


class Kpi(Model):
    id: str
    label: str
    value: Num
    format: Fmt
    changePct: Num
    changeLabel: str
    sparkline: list[float]
    description: str


class CityMetric(Model):
    city: str
    orders: int
    nightOrders: int
    netGmv: float
    aov: Num
    cmPerOrder: Num
    totalCm: Num
    nightShare: Num
    onTimePct: Num
    refundRate: Num


class WeeklyPoint(Model):
    week: str
    nightOrders: int
    dayOrders: int
    nightCmPerOrder: Num
    dayCmPerOrder: Num


class HourlyPoint(Model):
    hour: int
    label: str
    orders: int
    isNight: bool
    cmPerOrder: Num


class Verdict(Model):
    headline: str
    summary: str
    recommendation: Literal["expand", "continue", "pause", "stop"]


class Stage(Model):
    id: str
    label: str
    criterion: str
    status: Literal["complete", "pending", "failed"]


class Split(Model):
    segment: Literal["Night", "Day"]
    orders: int


class Overview(Model):
    kpis: list[Kpi]
    weekly: list[WeeklyPoint]
    hourly: list[HourlyPoint]
    cities: list[CityMetric]
    split: list[Split]
    verdict: Verdict | None
    validationStages: list[Stage]
    cmBasis: Literal["Night", "Day"]


class Issue(Model):
    id: str
    issue: str
    category: Literal["duplicates", "city", "timestamp", "refund", "test", "missing"]
    rowsAffected: int
    method: str
    before: int
    after: int


class Variant(Model):
    raw: str
    canonical: str
    rows: int


class Correction(Model):
    field: str
    sourceTz: str
    targetTz: str
    rows: int


class Check(Model):
    check: str
    status: Literal["pass", "fail", "pending"]


class DataQuality(Model):
    rawRows: int
    cleanRows: int
    issues: list[Issue]
    cityVariants: list[Variant]
    timestampCorrections: list[Correction]
    validationStatus: list[Check]
    methodology: list[str]


class Segment(Model):
    segment: Literal["Night", "Day"]
    orderShare: float
    orders: int
    gmv: float
    netGmv: float
    aov: float
    onTimePct: float
    refundRate: float


class NightVsDay(Model):
    segments: list[Segment]
    cities: list[CityMetric]
    hourly: list[HourlyPoint]
    weekly: list[WeeklyPoint]


class Step(Model):
    label: str
    value: float
    type: Literal["total", "increase", "decrease", "subtotal"]


class Pair(Model):
    night: Num
    day: Num


class Cost(Model):
    component: str
    night: Num
    day: Num


class Heat(Model):
    city: str
    hour: int
    cmPerOrder: Num
    orders: int


class StoreNights(Model):
    total: int
    totalCost: float
    allocatedCost: float
    unallocatedCost: float
    coveringCost: int
    coveringCostRefundAdjusted: int


class UnitEconomics(Model):
    waterfall: list[Step]
    cmPerOrder: Pair
    totalCm: Pair
    refundAdjustedCmPerOrder: Pair
    zeroOrderStoreNights: int
    zeroOrderStoreNightCost: float
    storeNights: StoreNights
    costComposition: list[Cost]
    cities: list[CityMetric]
    hourly: list[HourlyPoint]
    heatmap: list[Heat]


class Arm(Model):
    arm: Literal["free_delivery", "control"]
    label: str
    assignedUsers: int
    conversionRate: float
    ordersPerUser: float
    aov: float
    cmPerUser: float


class MetricResult(Model):
    metric: str
    format: Fmt
    role: str
    control: float
    treatment: float
    diff: float
    diffCiLow: float
    diffCiHigh: float
    liftPct: Num
    pValue: Num
    ciLow: Num
    ciHigh: Num
    significant: bool | None


class Balance(Model):
    covariate: str
    control: float
    treatment: float
    format: Fmt
    standardisedDiff: Num


class ArmWeek(Model):
    week: str
    control: float
    treatment: float


class WeekEffect(Model):
    week: str
    control: float
    treatment: float
    diff: float
    diffCiLow: float
    diffCiHigh: float
    liftPct: float
    pValue: float


class Policy(Model):
    policy: str
    nightCm: float
    ciLow: Num
    ciHigh: Num
    lateNightCm: float


class Experiment(Model):
    scope: str
    arms: list[Arm]
    results: list[MetricResult]
    balance: list[Balance]
    weekly: list[ArmWeek]
    weeklyEffects: list[WeekEffect]
    noveltyAssessment: str | None
    economics: str
    policies: list[Policy]
    notes: list[str]


class Named(Model):
    segment: str
    customers: int


class Bucket(Model):
    bucket: str
    customers: int


class Daytime(Model):
    week: str
    nightOnly: int
    nightAndDay: int


class Retained(Model):
    week: str
    retained: float


class Cohort(Model):
    cohort: str
    size: int
    retained: list[float]


class CustomerSegment(Model):
    segment: str
    customers: int
    share: float
    nightOrdersPerCustomer: float
    nightCmPerCustomer: float
    nightCmAfterStorePerCustomer: float
    dayCmPerCustomer: float
    preLaunchOrders: float


class DayChange(Model):
    group: str
    users: int
    preDayOrdersPerWeek: float
    postDayOrdersPerWeek: float


class Contribution(Model):
    negativeAfterStorePct: float
    negativeBeforeStorePct: float
    topDecileSharePct: float
    medianNightCm: float


class Customers(Model):
    uniqueNightCustomers: int
    nightRepeatRate: Num
    ordersPerNightCustomer: Num
    daytimeOrderingShare: Num
    repeatSplit: list[Named]
    frequency: list[Bucket]
    daytimeBehaviour: list[Daytime]
    cohortRetention: list[Retained]
    cohorts: list[Cohort]
    segments: list[CustomerSegment]
    dayBehaviourChange: list[DayChange]
    contribution: Contribution | None
    limitations: list[str]


class Point(Model):
    label: str
    value: float


class Chart(Model):
    type: Literal["bar", "line"]
    data: list[Point]


class Question(Model):
    id: int
    answer: str | None
    interpretation: str | None
    caveats: str | None
    sql: str | None
    resultColumns: list[str]
    resultRows: list[list[str | int | float]]
    chart: Chart | None


class ForecastPoint(Model):
    week: str
    actual: Num
    forecast: Num
    lower: Num
    upper: Num


class CityForecast(Model):
    city: str
    history: float
    forecast: float


class Evaluation(Model):
    metric: str
    value: Num


class ModelScore(Model):
    model: str
    weeklyMae: float
    weeklyRmse: float
    weeklyMape: float
    coveragePct: float
    selected: bool


class Scenario(Model):
    scenario: str
    orders: float
    lower: float
    upper: float
    nightCm: float


class WeekValue(Model):
    week: str
    delivered: float
    placed: float


class Forecast(Model):
    scope: str
    series: list[ForecastPoint]
    cities: list[CityForecast]
    methodology: str | None
    evaluation: list[Evaluation]
    models: list[ModelScore]
    scenarios: list[Scenario]
    placed: list[WeekValue]


class Evidence(Model):
    title: str
    detail: str


class Memo(Model):
    decision: str | None
    evidence: list[Evidence] | None
    financialImplications: str | None
    cityImplications: str | None
    risks: list[str] | None
    recommendedAction: str | None
    nextSteps: list[str]
    preparedBy: str | None
    date: str | None


class Assistance(Model):
    area: str
    description: str


class Verified(Model):
    output: str
    method: str


class Mistake(Model):
    description: str
    identification: str
    correction: str


class AiJudgment(Model):
    assistance: list[Assistance]
    verifiedOutputs: list[Verified]
    correctnessChecks: list[str]
    documentedMistake: Mistake | None
    otherMistakes: list[Mistake]
    humanReview: list[str]
    limitations: list[str]


class AskFilters(Model):
    city: str = "all"
    week: str = "all"
    hourBand: str = "all"
    group: str = "all"
    dateRange: dict[str, str] | None = None


class AskRequest(Model):
    question: str
    filters: AskFilters = AskFilters()


class AskResponse(Model):
    answer: str
    sql: str | None
    sources: list[str]
    chart: Chart | None
