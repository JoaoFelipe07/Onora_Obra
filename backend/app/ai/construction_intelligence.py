"""Ferramentas de apoio para engenharia civil focadas em cronograma, recursos e relatórios.

As funções abaixo extendem o agente de IA existente com rotinas operacionais voltadas à
análise de obras rodoviárias. Todas foram pensadas para integração rápida ao backend FastAPI
atual sem dependências extras além das já presentes (pandas, numpy, scikit-learn, joblib).

Principais capacidades:
- Análise preditiva de cronogramas e geração de alertas.
- Relatórios automáticos com exportação em texto e CSV (PDF opcional sob demanda).
- Gestão de consumo de materiais e alocação de mão de obra.
- Monitoramento inteligente com base em dados de sensores (estrutura pronta para integrações).
- Aprendizado contínuo alimentado por dados históricos.

Uso básico:
>>> from app.ai.construction_intelligence import analisar_obra
>>> resultado = analisar_obra("dados_obra.json")
>>> print(resultado["resumo"])
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union

try:  # Dependencias ja presentes no projeto, mas validamos por seguranca
    import numpy as np  # type: ignore[import-not-found]
    import pandas as pd  # type: ignore[import-not-found]
    from joblib import dump, load  # type: ignore[import-not-found]
    from sklearn.compose import ColumnTransformer  # type: ignore[import-not-found]
    from sklearn.linear_model import SGDRegressor  # type: ignore[import-not-found]
    from sklearn.pipeline import Pipeline  # type: ignore[import-not-found]
    from sklearn.preprocessing import StandardScaler  # type: ignore[import-not-found]
except ImportError as exc:  # pragma: no cover - falha so ocorre em ambiente nao configurado
    raise ImportError(
        "Dependencias de ciencia de dados nao encontradas. Execute `pip install -r backend/requirements.txt`."
    ) from exc

# Tipos auxiliares
PathLike = Union[str, Path]
AlertCallback = Callable[[str], None]


@dataclass
class ProjetoHistorico:
    """Representa um registro histórico usado para aprendizado contínuo."""

    data: pd.DataFrame
    atraso_real: float
    identificador: Optional[str] = None


class ModeloPrevisaoAtraso:
    """Encapsula um pipeline simples de regressão para prever risco de atraso."""

    def __init__(self) -> None:
        self.pipeline: Pipeline | None = None

    def treinar(self, historicos: Iterable[ProjetoHistorico]) -> None:
        linhas: List[pd.Series] = []
        atrasos: List[float] = []
        for registro in historicos:
            df = registro.data.copy()
            if df.empty:
                continue
            linhas.append(
                pd.Series(
                    {
                        "qtd_tarefas": len(df),
                        "duracao_media_planejada": _safe_mean(
                            (df["planned_end"] - df["planned_start"]).dt.days
                        ),
                        "duracao_media_real": _safe_mean(
                            (df["actual_end"] - df["actual_start"]).dt.days
                        ),
                        "percentual_concluido": df.get("progress", pd.Series(dtype=float)).fillna(0).mean(),
                        "desvio_medio": _safe_mean(
                            _calculate_delay_days(df)
                        ),
                    }
                )
            )
            atrasos.append(registro.atraso_real)

        if not linhas:
            return

        features = pd.DataFrame(linhas)
        atrasos_array = np.array(atrasos)

        pre_processador = ColumnTransformer(
            transformers=[
                ("num", StandardScaler(), features.columns.tolist()),
            ]
        )

        self.pipeline = Pipeline(
            steps=[
                ("preprocessador", pre_processador),
                ("modelo", SGDRegressor(random_state=42, max_iter=1000, tol=1e-3)),
            ]
        )

        self.pipeline.fit(features, atrasos_array)

    def prever(self, df: pd.DataFrame) -> float:
        if self.pipeline is None or df.empty:
            return 0.0

        features = pd.DataFrame(
            [
                {
                    "qtd_tarefas": len(df),
                    "duracao_media_planejada": _safe_mean(
                        (df["planned_end"] - df["planned_start"]).dt.days
                    ),
                    "duracao_media_real": _safe_mean(
                        (df["actual_end"] - df["actual_start"]).dt.days
                    ),
                    "percentual_concluido": df.get("progress", pd.Series(dtype=float)).fillna(0).mean(),
                    "desvio_medio": _safe_mean(_calculate_delay_days(df)),
                }
            ]
        )

        predicao = float(self.pipeline.predict(features)[0])
        return max(predicao, 0.0)

    def salvar(self, caminho: PathLike) -> None:
        if self.pipeline is None:
            return
        dump(self.pipeline, caminho)

    def carregar(self, caminho: PathLike) -> None:
        arquivo = Path(caminho)
        if arquivo.exists():
            self.pipeline = load(arquivo)


# =====================
# Rotinas de utilidade
# =====================

def _safe_mean(series: pd.Series) -> float:
    valores = pd.to_numeric(series, errors="coerce").dropna()
    if valores.empty:
        return 0.0
    return float(valores.mean())


def _calculate_delay_days(df: pd.DataFrame) -> pd.Series:
    planned = (df["planned_end"] - df["planned_start"]).dt.days
    actual = (df["actual_end"] - df["actual_start"]).dt.days
    return (actual - planned).fillna(0)


# =====================
# Entrada de dados
# =====================

def carregar_dados_obra(fonte: Union[pd.DataFrame, PathLike]) -> pd.DataFrame:
    """Carrega dados de obra a partir de DataFrame, CSV, JSON ou XLSX.

    Retorna um DataFrame padronizado com colunas essenciais.
    """

    if isinstance(fonte, pd.DataFrame):
        dados = fonte.copy()
    else:
        caminho = Path(fonte)
        if not caminho.exists():
            raise FileNotFoundError(f"Arquivo nao encontrado: {caminho}")
        if caminho.suffix.lower() == ".csv":
            dados = pd.read_csv(caminho)
        elif caminho.suffix.lower() in {".json", ".geojson"}:
            dados = pd.read_json(caminho)
        elif caminho.suffix.lower() in {".xlsx", ".xls"}:
            try:
                dados = pd.read_excel(caminho)
            except ImportError as exc:
                raise ImportError(
                    "Instale 'openpyxl' para ler arquivos Excel (pip install openpyxl)."
                ) from exc
        else:
            raise ValueError("Formato de arquivo nao suportado. Use CSV, JSON ou XLSX.")

    # Normalizacao de colunas esperadas
    colunas_padrao = {
        "tarefas": ["task", "atividade", "nome", "description"],
        "planned_start": ["data_inicio_planejada", "planned_start", "start_planned"],
        "planned_end": ["data_fim_planejada", "planned_end", "end_planned"],
        "actual_start": ["data_inicio_real", "actual_start", "start_real"],
        "actual_end": ["data_fim_real", "actual_end", "end_real"],
        "progress": ["progresso", "percent_complete", "progress"],
        "team": ["equipe", "team"],
        "front": ["frente", "segment", "front"],
        "materials_planned": ["materiais_previstos", "materials_planned"],
        "materials_used": ["materiais_usados", "materials_used"],
        "labor_hours": ["horas_mao_obra", "labor_hours"],
        "labor_planned": ["horas_planejadas", "labor_planned"],
    }

    padronizado: Dict[str, Optional[pd.Series]] = {}
    for alvo, opcoes in colunas_padrao.items():
        coluna = next((c for c in opcoes if c in dados.columns), None)
        padronizado[alvo] = dados[coluna] if coluna else None

    df = pd.DataFrame({chave: serie for chave, serie in padronizado.items() if serie is not None})

    # Garantir colunas de data como datetime
    for coluna in ["planned_start", "planned_end", "actual_start", "actual_end"]:
        if coluna in df.columns:
            df[coluna] = pd.to_datetime(df[coluna], errors="coerce")

    if "progress" in df.columns:
        df["progress"] = pd.to_numeric(df["progress"], errors="coerce").fillna(0)

    return df


# =====================
# Analise de cronograma
# =====================

def analisar_cronograma(
    df: pd.DataFrame,
    modelo: Optional[ModeloPrevisaoAtraso] = None,
) -> Dict[str, Any]:
    """Calcula risco de atraso, tarefas criticas e sugestoes de reordenacao."""

    if df.empty:
        return {
            "risco_atraso_percent": 0.0,
            "tarefas_criticas": [],
            "sugestoes": ["Dados insuficientes para analise."],
            "alertas": [],
            "previsao_conclusao": None,
        }

    df = df.copy()

    df["atraso_dias"] = _calculate_delay_days(df)
    df["status"] = np.where(df["atraso_dias"] > 0, "atrasada", "no_prazo")

    atraso_medio = float(df["atraso_dias"].mean())
    atraso_maximo = float(df["atraso_dias"].max())
    progresso_medio = float(df.get("progress", pd.Series(dtype=float)).mean())

    risco_percent = max(0.0, min(100.0, atraso_medio * 5 + max(0.0, atraso_maximo) * 2))

    if modelo is not None:
        risco_modelo = modelo.prever(df)
        risco_percent = max(risco_percent, min(100.0, risco_modelo))

    tarefas_criticas = (
        df.sort_values(by=["atraso_dias", "progress"], ascending=[False, True])
        .head(5)[
            ["tarefas" if "tarefas" in df.columns else df.columns[0], "atraso_dias", "progress"]
        ]
        .to_dict("records")
    )

    maior_fim_planejado = df["planned_end"].max(skipna=True)
    previsao_conclusao = maior_fim_planejado + timedelta(days=max(0.0, atraso_medio)) if pd.notna(maior_fim_planejado) else None

    sugestoes: List[str] = []
    if risco_percent > 60:
        sugestoes.append(
            "Redistribuir equipes para tarefas com atraso superior a 3 dias."
        )
    if progresso_medio < 0.6:
        sugestoes.append(
            "Avaliar incremento de recursos ou turnos extras para aumentar o progresso medio."
        )
    if not sugestoes:
        sugestoes.append("Cronograma sob controle, manter monitoramento semanal.")

    alertas: List[str] = []
    if risco_percent >= 80:
        alertas.append("ALERTA: Alto risco de atraso global. Avaliar plano de recuperacao urgente.")
    if atraso_maximo > 5:
        alertas.append("ALERTA: Existem tarefas com atraso superior a 5 dias.")

    return {
        "risco_atraso_percent": round(risco_percent, 2),
        "tarefas_criticas": tarefas_criticas,
        "sugestoes": sugestoes,
        "alertas": alertas,
        "previsao_conclusao": previsao_conclusao,
    }


# =====================
# Relatorios automáticos
# =====================

def gerar_relatorio(
    df: pd.DataFrame,
    analise: Dict[str, Any],
    destino: Optional[PathLike] = None,
    formato: str = "txt",
    frequencia: str = "semanal",
) -> str:
    """Gera relatorio de progresso com exportacao opcional."""

    if df.empty:
        raise ValueError("DataFrame vazio; nada para relatar.")

    formato = formato.lower()
    resumo = _montar_texto_relatorio(df, analise, frequencia)

    if destino is None:
        return resumo

    caminho = Path(destino)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    if formato == "txt":
        caminho.write_text(resumo, encoding="utf-8")
    elif formato == "csv":
        df_export = df.copy()
        df_export["atraso_dias"] = df.get("atraso_dias")
        df_export.to_csv(caminho, index=False)
    elif formato == "pdf":
        try:
            from fpdf import FPDF  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "Instale 'fpdf2' para exportar em PDF (pip install fpdf2)."
            ) from exc
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        for linha in resumo.splitlines():
            pdf.multi_cell(0, 8, txt=linha)
        pdf.output(caminho)
    else:
        raise ValueError("Formato nao suportado. Utilize 'txt', 'csv' ou 'pdf'.")

    return resumo


def _montar_texto_relatorio(df: pd.DataFrame, analise: Dict[str, Any], frequencia: str) -> str:
    concluido = float(df.get("progress", pd.Series(dtype=float)).mean() * 100)
    linhas = [
        f"Relatorio {frequencia} - Gerado em {datetime.utcnow():%d/%m/%Y %H:%M} UTC",
        f"Progresso medio: {concluido:.1f}%",
        f"Risco de atraso: {analise['risco_atraso_percent']:.1f}%",
        "Tarefas criticas:",
    ]

    for item in analise["tarefas_criticas"]:
        nome = item.get("tarefas") or item.get("atividade") or "tarefa"
        linhas.append(
            f"  - {nome}: atraso {item.get('atraso_dias', 0)} dias, progresso {item.get('progress', 0)*100:.0f}%"
        )

    linhas.append("Sugestoes:")
    linhas.extend(f"  - {s}" for s in analise["sugestoes"])

    if analise.get("alertas"):
        linhas.append("Alertas:")
        linhas.extend(f"  - {a}" for a in analise["alertas"])

    if analise.get("previsao_conclusao"):
        linhas.append(
            f"Previsao de conclusao: {analise['previsao_conclusao']:%d/%m/%Y}"
        )

    return "\n".join(linhas)


# =====================
# Gestao de recursos
# =====================

def analisar_recursos(df: pd.DataFrame) -> Dict[str, Any]:
    """Avalia consumo de materiais, estoque e utilizacao de mao de obra."""

    resultado: Dict[str, Any] = {
        "materiais": {},
        "mao_de_obra": {},
        "alertas": [],
    }

    if "materials_planned" in df and "materials_used" in df:
        df_mat = df[["materials_planned", "materials_used"]].copy()
        df_mat = df_mat.fillna(0)
        consumo_previsto = float(df_mat["materials_planned"].sum())
        consumo_real = float(df_mat["materials_used"].sum())
        if consumo_previsto:
            variacao = (consumo_real - consumo_previsto) / consumo_previsto * 100
        else:
            variacao = 0.0
        resultado["materiais"] = {
            "consumo_previsto": consumo_previsto,
            "consumo_real": consumo_real,
            "variacao_percent": round(variacao, 2),
        }
        if variacao > 10:
            resultado["alertas"].append(
                "Consumo de materiais acima do previsto. Verificar desperdicios."
            )
        elif variacao < -10:
            resultado["alertas"].append(
                "Consumo de materiais abaixo do previsto. Possivel subutilizacao."
            )

    if "labor_hours" in df:
        horas_reais = float(df["labor_hours"].fillna(0).sum())
        horas_planejadas = float(df.get("labor_planned", pd.Series(dtype=float)).fillna(0).sum())
        produtividade = horas_reais / max(1.0, horas_planejadas) * 100 if horas_planejadas else None
        resultado["mao_de_obra"] = {
            "horas_reais": horas_reais,
            "horas_planejadas": horas_planejadas,
            "produtividade_percent": round(produtividade, 2) if produtividade is not None else None,
        }
        if produtividade is not None:
            if produtividade < 85:
                resultado["alertas"].append(
                    "Produtividade da equipe abaixo de 85%. Avaliar redistribuicao."
                )
            elif produtividade > 110:
                resultado["alertas"].append(
                    "Produtividade acima de 110%. Verificar possivel sobrecarga de equipe."
                )

    return resultado


# =====================
# Monitoramento inteligente
# =====================

def monitorar_campo(
    sensores: Optional[Sequence[Dict[str, Any]]] = None,
    limiares: Optional[Dict[str, Tuple[float, float]]] = None,
) -> List[str]:
    """Processa dados de sensores/cameras e retorna alertas automatizados."""

    if not sensores:
        return []

    limiares = limiares or {}
    alertas: List[str] = []
    for registro in sensores:
        tipo = registro.get("tipo")
        valor = registro.get("valor")
        descricao = registro.get("descricao", "")
        if tipo not in limiares or valor is None:
            continue
        minimo, maximo = limiares[tipo]
        if valor < minimo:
            alertas.append(f"Sensor {tipo} abaixo do limite ({valor} < {minimo}). {descricao}")
        elif valor > maximo:
            alertas.append(f"Sensor {tipo} acima do limite ({valor} > {maximo}). {descricao}")
    return alertas


# =====================
# Aprendizado continuo
# =====================

def atualizar_modelo(
    historicos: Iterable[ProjetoHistorico],
    caminho_modelo: PathLike = "modelos/modelo_atraso.joblib",
) -> ModeloPrevisaoAtraso:
    """Treina ou atualiza o modelo de previsao de atrasos e persiste no disco."""

    modelo = ModeloPrevisaoAtraso()
    modelo.treinar(historicos)
    modelo.salvar(caminho_modelo)
    return modelo


# =====================
# Funcao principal solicitada
# =====================

def analisar_obra(
    fonte_dados: Union[pd.DataFrame, PathLike],
    historicos: Optional[Iterable[ProjetoHistorico]] = None,
    exportar_relatorio: Optional[PathLike] = None,
    formato_relatorio: str = "txt",
    frequencia_relatorio: str = "semanal",
    sensores: Optional[Sequence[Dict[str, Any]]] = None,
    limiares_sensores: Optional[Dict[str, Tuple[float, float]]] = None,
    callback_alerta: Optional[AlertCallback] = None,
    caminho_modelo: PathLike = "modelos/modelo_atraso.joblib",
) -> Dict[str, Any]:
    """Executa analise completa e retorna um dicionario consolidado."""

    df = carregar_dados_obra(fonte_dados)

    modelo = ModeloPrevisaoAtraso()
    modelo.carregar(caminho_modelo)
    if historicos:
        modelo = atualizar_modelo(historicos, caminho_modelo=caminho_modelo)

    analise_cronograma = analisar_cronograma(df, modelo)
    relatorio_texto = gerar_relatorio(
        df,
        analise_cronograma,
        destino=exportar_relatorio,
        formato=formato_relatorio,
        frequencia=frequencia_relatorio,
    )

    recursos = analisar_recursos(df)
    alertas_sensores = monitorar_campo(sensores, limiares_sensores)

    alertas_totais = analise_cronograma["alertas"] + recursos["alertas"] + alertas_sensores
    if callback_alerta:
        for alerta in alertas_totais:
            callback_alerta(alerta)

    return {
        "resumo": {
            "risco_atraso_percent": analise_cronograma["risco_atraso_percent"],
            "previsao_conclusao": analise_cronograma["previsao_conclusao"],
            "tarefas_criticas": analise_cronograma["tarefas_criticas"],
            "sugestoes": analise_cronograma["sugestoes"],
        },
        "recursos": recursos,
        "alertas": alertas_totais,
        "relatorio_texto": relatorio_texto,
    }


# =====================
# Exemplos de integracao
# =====================
if __name__ == "__main__":
    # Exemplo minimo usando JSON ficticio
    dados_exemplo = pd.DataFrame(
        {
            "tarefas": ["Terraplenagem", "Pavimentacao", "Sinalizacao"],
            "planned_start": ["2025-10-01", "2025-10-10", "2025-10-20"],
            "planned_end": ["2025-10-15", "2025-10-25", "2025-10-30"],
            "actual_start": ["2025-10-01", "2025-10-12", "2025-10-22"],
            "actual_end": ["2025-10-18", None, None],
            "progress": [1.0, 0.55, 0.1],
            "materials_planned": [100, 200, 50],
            "materials_used": [120, 180, 20],
            "labor_planned": [400, 500, 200],
            "labor_hours": [420, 320, 60],
        }
    )

    resumo = analisar_obra(
        dados_exemplo,
        exportar_relatorio="saidas/relatorio_semanal.txt",
        formato_relatorio="txt",
        sensores=[{"tipo": "vibracao", "valor": 12.5, "descricao": "Escavadeira A"}],
        limiares_sensores={"vibracao": (0, 10)},
        callback_alerta=lambda msg: print(f"[ALERTA] {msg}"),
    )

    print("Resumo da analise:")
    print(json.dumps(resumo["resumo"], default=str, indent=2, ensure_ascii=False))

    print("\nAlertas gerados:")
    for alerta in resumo["alertas"]:
        print(f"- {alerta}")

    print("\nRelatorio salvo em: saidas/relatorio_semanal.txt")

    # Exemplo de integracao com FastAPI (pseudo-codigo):
    # from fastapi import APIRouter, UploadFile
    # router = APIRouter()
    #
    # @router.post("/obras/analisar")
    # async def analisar_endpoint(arquivo: UploadFile):
    #     conteudo = await arquivo.read()
    #     df = pd.read_json(conteudo)
    #     resultado = analisar_obra(df)
    #     return resultado
