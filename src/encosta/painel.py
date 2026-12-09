"""Gera o site estático: mapa, lista de áreas por nível e boatos checados."""

from __future__ import annotations

import json
from datetime import datetime
from html import escape
from pathlib import Path

from .areas import Area
from .boatos import VEREDITOS, Boato
from .risco import ORIENTACOES, Avaliacao


def montar(
    areas: list[Area], avaliacoes: dict[str, Avaliacao], boatos: list[Boato], agora: datetime, destino: Path
) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    dados = [
        {
            "id": a.id,
            "nome": a.nome,
            "cidade": a.cidade,
            "lat": a.lat,
            "lon": a.lon,
            "nivel": avaliacoes[a.id].nivel.rotulo,
            "cor": avaliacoes[a.id].nivel.cor,
            "valor": int(avaliacoes[a.id].nivel),
            "acumulado_72h": avaliacoes[a.id].acumulado_72h,
            "previsto_24h": avaliacoes[a.id].previsto_24h,
            "motivo": avaliacoes[a.id].motivo,
            "geometria": a.geometria,
        }
        for a in areas
    ]
    dados.sort(key=lambda d: (-d["valor"], d["cidade"], d["nome"]))
    (destino / "dados.json").write_text(
        json.dumps({"atualizado": agora.isoformat(), "areas": dados}, ensure_ascii=False), encoding="utf-8"
    )

    linhas = "".join(
        f'<li style="border-left:8px solid {d["cor"]}"><strong>{escape(d["nome"])}</strong> · {escape(d["cidade"])}'
        f'<br><span class="nivel">{d["nivel"]}</span> · {escape(d["motivo"])}</li>'
        for d in dados
    )
    pior = max((avaliacoes[a.id].nivel for a in areas), default=None)
    orientacao = ORIENTACOES[pior] if pior is not None else ""
    lista_boatos = "".join(
        f'<li><span class="v {b.veredito}">{VEREDITOS[b.veredito]}</span> <strong>{escape(b.titulo)}</strong>'
        f" ({b.data.strftime('%d/%m/%Y')})<br>{escape(b.explicacao)} "
        f'<a href="{escape(b.fonte)}">Fonte</a></li>'
        for b in boatos[:20]
    )
    html = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Encosta Alerta ABC</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
body{{font-family:system-ui,sans-serif;margin:0;color:#111}} header,main{{max-width:900px;margin:0 auto;padding:12px 16px}}
h1{{margin:8px 0 0}} #mapa{{height:420px;border-radius:10px}} ul{{list-style:none;padding:0}}
li{{padding:10px 12px;margin:8px 0;background:#f6f7f8;border-radius:8px}} .nivel{{font-weight:700}}
.orientacao{{background:#fff4d6;padding:12px;border-radius:8px;font-weight:600}}
.v{{font-weight:800;padding:2px 6px;border-radius:4px;color:#fff}} .falso,.enganoso,.antigo{{background:#b71c1c}}
.verdadeiro{{background:#2e7d32}} footer{{font-size:.85rem;color:#444;padding:16px;text-align:center}}
</style></head><body>
<header><h1>Encosta Alerta ABC</h1>
<p>Atualizado em {agora.strftime("%d/%m/%Y às %H:%M")}. Não substitui os alertas oficiais: cadastre seu CEP enviando SMS
para 40199. Emergência: Defesa Civil 199, Bombeiros 193.</p></header>
<main>
<p class="orientacao">{escape(orientacao)}</p>
<div id="mapa" role="img" aria-label="Mapa das áreas monitoradas coloridas pelo nível de risco"></div>
<h2>Áreas monitoradas</h2><ul>{linhas}</ul>
<h2>Boatos checados</h2><ul>{lista_boatos or "<li>Nenhum boato registrado.</li>"}</ul>
</main>
<footer>Chuva: Open-Meteo. Limiares iniciais: Mendes et al. (2020), USP. Código aberto.</footer>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
fetch("dados.json").then(r=>r.json()).then(d=>{{
 const m=L.map("mapa");L.tileLayer("https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png",{{attribution:"© OpenStreetMap"}}).addTo(m);
 const g=L.featureGroup();
 d.areas.forEach(a=>{{const opt={{color:a.cor,fillColor:a.cor,fillOpacity:.45,weight:2}};
  const camada=a.geometria&&a.geometria.type!=="Point"?L.geoJSON(a.geometria,{{style:opt}}):L.circleMarker([a.lat,a.lon],{{...opt,radius:12}});
  camada.bindPopup(`<b>${{a.nome}}</b><br>${{a.nivel}}<br>${{a.motivo}}`).addTo(g);}});
 g.addTo(m);m.fitBounds(g.getBounds().pad(0.2));}});
</script></body></html>"""
    (destino / "index.html").write_text(html, encoding="utf-8")
