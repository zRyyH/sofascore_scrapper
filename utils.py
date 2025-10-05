import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import date, timedelta
import json


def normalizer(data, nd, group):
    statistics = {g["period"]: g["groups"] for g in data["statistics"]}
    groups = {g["groupName"]: g["statisticsItems"] for g in statistics[nd]}
    return {g["name"]: g for g in groups[group]}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def renomear_times(dados):
    """Renomeia dados de casa/visitante para favorito/zebra"""
    tipo_favorito = dados["favorito"]["tipo"]
    tipo_zebra = dados["zebra"]["tipo"]

    resultado = {
        "id": dados.get("id"),  # Adicionar esta linha
        "data": dados.get("data"),
        "favorito": dados["favorito"],
        "zebra": dados["zebra"],
        "casa_gols_1t": dados["casa_gols_1t"],
        "visitante_gols_1t": dados["visitante_gols_1t"],
        "casa_gols": dados["casa_gols"],
        "visitante_gols": dados["visitante_gols"],
    }

    for chave, valor in dados.items():
        if chave not in [
            "id",  # Adicionar aqui também
            "data",
            "favorito",
            "zebra",
            "casa_gols_1t",
            "visitante_gols_1t",
            "casa_gols",
            "visitante_gols",
        ] and isinstance(valor, dict):
            resultado[chave] = {
                "favorito": valor[tipo_favorito],
                "zebra": valor[tipo_zebra],
            }

    return resultado


def analisar_jogo(jogo):
    casa = jogo["casa"]
    visitante = jogo["visitante"]

    odd_casa = float(casa["odd"])
    odd_visitante = float(visitante["odd"])

    if odd_casa < odd_visitante:
        favorito = {"nome": casa["nome"], "tipo": "casa", "odd": casa["odd"]}
        zebra = {
            "nome": visitante["nome"],
            "tipo": "visitante",
            "odd": visitante["odd"],
        }
    elif odd_visitante < odd_casa:
        favorito = {
            "nome": visitante["nome"],
            "tipo": "visitante",
            "odd": visitante["odd"],
        }
        zebra = {"nome": casa["nome"], "tipo": "casa", "odd": casa["odd"]}
    else:
        favorito = {"nome": casa["nome"], "tipo": "casa", "odd": casa["odd"]}
        zebra = {
            "nome": visitante["nome"],
            "tipo": "visitante",
            "odd": visitante["odd"],
        }

    return {"favorito": favorito, "zebra": zebra}


def processar_estatisticas(dados, config):
    resultado = {}
    mapeamento = config["mapeamento"]
    campos = config["campos"]

    # Mapeamento de períodos
    periodos_map = {"1ST": "1T", "2ND": "2T", "ALL": ""}

    for periodo in dados["statistics"]:
        periodo_nome = periodo["period"]

        for grupo in periodo["groups"]:
            for item in grupo["statisticsItems"]:
                chave_en = item["key"]
                chave_pt = mapeamento.get(chave_en)

                if not chave_pt or chave_pt not in campos:
                    continue

                config_campo = campos[chave_pt]

                if not config_campo.get(periodo_nome, False):
                    continue

                # Aplica o mapeamento de período
                periodo_formatado = periodos_map[periodo_nome]

                # Gera a chave final (sem underscore inicial se for ALL)
                chave_final = (
                    f"{periodo_formatado}_{chave_pt.upper()}"
                    if periodo_formatado
                    else chave_pt.upper()
                )

                resultado[chave_final] = {
                    "casa": item.get("homeValue"),
                    "visitante": item.get("awayValue"),
                }

                if "homeTotal" in item:
                    resultado[chave_final]["casa_total"] = item["homeTotal"]
                    resultado[chave_final]["visitante_total"] = item["awayTotal"]

    return resultado


def listar_dias(data_inicio: tuple, data_fim: tuple):
    dias = []
    data = date(*data_inicio)
    fim = date(*data_fim)

    while data <= fim:
        dias.append(data.strftime("%Y-%m-%d"))
        data += timedelta(days=1)

    return dias


def carregar_config():
    """Carrega ou cria config.json automaticamente"""
    from config_manager import carregar_ou_criar_config

    return carregar_ou_criar_config()


