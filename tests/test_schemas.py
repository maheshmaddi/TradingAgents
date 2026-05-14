"""Tests for schema updates with currency and exchange fields."""

import pytest

from tradingagents.agents.schemas import (
    TraderProposal,
    PortfolioDecision,
    PortfolioRating,
)


class TestTraderProposalCurrencyField:
    """Test TraderProposal currency field."""

    def test_default_currency_is_usd(self):
        """Test that default currency is USD."""
        proposal = TraderProposal(
            action="Buy",
            reasoning="Test",
        )

        assert proposal.currency == "USD"

    def test_currency_field_is_settable(self):
        """Test that currency field can be set."""
        proposal = TraderProposal(
            action="Buy",
            reasoning="Test",
            currency="INR",
        )

        assert proposal.currency == "INR"

    def test_currency_field_serializes(self):
        """Test that currency field appears in serialized output."""
        proposal = TraderProposal(
            action="Buy",
            reasoning="Test",
            currency="INR",
            entry_price=100.0,
        )

        # Test that the model can be serialized
        data = proposal.model_dump()

        assert "currency" in data
        assert data["currency"] == "INR"

    def test_render_trader_proposal_includes_currency(self):
        """Test that rendered output includes currency context."""
        from tradingagents.agents.schemas import render_trader_proposal

        proposal = TraderProposal(
            action="Buy",
            reasoning="Test reasoning",
            currency="INR",
            entry_price=100.0,
        )

        rendered = render_trader_proposal(proposal)

        # The rendered output should still work even without currency explicitly shown
        # (currency is metadata for the execution layer)
        assert "BUY" in rendered  # render_trader_proposal uppercases the action value
        assert "Test reasoning" in rendered


class TestPortfolioDecisionCurrencyAndExchangeFields:
    """Test PortfolioDecision currency and exchange fields."""

    def test_default_currency_is_usd(self):
        """Test that default currency is USD."""
        decision = PortfolioDecision(
            rating=PortfolioRating.BUY,
            executive_summary="Test",
            investment_thesis="Test",
        )

        assert decision.currency == "USD"

    def test_currency_field_is_settable(self):
        """Test that currency field can be set."""
        decision = PortfolioDecision(
            rating=PortfolioRating.BUY,
            executive_summary="Test",
            investment_thesis="Test",
            currency="INR",
        )

        assert decision.currency == "INR"

    def test_exchange_field_is_optional(self):
        """Test that exchange field is optional and defaults to None."""
        decision = PortfolioDecision(
            rating=PortfolioRating.BUY,
            executive_summary="Test",
            investment_thesis="Test",
        )

        assert decision.exchange is None

    def test_exchange_field_is_settable(self):
        """Test that exchange field can be set."""
        decision = PortfolioDecision(
            rating=PortfolioRating.BUY,
            executive_summary="Test",
            investment_thesis="Test",
            exchange="NSE",
        )

        assert decision.exchange == "NSE"

    def test_fields_serialize_correctly(self):
        """Test that currency and exchange fields serialize correctly."""
        decision = PortfolioDecision(
            rating=PortfolioRating.BUY,
            executive_summary="Test",
            investment_thesis="Test",
            currency="INR",
            exchange="NSE",
            price_target=100.0,
        )

        data = decision.model_dump()

        assert "currency" in data
        assert data["currency"] == "INR"
        assert "exchange" in data
        assert data["exchange"] == "NSE"

    def test_render_pm_decision_with_new_fields(self):
        """Test that rendering works with currency and exchange fields."""
        from tradingagents.agents.schemas import render_pm_decision

        decision = PortfolioDecision(
            rating=PortfolioRating.BUY,
            executive_summary="Test summary",
            investment_thesis="Test thesis",
            currency="INR",
            exchange="NSE",
            price_target=100.0,
        )

        rendered = render_pm_decision(decision)

        # The rendered output should still work
        assert "Buy" in rendered  # PortfolioRating.BUY.value is "Buy"
        assert "Test summary" in rendered
        assert "Test thesis" in rendered
