from datetime import datetime, timedelta

import httpx
import pytest

AGORA = datetime(2026, 12, 9, 15, 0)


def resposta_open_meteo(chuva_por_hora: list[float], inicio: datetime = AGORA - timedelta(hours=72)) -> dict:
    return {
        "hourly": {
            "time": [
                (inicio + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(len(chuva_por_hora))
            ],
            "precipitation": chuva_por_hora,
        }
    }


@pytest.fixture
def chamadas():
    return []


def cliente_com(series: list[list[float]], chamadas: list | None = None) -> httpx.Client:
    def responder(req: httpx.Request) -> httpx.Response:
        if chamadas is not None:
            chamadas.append(req)
        if "telegram" in req.url.host:
            return httpx.Response(200, json={"ok": True})
        corpo = [resposta_open_meteo(s) for s in series]
        return httpx.Response(200, json=corpo if len(corpo) > 1 else corpo[0])

    return httpx.Client(transport=httpx.MockTransport(responder))
