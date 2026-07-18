from __future__ import annotations

import uuid
from decimal import Decimal

import pytest

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, TradeAction
from fintra_backend.db.base import Base
from fintra_backend.db.models import (
    AgentModel,
    BrokerAccountModel,
    ConstitutionModel,
    PortfolioModel,
    SecurityModel,
)
from fintra_backend.db.repositories import (
    EventRepository,
    ExecutionRepository,
    OrderRepository,
    PositionRepository,
    ThesisRepository,
    ThesisVersionRepository,
)
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.portfolio_services import (
    ExecutionService,
    GovernanceService,
    PortfolioService,
)
from fintra_backend.domain.services import DomainRuleViolation, ThesisService
from fintra_backend.domain.types import PositionDirection, PositionStatus


def test_portfolio_service_supports_long_short_monitor_and_exposure_flows() -> None:
    services = _build_portfolio_execution_services()

    long_position = services["portfolio_service"].open_long(
        portfolio_id=services["portfolio_id"],
        thesis=services["thesis"],
        security_id=services["security_id"],
        quantity=Decimal("10"),
        price=Decimal("100"),
    )
    assert long_position.direction is PositionDirection.LONG
    assert long_position.status is PositionStatus.OPEN

    monitored = services["portfolio_service"].monitor_position(position=long_position)
    assert monitored.status is PositionStatus.MONITORING

    short_thesis = services["thesis_service"].create_thesis(services["portfolio_id"])
    short_thesis = services["thesis_service"].transition_status(short_thesis, ThesisStatus.RESEARCHING)
    short_thesis = services["thesis_service"].transition_status(short_thesis, ThesisStatus.UNDER_REVIEW)
    short_position = services["portfolio_service"].open_short(
        portfolio_id=services["portfolio_id"],
        thesis=short_thesis,
        security_id=services["security_id"],
        quantity=Decimal("5"),
        price=Decimal("95"),
    )
    assert short_position.direction is PositionDirection.SHORT

    exposure = services["portfolio_service"].exposure_snapshot(services["portfolio_id"])
    assert exposure["total_positions"] == 2
    assert exposure["short_positions"] == 1


def test_execution_and_governance_services_enforce_authority_and_rejection_flow() -> None:
    services = _build_portfolio_execution_services()
    long_position = services["portfolio_service"].open_long(
        portfolio_id=services["portfolio_id"],
        thesis=services["thesis"],
        security_id=services["security_id"],
        quantity=Decimal("10"),
        price=Decimal("100"),
    )

    with pytest.raises(DomainRuleViolation):
        services["execution_service"].submit_order(
            actor_role="Chairman Agent",
            broker_account_id=services["broker_account_id"],
            position=long_position,
            decision_type=DecisionType.BUY,
            trade_action=TradeAction.BUY,
            quantity=Decimal("10"),
            order_type="market",
        )

    order = services["execution_service"].submit_order(
        actor_role="Portfolio Manager",
        broker_account_id=services["broker_account_id"],
        position=long_position,
        decision_type=DecisionType.BUY,
        trade_action=TradeAction.BUY,
        quantity=Decimal("10"),
        order_type="market",
    )
    assert order.status == "submitted"

    rejected_order = services["execution_service"].reject_order(order=order, position=long_position)
    assert rejected_order.status == "rejected"


def test_monitoring_restrictions_require_critical_conditions() -> None:
    governance = GovernanceService()

    with pytest.raises(DomainRuleViolation):
        governance.ensure_monitoring_action_allowed(
            decision_type=DecisionType.BUY,
            critical_mode=True,
        )

    with pytest.raises(DomainRuleViolation):
        governance.ensure_monitoring_action_allowed(
            decision_type=DecisionType.SELL,
            critical_mode=False,
        )

    governance.ensure_monitoring_action_allowed(
        decision_type=DecisionType.COVER,
        critical_mode=True,
    )


def _build_portfolio_execution_services() -> dict[str, object]:
    session_factory = create_session_factory("sqlite:///:memory:")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    portfolio_id = uuid.uuid4()
    security_id = uuid.uuid4()
    broker_account_id = uuid.uuid4()

    with session_factory() as session:
        session.add_all(
            [
                PortfolioModel(id=portfolio_id, name="Main"),
                ConstitutionModel(id=uuid.uuid4(), version="v1", markdown_content="# Constitution", active=True),
                AgentModel(id=uuid.uuid4(), name="Portfolio Manager"),
                SecurityModel(
                    id=security_id,
                    ticker="FIN",
                    name="Fintra",
                    exchange="TEST",
                    currency="USD",
                    sector=None,
                    industry=None,
                    asset_type="stock",
                ),
                BrokerAccountModel(id=broker_account_id, portfolio_id=portfolio_id, name="Paper"),
            ]
        )
        session.commit()

    thesis_repository = ThesisRepository(session_factory)
    thesis_service = ThesisService(thesis_repository, ThesisVersionRepository(session_factory))
    event_publisher = EventPublisher(EventRepository(session_factory))
    portfolio_service = PortfolioService(
        position_repository=PositionRepository(session_factory),
        thesis_repository=thesis_repository,
        thesis_service=thesis_service,
        event_publisher=event_publisher,
    )
    execution_service = ExecutionService(
        governance_service=GovernanceService(),
        order_repository=OrderRepository(session_factory),
        execution_repository=ExecutionRepository(session_factory),
        event_publisher=event_publisher,
    )
    thesis = thesis_service.create_thesis(portfolio_id)
    thesis = thesis_service.transition_status(thesis, ThesisStatus.RESEARCHING)
    thesis = thesis_service.transition_status(thesis, ThesisStatus.UNDER_REVIEW)

    return {
        "portfolio_id": portfolio_id,
        "security_id": security_id,
        "broker_account_id": broker_account_id,
        "thesis": thesis,
        "thesis_service": thesis_service,
        "portfolio_service": portfolio_service,
        "execution_service": execution_service,
    }
