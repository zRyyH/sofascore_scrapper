import json
import os
from datetime import datetime


def criar_config_padrao():
    """Cria arquivo config.json com configurações padrão"""
    config_padrao = {
        "datas": {
            "data_inicio": "2024-01-01",
            "data_fim": datetime.now().strftime("%Y-%m-%d"),
            "descricao": "Configure as datas de início e fim para coleta de dados (formato: YYYY-MM-DD)",
        },
        "campos": {
            "posse_de_bola": {"ALL": False, "1ST": False, "2ND": False},
            "gols_esperados": {"ALL": False, "1ST": False, "2ND": False},
            "grandes_chances": {"ALL": False, "1ST": False, "2ND": False},
            "chutes_totais": {"ALL": True, "1ST": True, "2ND": False},
            "defesas_goleiro": {"ALL": False, "1ST": False, "2ND": False},
            "escanteios": {"ALL": True, "1ST": False, "2ND": False},
            "faltas": {"ALL": True, "1ST": False, "2ND": False},
            "passes": {"ALL": True, "1ST": False, "2ND": False},
            "desarmes": {"ALL": False, "1ST": False, "2ND": False},
            "tiros_livres": {"ALL": False, "1ST": False, "2ND": False},
            "cartoes_amarelos": {"ALL": True, "1ST": False, "2ND": False},
            "cartoes_vermelhos": {"ALL": True, "1ST": False, "2ND": False},
            "chutes_no_gol": {"ALL": True, "1ST": True, "2ND": False},
            "na_trave": {"ALL": False, "1ST": False, "2ND": False},
            "chutes_pra_fora": {"ALL": False, "1ST": False, "2ND": False},
            "chutes_bloqueados": {"ALL": False, "1ST": False, "2ND": False},
            "chutes_dentro_area": {"ALL": False, "1ST": False, "2ND": False},
            "chutes_fora_area": {"ALL": False, "1ST": False, "2ND": False},
            "grandes_chances_convertidas": {"ALL": False, "1ST": False, "2ND": False},
            "grandes_chances_perdidas": {"ALL": False, "1ST": False, "2ND": False},
            "passes_em_profundidade": {"ALL": False, "1ST": False, "2ND": False},
            "toques_na_area": {"ALL": False, "1ST": False, "2ND": False},
            "faltas_sofridas_terco_final": {"ALL": False, "1ST": False, "2ND": False},
            "passes_certos": {"ALL": False, "1ST": False, "2ND": False},
            "laterais": {"ALL": True, "1ST": True, "2ND": True},
            "entradas_terco_final": {"ALL": False, "1ST": False, "2ND": False},
            "fase_terco_final": {"ALL": False, "1ST": False, "2ND": False},
            "bolas_longas": {"ALL": False, "1ST": False, "2ND": False},
            "cruzamentos": {"ALL": False, "1ST": False, "2ND": False},
            "duelos_ganhos": {"ALL": False, "1ST": False, "2ND": False},
            "desapossado": {"ALL": False, "1ST": False, "2ND": False},
            "duelos_terrestres": {"ALL": False, "1ST": False, "2ND": False},
            "duelos_aereos": {"ALL": False, "1ST": False, "2ND": False},
            "dribles": {"ALL": False, "1ST": False, "2ND": False},
            "desarmes_ganhos": {"ALL": False, "1ST": False, "2ND": False},
            "interceptacoes": {"ALL": False, "1ST": False, "2ND": False},
            "recuperacoes": {"ALL": False, "1ST": False, "2ND": False},
            "cortes": {"ALL": False, "1ST": False, "2ND": False},
            "erros_que_levaram_chute": {"ALL": False, "1ST": False, "2ND": False},
            "gols_evitados": {"ALL": False, "1ST": False, "2ND": False},
            "defesas_dificeis": {"ALL": False, "1ST": False, "2ND": False},
            "socos": {"ALL": False, "1ST": False, "2ND": False},
            "tiros_de_meta": {"ALL": True, "1ST": True, "2ND": False},
            "impedimentos": {"ALL": True, "1ST": False, "2ND": False},
        },
        "mapeamento": {
            "ballPossession": "posse_de_bola",
            "expectedGoals": "gols_esperados",
            "bigChanceCreated": "grandes_chances",
            "totalShotsOnGoal": "chutes_totais",
            "goalkeeperSaves": "defesas_goleiro",
            "cornerKicks": "escanteios",
            "fouls": "faltas",
            "passes": "passes",
            "totalTackle": "desarmes",
            "freeKicks": "tiros_livres",
            "yellowCards": "cartoes_amarelos",
            "redCards": "cartoes_vermelhos",
            "shotsOnGoal": "chutes_no_gol",
            "hitWoodwork": "na_trave",
            "shotsOffGoal": "chutes_pra_fora",
            "blockedScoringAttempt": "chutes_bloqueados",
            "totalShotsInsideBox": "chutes_dentro_area",
            "totalShotsOutsideBox": "chutes_fora_area",
            "bigChanceScored": "grandes_chances_convertidas",
            "bigChanceMissed": "grandes_chances_perdidas",
            "accurateThroughBall": "passes_em_profundidade",
            "touchesInOppBox": "toques_na_area",
            "fouledFinalThird": "faltas_sofridas_terco_final",
            "accuratePasses": "passes_certos",
            "throwIns": "laterais",
            "finalThirdEntries": "entradas_terco_final",
            "finalThirdPhaseStatistic": "fase_terco_final",
            "accurateLongBalls": "bolas_longas",
            "accurateCross": "cruzamentos",
            "duelWonPercent": "duelos_ganhos",
            "dispossessed": "desapossado",
            "groundDuelsPercentage": "duelos_terrestres",
            "aerialDuelsPercentage": "duelos_aereos",
            "dribblesPercentage": "dribles",
            "wonTacklePercent": "desarmes_ganhos",
            "interceptionWon": "interceptacoes",
            "ballRecovery": "recuperacoes",
            "totalClearance": "cortes",
            "errorsLeadToShot": "erros_que_levaram_chute",
            "goalsPrevented": "gols_evitados",
            "diveSaves": "defesas_dificeis",
            "punches": "socos",
            "goalKicks": "tiros_de_meta",
            "offsides": "impedimentos",
        },
        "analise_padroes": {
            "ativo": True,
            "min_ocorrencias": 5,
            "combinacoes": [2, 3],
            "metricas": {
                "ESCANTEIOS": {
                    "coluna": "ESCANTEIOS",
                    "ativo": True,
                    "faixas": [0, 3, 6, 9],
                    "nome_curto": "ESC_TOTAL",
                },
                "CARTOES_TOTAL": {
                    "coluna": "CARTOES_TOTAL",
                    "ativo": True,
                    "faixas": [0, 3, 6, 9, 12],
                    "nome_curto": "CART_TOTAL",
                },
                "Total_Gols_Jogo": {
                    "coluna": "Total Gols Jogo",
                    "ativo": True,
                    "faixas": [0, 3, 6],
                    "nome_curto": "GOLS_TOTAL",
                },
            },
        },
    }

    return config_padrao