def gerar_planilha_excel(dados, arquivo_saida="analise_jogos.xlsx"):
    """Gera planilha Excel formatada com soma de cartões, vencedores, gols e TOTAIS"""

    linhas = []
    for jogo in dados:
        # Determina vencedores e gols
        tipo_fav = jogo["favorito"]["tipo"]
        gols_1t_fav = (
            jogo["casa_gols_1t"] if tipo_fav == "casa" else jogo["visitante_gols_1t"]
        )
        gols_1t_zeb = (
            jogo["visitante_gols_1t"] if tipo_fav == "casa" else jogo["casa_gols_1t"]
        )
        gols_fav = jogo["casa_gols"] if tipo_fav == "casa" else jogo["visitante_gols"]
        gols_zeb = jogo["visitante_gols"] if tipo_fav == "casa" else jogo["casa_gols"]

        # Total de gols
        total_gols_1t = gols_1t_fav + gols_1t_zeb
        total_gols_jogo = gols_fav + gols_zeb

        vencedor_1t = (
            "Favorito"
            if gols_1t_fav > gols_1t_zeb
            else ("Zebra" if gols_1t_zeb > gols_1t_fav else "Empate")
        )
        vencedor_jogo = (
            "Favorito"
            if gols_fav > gols_zeb
            else ("Zebra" if gols_zeb > gols_fav else "Empate")
        )

        linha = {
            "ID": jogo.get("id", ""),
            "Data": jogo.get("data", ""),
            "Favorito": jogo["favorito"]["nome"],
            "Odd Favorito": jogo["favorito"]["odd"],
            "Zebra": jogo["zebra"]["nome"],
            "Odd Zebra": jogo["zebra"]["odd"],
            "Gols 1T Favorito": gols_1t_fav,
            "Gols 1T Zebra": gols_1t_zeb,
            "Total Gols 1T": total_gols_1t,
            "Gols Favorito": gols_fav,
            "Gols Zebra": gols_zeb,
            "Total Gols Jogo": total_gols_jogo,
            "Vencedor 1T": vencedor_1t,
            "Vencedor Jogo": vencedor_jogo,
        }

        # Dicionário para armazenar totais
        totais = {}

        # Adiciona estatísticas
        for chave, valor in jogo.items():
            if chave not in [
                "favorito",
                "zebra",
                "casa_gols_1t",
                "visitante_gols_1t",
                "casa_gols",
                "visitante_gols",
                "data",
                "id",
            ] and isinstance(valor, dict):
                val_fav = valor.get("favorito", 0) or 0
                val_zeb = valor.get("zebra", 0) or 0

                # Soma cartões amarelos e vermelhos
                if "CARTOES_AMARELOS" in chave or "CARTOES_VERMELHOS" in chave:
                    prefixo = chave.replace("CARTOES_AMARELOS", "").replace(
                        "CARTOES_VERMELHOS", ""
                    )
                    chave_amarelos = (
                        f"{prefixo}CARTOES_AMARELOS" if prefixo else "CARTOES_AMARELOS"
                    )
                    chave_vermelhos = (
                        f"{prefixo}CARTOES_VERMELHOS"
                        if prefixo
                        else "CARTOES_VERMELHOS"
                    )

                    chave_total = (
                        f"{prefixo}CARTOES_TOTAL" if prefixo else "CARTOES_TOTAL"
                    )
                    if chave_total not in linha:
                        amarelos_fav = (
                            jogo.get(chave_amarelos, {}).get("favorito", 0) or 0
                        )
                        vermelhos_fav = (
                            jogo.get(chave_vermelhos, {}).get("favorito", 0) or 0
                        )
                        amarelos_zeb = jogo.get(chave_amarelos, {}).get("zebra", 0) or 0
                        vermelhos_zeb = (
                            jogo.get(chave_vermelhos, {}).get("zebra", 0) or 0
                        )

                        linha[f"{chave_total}_FAV"] = amarelos_fav + vermelhos_fav
                        linha[f"{chave_total}_ZEB"] = amarelos_zeb + vermelhos_zeb
                        totais[chave_total] = (amarelos_fav + vermelhos_fav) + (
                            amarelos_zeb + vermelhos_zeb
                        )

                linha[f"{chave}_FAV"] = val_fav
                linha[f"{chave}_ZEB"] = val_zeb

                # Armazena total (soma fav + zeb)
                totais[chave] = val_fav + val_zeb

        # Adiciona os totais à linha
        for chave_total, valor_total in totais.items():
            linha[chave_total] = valor_total

        linhas.append(linha)

    df = pd.DataFrame(linhas)

    # Reorganizar colunas: ID, Data, Info do jogo, GOLS, depois FAV, ZEB, TOTAL para cada métrica
    cols_fixas = [
        "ID",
        "Data",
        "Favorito",
        "Odd Favorito",
        "Zebra",
        "Odd Zebra",
        "Gols 1T Favorito",
        "Gols 1T Zebra",
        "Total Gols 1T",
        "Gols Favorito",
        "Gols Zebra",
        "Total Gols Jogo",
        "Vencedor 1T",
        "Vencedor Jogo",
    ]
    cols_metricas = [col for col in df.columns if col not in cols_fixas]

    # Agrupar métricas (FAV, ZEB, TOTAL juntos)
    metricas_base = set()
    for col in cols_metricas:
        if col.endswith("_FAV"):
            metricas_base.add(col[:-4])
        elif col.endswith("_ZEB"):
            metricas_base.add(col[:-4])
        elif not any(col.endswith(suf) for suf in ["_FAV", "_ZEB"]):
            # É uma coluna total pura (ex: CARTOES_TOTAL)
            if f"{col}_FAV" in cols_metricas:
                metricas_base.add(col)

    # Reorganizar colunas
    cols_ordenadas = cols_fixas.copy()
    for metrica in sorted(metricas_base):
        if f"{metrica}_FAV" in df.columns:
            cols_ordenadas.append(f"{metrica}_FAV")
        if f"{metrica}_ZEB" in df.columns:
            cols_ordenadas.append(f"{metrica}_ZEB")
        if metrica in df.columns:
            cols_ordenadas.append(metrica)

    # Adicionar colunas restantes
    for col in df.columns:
        if col not in cols_ordenadas:
            cols_ordenadas.append(col)

    df = df[cols_ordenadas]
    df.to_excel(arquivo_saida, index=False, sheet_name="Análise")

    wb = load_workbook(arquivo_saida)
    ws = wb["Análise"]

    # Estilos
    header_fill = PatternFill(
        start_color="4472C4", end_color="4472C4", fill_type="solid"
    )
    header_font = Font(bold=True, color="FFFFFF", size=11)
    favorito_fill = PatternFill(
        start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"
    )
    zebra_fill = PatternFill(
        start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"
    )
    total_fill = PatternFill(
        start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"
    )
    favorito_nome_fill = PatternFill(
        start_color="92D050", end_color="92D050", fill_type="solid"
    )
    zebra_nome_fill = PatternFill(
        start_color="FFC000", end_color="FFC000", fill_type="solid"
    )
    vencedor_fav_fill = PatternFill(
        start_color="00B050", end_color="00B050", fill_type="solid"
    )
    vencedor_zeb_fill = PatternFill(
        start_color="FFC000", end_color="FFC000", fill_type="solid"
    )
    empate_fill = PatternFill(
        start_color="D9D9D9", end_color="D9D9D9", fill_type="solid"
    )
    gols_fill = PatternFill(start_color="B4C7E7", end_color="B4C7E7", fill_type="solid")
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    center_align = Alignment(horizontal="center", vertical="center")

    # Formata cabeçalhos
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align
        cell.border = border

    # Formata dados
    for row in ws.iter_rows(
        min_row=2, max_row=ws.max_row, min_col=1, max_col=ws.max_column
    ):
        for idx, cell in enumerate(row):
            cell.border = border
            cell.alignment = center_align
            col_name = ws.cell(1, idx + 1).value

            if col_name == "Favorito":
                cell.fill = favorito_nome_fill
                cell.font = Font(bold=True)
            elif col_name == "Zebra":
                cell.fill = zebra_nome_fill
                cell.font = Font(bold=True)
            elif col_name in ["Gols 1T Favorito", "Gols Favorito"]:
                cell.fill = favorito_fill
                cell.font = Font(bold=True)
            elif col_name in ["Gols 1T Zebra", "Gols Zebra"]:
                cell.fill = zebra_fill
                cell.font = Font(bold=True)
            elif col_name in ["Total Gols 1T", "Total Gols Jogo"]:
                cell.fill = gols_fill
                cell.font = Font(bold=True, size=11)
            elif "_FAV" in str(col_name):
                cell.fill = favorito_fill
            elif "_ZEB" in str(col_name):
                cell.fill = zebra_fill
            elif col_name in ["Vencedor 1T", "Vencedor Jogo"]:
                if cell.value == "Favorito":
                    cell.fill = vencedor_fav_fill
                    cell.font = Font(bold=True, color="FFFFFF")
                elif cell.value == "Zebra":
                    cell.fill = vencedor_zeb_fill
                    cell.font = Font(bold=True, color="FFFFFF")
                elif cell.value == "Empate":
                    cell.fill = empate_fill
                    cell.font = Font(bold=True)
            else:
                # Colunas de total (sem sufixo _FAV ou _ZEB)
                if not any(
                    x in str(col_name)
                    for x in [
                        "ID",
                        "Data",
                        "Favorito",
                        "Zebra",
                        "Odd",
                        "Vencedor",
                        "Gols",
                    ]
                ):
                    cell.fill = total_fill
                    cell.font = Font(bold=True)

    # Ajusta largura
    for col in ws.columns:
        max_length = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(
            max_length + 2, 30
        )

    ws.freeze_panes = "A2"
    wb.save(arquivo_saida)
    print(f"✅ Planilha gerada: {arquivo_saida}")
