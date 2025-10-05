import pandas as pd
from itertools import combinations
from typing import Dict, List, Tuple
from utils import load_json
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ==================== CATEGORIZAÇÃO ====================


def categorizar(valor, faixas: List[float]) -> str:
    """Categoriza um valor numérico em faixas"""
    valor = float(valor) if pd.notna(valor) else 0
    for i in range(len(faixas) - 1):
        if faixas[i] <= valor < faixas[i + 1]:
            return f"{faixas[i]}-{faixas[i+1]-1}"
    return None


# ==================== VALIDAÇÃO ====================


def validar_config(config: dict) -> Tuple[bool, dict]:
    """Valida e retorna configurações de análise"""
    if not config.get("analise_padroes", {}).get("ativo", False):
        print("⚠️ Análise de padrões desativada no config.json")
        return False, {}

    config_analise = config["analise_padroes"]
    metricas_ativas = {
        k: v for k, v in config_analise["metricas"].items() if v.get("ativo", False)
    }

    if not metricas_ativas:
        print("⚠️ Nenhuma métrica ativa no config.json")
        return False, {}

    return True, {
        "config_analise": config_analise,
        "metricas_ativas": metricas_ativas,
        "min_ocorrencias": config_analise.get("min_ocorrencias", 5),
        "combinacoes": config_analise.get("combinacoes", [2, 3]),
    }


# ==================== PROCESSAMENTO DE DADOS ====================


def carregar_e_limpar_dados(arquivo_excel: str) -> pd.DataFrame:
    """Carrega dados e remove duplicatas"""
    df = pd.read_excel(arquivo_excel)

    if "ID" in df.columns:
        df = df.drop_duplicates(subset=["ID"]).reset_index(drop=True)

    return df


def categorizar_metricas(
    df: pd.DataFrame, metricas_ativas: dict
) -> Tuple[pd.DataFrame, dict]:
    """Aplica categorização nas métricas configuradas"""
    colunas_categorizadas = {}

    for chave, config_metrica in metricas_ativas.items():
        coluna = config_metrica["coluna"]
        faixas = config_metrica["faixas"]
        nome_curto = config_metrica["nome_curto"]

        if coluna not in df.columns:
            print(f"⚠️ Coluna '{coluna}' não encontrada na planilha")
            continue

        df[nome_curto] = df[coluna].apply(lambda x: categorizar(x, faixas))
        colunas_categorizadas[nome_curto] = coluna

    # Remove linhas com categorias inválidas
    cats = list(colunas_categorizadas.keys())
    df = df.dropna(subset=cats)

    return df, colunas_categorizadas


# ==================== GERAÇÃO DE PADRÕES ====================


def formatar_padrao(combo: tuple, valores) -> str:
    """Formata um padrão para exibição"""
    if isinstance(valores, tuple):
        return " | ".join([f"{combo[i]}={valores[i]}" for i in range(len(combo))])
    return f"{combo[0]}={valores}"


def gerar_padroes(
    df: pd.DataFrame,
    categorias: list,
    combinacoes_config: list,
    min_ocorrencias: int,
    jogos_validos: int,
) -> List[dict]:
    """Gera padrões baseados em combinações de categorias"""
    padroes = []

    for n_combinacao in combinacoes_config:
        if n_combinacao > len(categorias):
            print(
                f"⚠️ Impossível criar combinações de {n_combinacao} com apenas {len(categorias)} métricas"
            )
            continue

        print(f"🔄 Gerando padrões com {n_combinacao} métricas...")

        for combo in combinations(categorias, n_combinacao):
            contagem = df.groupby(list(combo)).size()

            for valores, n in contagem.items():
                if n >= min_ocorrencias:
                    padrao_texto = formatar_padrao(combo, valores)
                    proba = round((n / jogos_validos) * 100, 2)
                    odd_recomendada = 100 / proba

                    padroes.append(
                        {
                            "PADRÃO": padrao_texto,
                            "OCORRÊNCIAS": n,
                            "CHANCE (%)": proba,
                            "ODD RECOMENDADA": odd_recomendada,
                        }
                    )

    return padroes


# ==================== SALVAMENTO E RELATÓRIO ====================