def validar_config(config):
    """Valida se o config.json possui todas as seções necessárias"""
    secoes_obrigatorias = ["datas", "campos", "mapeamento", "analise_padroes"]

    for secao in secoes_obrigatorias:
        if secao not in config:
            print(f"⚠️ Seção '{secao}' não encontrada no config.json")
            return False

    # Valida formato das datas
    if "data_inicio" not in config["datas"] or "data_fim" not in config["datas"]:
        print("⚠️ Datas não configuradas corretamente")
        return False

    try:
        datetime.strptime(config["datas"]["data_inicio"], "%Y-%m-%d")
        datetime.strptime(config["datas"]["data_fim"], "%Y-%m-%d")
    except ValueError:
        print("⚠️ Formato de data inválido. Use: YYYY-MM-DD")
        return False

    return True


def carregar_ou_criar_config(caminho="config.json"):
    """
    Carrega o config.json ou cria um novo se não existir

    Returns:
        dict: Configurações carregadas
    """
    if not os.path.exists(caminho):
        print("📝 Arquivo config.json não encontrado. Criando configuração padrão...")
        config = criar_config_padrao()

        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)

        print(f"✅ Arquivo {caminho} criado com sucesso!")
        print(
            f"📅 Período padrão: {config['datas']['data_inicio']} até {config['datas']['data_fim']}"
        )
        print("💡 Você pode editar as datas diretamente no arquivo config.json")

        return config

    # Carrega config existente
    with open(caminho, "r", encoding="utf-8") as f:
        config = json.load(f)

    # Valida estrutura
    if not validar_config(config):
        print("⚠️ config.json com estrutura inválida. Recriando...")
        config = criar_config_padrao()

        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)

        print("✅ config.json recriado com configurações padrão")

    return config


def obter_periodo_datas(config):
    """
    Extrai período de datas do config em formato de tuplas

    Returns:
        tuple: (data_inicio_tupla, data_fim_tupla)
    """
    data_inicio_str = config["datas"]["data_inicio"]
    data_fim_str = config["datas"]["data_fim"]

    data_inicio = datetime.strptime(data_inicio_str, "%Y-%m-%d")
    data_fim = datetime.strptime(data_fim_str, "%Y-%m-%d")

    return (
        (data_inicio.year, data_inicio.month, data_inicio.day),
        (data_fim.year, data_fim.month, data_fim.day),
    )
