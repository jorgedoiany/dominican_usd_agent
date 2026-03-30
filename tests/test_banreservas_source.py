from datetime import UTC, datetime
from decimal import Decimal

from dollar_agent.sources.banreservas import BanreservasRateSource


def test_parse_html_extracts_usd_rates_from_main_container() -> None:
    html = """
    <html>
      <body>
        <div class="tasacambio-container">
          <table>
            <tr>
              <td class="tasacambio-compraUS">59.10</td>
              <td class="tasacambio-ventaUS">61.60</td>
            </tr>
          </table>
        </div>
      </body>
    </html>
    """
    source = BanreservasRateSource()
    retrieval_time = datetime(2026, 3, 30, 18, 30, tzinfo=UTC)

    observation = source._parse_html(html, source.primary_url, retrieval_time)

    assert observation is not None
    assert observation.source_name == "Banreservas"
    assert observation.buy_rate == Decimal("59.10")
    assert observation.sell_rate == Decimal("61.60")
    assert observation.source_url == source.primary_url


def test_parse_html_returns_none_when_selectors_are_missing() -> None:
    html = "<html><body><div>No rates here</div></body></html>"
    source = BanreservasRateSource()

    observation = source._parse_html(html, source.primary_url, datetime(2026, 3, 30, tzinfo=UTC))

    assert observation is None