def salvar_padroes(
    padroes: List[dict], arquivo_saida: str = "PADROES.xlsx"
) -> pd.DataFrame:
    """Salva padrões em arquivo Excel formatado"""
    df_padroes = pd.DataFrame(padroes)
    df_padroes = df_padroes.sort_values(["OCORRÊNCIAS"], ascending=[False])

    # Salva o arquivo básico
    df_padroes.to_excel(arquivo_saida, index=False)

    # Carrega para formatar
    wb = load_workbook(arquivo_saida)
    ws = wb.active

    # Cores para cada coluna (tons pastéis diferentes)
    cores_colunas = [
        "E3F2FD",  # Azul claro - PADRÃO
        "C8E6C9",  # Verde claro - OCORRÊNCIAS
        "FFF9C4",  # Amarelo claro - CHANCE (%)
        "FFE0B2",  # Laranja claro - ODD RECOMENDADA
    ]

    # Cor do cabeçalho
    cor_cabecalho = PatternFill(
        start_color="4A90E2", end_color="4A90E2", fill_type="solid"
    )
    fonte_cabecalho = Font(bold=True, color="FFFFFF", size=12)

    # Borda
    borda_fina = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC"),
    )

    # Formata cabeçalho
    for col_num, col_name in enumerate(df_padroes.columns, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = cor_cabecalho
        cell.font = fonte_cabecalho
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = borda_fina

    # Formata dados e aplica cores por coluna
    for row_num in range(2, ws.max_row + 1):
        for col_num in range(1, ws.max_column + 1):
            cell = ws.cell(row=row_num, column=col_num)

            # Aplica cor de fundo da coluna
            cor_coluna = cores_colunas[col_num - 1]
            cell.fill = PatternFill(
                start_color=cor_coluna, end_color=cor_coluna, fill_type="solid"
            )

            # Alinhamento
            if col_num == 1:  # PADRÃO - alinhado à esquerda
                cell.alignment = Alignment(horizontal="left", vertical="center")
            else:  # Outros - centralizados
                cell.alignment = Alignment(horizontal="center", vertical="center")

            # Borda
            cell.border = borda_fina

            # Formatação de números
            if col_num == 3:  # CHANCE (%)
                cell.number_format = '0.00"%"'
            elif col_num == 4:  # ODD RECOMENDADA
                cell.number_format = "0.00"

    # Ajusta largura das colunas
    ws.column_dimensions["A"].width = 50  # PADRÃO - mais larga
    ws.column_dimensions["B"].width = 15  # OCORRÊNCIAS
    ws.column_dimensions["C"].width = 15  # CHANCE (%)
    ws.column_dimensions["D"].width = 18  # ODD RECOMENDADA

    # Congela primeira linha
    ws.freeze_panes = "A2"

    # Salva o arquivo formatado
    wb.save(arquivo_saida)

    return df_padroes


def exibir_relatorio(df_padroes: pd.DataFrame, jogos_validos: int, arquivo_saida: str):
    """Exibe relatório com top 10 padrões"""
    print(f"\n✅ {len(df_padroes)} padrões encontrados")
    print(f"📁 Arquivo salvo: {arquivo_saida}")
    print(f"📊 Base de cálculo: {jogos_validos} jogos válidos")

    print("\n🏆 TOP 10 PADRÕES:")
    top10 = df_padroes.head(10)
    for idx, row in top10.iterrows():
        print(
            f"   {row['OCORRÊNCIAS']:3}x ({row['ODD RECOMENDADA']:5.2f}%) - {row['PADRÃO']}"
        )


# ==================== FUNÇÃO PRINCIPAL ====================


def analisar_padroes(
    arquivo_excel: str = "analise_jogos.xlsx", config_path: str = "config.json"
):
    """
    Analisa padrões de jogos baseado na configuração do config.json
    """
    print("🔍 Iniciando análise de padrões...")

    # Carrega ou cria config automaticamente
    from config_manager import carregar_ou_criar_config

    config = carregar_ou_criar_config(config_path)

    valido, config_validada = validar_config(config)
    if not valido:
        return

    # 2. Carregamento de dados
    df = carregar_e_limpar_dados(arquivo_excel)
    jogos_validos = len(df)

    print(f"📊 Total de jogos: {len(df)}")

    metricas_ativas = config_validada["metricas_ativas"]
    print(f"📈 Métricas ativas: {len(metricas_ativas)}")

    # 3. Categorização
    df, colunas_categorizadas = categorizar_metricas(df, metricas_ativas)
    print(f"📊 Jogos válidos após categorização: {jogos_validos}")

    if jogos_validos == 0:
        print("❌ Nenhum jogo válido para análise")
        return

    # 4. Geração de padrões
    categorias = list(colunas_categorizadas.keys())
    padroes = gerar_padroes(
        df,
        categorias,
        config_validada["combinacoes"],
        config_validada["min_ocorrencias"],
        jogos_validos,
    )

    if not padroes:
        print(
            f"⚠️ Nenhum padrão encontrado com mínimo de {config_validada['min_ocorrencias']} ocorrências"
        )
        return

    # 5. Salvamento e relatório
    arquivo_saida = "PADROES.xlsx"
    df_padroes = salvar_padroes(padroes, arquivo_saida)
    exibir_relatorio(df_padroes, jogos_validos, arquivo_saida)

    return df_padroes


if __name__ == "__main__":
    analisar_padroes()
