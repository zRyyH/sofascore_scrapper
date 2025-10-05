from utils import renomear_times, listar_dias, gerar_planilha_excel
from config_manager import carregar_ou_criar_config, obter_periodo_datas
from sofascore import Scrapper


teams = ["Brasileirão Betano"]
sheet = []
temp = []

# Carrega ou cria config.json automaticamente
print("🔧 Carregando configurações...")
config = carregar_ou_criar_config()

# Obtém período de datas da configuração
data_inicio, data_fim = obter_periodo_datas(config)
print(
    f"📅 Período de análise: {config['datas']['data_inicio']} até {config['datas']['data_fim']}"
)

with Scrapper() as sofascore_scrapper:
    for data in listar_dias(data_inicio, data_fim):
        t = sofascore_scrapper.get_tournaments(data)
        events = t["events"]

        for event in t["events"]:
            if event["tournament"]["name"] in teams:
                try:
                    # Define variáveis ANTES de usar
                    idd = event["id"]
                    customId = event["customId"]
                    slug = event["slug"]

                    p = {
                        "id": idd,
                        "data": data,
                        "casa_gols_1t": event["homeScore"]["period1"],
                        "visitante_gols_1t": event["awayScore"]["period1"],
                        "casa_gols": event["homeScore"]["current"],
                        "visitante_gols": event["awayScore"]["current"],
                    }

                    s = sofascore_scrapper.get_statistics(idd)
                    o = sofascore_scrapper.get_odds(slug, customId, idd)

                    if any(s.items() <= d.items() for d in temp):
                        break

                    x = {}
                    x.update(o)
                    x.update(s)
                    x.update(p)

                    temp.append(s)
                    sheet.append(renomear_times(x))

                    print(
                        f"| {'DADOS OBTIDOS COM SUCESSO:'  :<25} {data:<12} {slug:<40} {idd:<10} {customId:<8} |"
                    )
                except:
                    print(
                        f"| {'FALHA AO OBTER DADOS:'       :<25} {data:<12} {slug:<40} {idd:<10} {customId:<8} |"
                    )

gerar_planilha_excel(sheet)