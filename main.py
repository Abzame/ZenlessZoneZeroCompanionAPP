import flet as ft
import json
import os
import random

ARQUIVO_DADOS = "zzz_agents.json"
ARQUIVO_PROGRESSO = "progresso.json"
ARQUIVO_TRADUCOES_PT = "traducoes_pt.json"
ARQUIVO_BANNERS = "banners.json"
ARQUIVO_PITY = "pity.json"

termos_pt = {}
if os.path.exists(ARQUIVO_TRADUCOES_PT):
    with open(ARQUIVO_TRADUCOES_PT, "r", encoding="utf-8") as f:
        termos_pt = json.load(f).get("termos", {})

TRADUCOES = {
    "pt": {
        "agentes": "Agentes",
        "definicoes": "Definições",
        "pity": "Pity",
        "selecionar_agente": "Selecionar um Agente",
        "habilidades": "Habilidades (Progresso)",
        "prioridades": "Prioridades de Cultivo",
        "main_stats": "Discos Main Stats",
        "sub_stats": "Discos Sub-Stats",
        "set_discos": "Set de Discos",
        "idioma": "Idioma",
        "voltar": "Voltar",
        "pull": "Pull",
        "pulls": "Pulls",
        "garantido": "Garantido",
        "perdeu_5050": "Perdeste o 50/50 — próximo S-Rank garantido!",
        "ganhou_5050": "Ganhaste o 50/50!",
        "garantido_ativo": "⚠️ Garantido ativo!",
        "historico": "Histórico",
        "sem_historico": "Sem pulls ainda.",
        "banner_atual": "Banner Atual",
        "sem_banner": "Sem banner ativo",
        "pity_atual": "Pity atual",
        "s_rank_obtido": "🎉 S-Rank obtido!",
        "a_rank": "A-Rank",
        "b_rank": "B-Rank",
        "limpar": "Limpar Histórico",
        "sobre_titulo": "Sobre a App",
        "sobre_texto": "Esta app é um guia para o jogo Zenless Zone Zero.\nO sistema de pulls é uma simulação e pode ou não estar correto.",
        "sobre_dev": "Desenvolvido por: Abzame",
    },
    "en": {
        "agentes": "Agents",
        "definicoes": "Settings",
        "pity": "Pity",
        "selecionar_agente": "Select an Agent",
        "habilidades": "Skills (Progress)",
        "prioridades": "Farming Priorities",
        "main_stats": "Discs Main Stats",
        "sub_stats": "Discs Sub-Stats",
        "set_discos": "Disc Set",
        "idioma": "Language",
        "voltar": "Back",
        "pull": "Pull",
        "pulls": "Pulls",
        "garantido": "Guaranteed",
        "perdeu_5050": "Lost 50/50 — next S-Rank guaranteed!",
        "ganhou_5050": "Won the 50/50!",
        "garantido_ativo": "⚠️ Guarantee active!",
        "historico": "History",
        "sem_historico": "No pulls yet.",
        "banner_atual": "Current Banner",
        "sem_banner": "No active banner",
        "pity_atual": "Current pity",
        "s_rank_obtido": "🎉 S-Rank obtained!",
        "a_rank": "A-Rank",
        "b_rank": "B-Rank",
        "limpar": "Clear History",
        "sobre_titulo": "About",
        "sobre_texto": "This app is a guide for the game Zenless Zone Zero.\nThe pull system is a simulation and may or may not be accurate.",
        "sobre_dev": "Developed by: Abzame",
    },
}


def main(page: ft.Page):
    page.title = "ZZZ Task Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    db_personagens = {}
    progresso_salvo = {}
    pity_dados = {"pity": 0, "garantido": False, "historico": []}
    banners = []
    agente_atual = None
    idioma_atual = "pt"

    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            db_personagens = json.load(f)

    if os.path.exists(ARQUIVO_PROGRESSO):
        with open(ARQUIVO_PROGRESSO, "r", encoding="utf-8") as f:
            progresso_salvo = json.load(f)

    if os.path.exists(ARQUIVO_PITY):
        with open(ARQUIVO_PITY, "r", encoding="utf-8") as f:
            pity_dados = json.load(f)

    if os.path.exists(ARQUIVO_BANNERS):
        with open(ARQUIVO_BANNERS, "r", encoding="utf-8") as f:
            banners = json.load(f)

    def t(chave):
        return TRADUCOES[idioma_atual].get(chave, chave)

    def traduzir_termo(texto):
        if idioma_atual == "en":
            return texto
        resultado = texto
        for en, pt in sorted(termos_pt.items(), key=lambda x: len(x[0]), reverse=True):
            resultado = resultado.replace(en, pt)
        return resultado

    def salvar_progresso():
        with open(ARQUIVO_PROGRESSO, "w", encoding="utf-8") as f:
            json.dump(progresso_salvo, f, indent=4, ensure_ascii=False)

    def salvar_pity():
        with open(ARQUIVO_PITY, "w", encoding="utf-8") as f:
            json.dump(pity_dados, f, indent=4, ensure_ascii=False)

    # ── Elementos visuais da página de detalhe ──
    img_avatar = ft.Image(src="", width=140, height=140, fit="contain", visible=False)
    txt_nome = ft.Text(value="", size=26, weight=ft.FontWeight.BOLD, color="amber")
    txt_elemento = ft.Text(value="", size=14, italic=True, color="cyan")

    col_habilidades = ft.Column()
    col_prioridades = ft.Column()
    col_main_stats = ft.Column()
    col_sub_stats = ft.Column()
    col_discos_set = ft.Column()

    def criar_secao(titulo, icone, cor_titulo, conteudo_coluna):
        return ft.Container(
            content=ft.Column([
                ft.Row([ft.Text(f"{icone} {titulo}", size=16, weight=ft.FontWeight.BOLD, color=cor_titulo)]),
                conteudo_coluna,
            ]),
            padding=10,
            border_radius=10,
            border=ft.Border(
                top=ft.BorderSide(1, "white10"), bottom=ft.BorderSide(1, "white10"),
                left=ft.BorderSide(1, "white10"), right=ft.BorderSide(1, "white10"),
            ),
            bgcolor="white05",
        )

    detalhe_col = ft.Column(scroll="adaptive", expand=True, spacing=0)

    btn_voltar = ft.TextButton(
        content=ft.Row([
            ft.Icon(ft.Icons.ARROW_BACK, size=18),
            ft.Text(""),
        ], spacing=4, tight=True),
        on_click=lambda e: mostrar_vista(0),
    )

    vista_detalhe = ft.Container(
        visible=False,
        expand=True,
        content=ft.Column([
            ft.Container(
                content=btn_voltar,
                padding=ft.Padding(left=10, top=10, right=0, bottom=0),
            ),
            detalhe_col,
        ]),
    )

    def carregar_detalhe(nome):
        nonlocal agente_atual
        agente_atual = nome
        dados = db_personagens[nome]

        if dados.get("url_imagem"):
            img_avatar.src = dados["url_imagem"]
            img_avatar.visible = True
        else:
            img_avatar.visible = False

        txt_nome.value = nome
        txt_elemento.value = traduzir_termo(dados.get("elemento", ""))

        if nome not in progresso_salvo:
            progresso_salvo[nome] = {}

        col_habilidades.controls.clear()
        for hab in dados.get("habilidades", []):
            cid = f"hab_{hab}"
            estado = progresso_salvo[nome].get(cid, False)
            def on_hab(e, c=cid, n=nome):
                progresso_salvo[n][c] = e.control.value
                salvar_progresso()
            col_habilidades.controls.append(ft.Checkbox(label=traduzir_termo(hab), value=estado, on_change=on_hab))

        col_prioridades.controls.clear()
        for prio in dados.get("prioridades", []):
            cid = f"prio_{prio}"
            estado = progresso_salvo[nome].get(cid, False)
            def on_prio(e, c=cid, n=nome):
                progresso_salvo[n][c] = e.control.value
                salvar_progresso()
            col_prioridades.controls.append(
                ft.Checkbox(label=prio, value=estado, on_change=on_prio,
                            label_style=ft.TextStyle(color="white70", size=14))
            )

        col_main_stats.controls.clear()
        for stat in dados.get("Discos Main stats", []):
            col_main_stats.controls.append(ft.Text(f"• {traduzir_termo(stat)}", size=14, color="white70"))

        col_sub_stats.controls.clear()
        if "Discos Sub-stats" in dados:
            col_sub_stats.controls.append(ft.Text(", ".join(traduzir_termo(s) for s in dados["Discos Sub-stats"]), size=14, color="white70"))

        col_discos_set.controls.clear()
        if "Discos" in dados:
            col_discos_set.controls.append(ft.Text(", ".join(dados["Discos"]), size=14, color="white70"))

        btn_voltar.content.controls[1].value = t("voltar")
        detalhe_col.controls = [
            ft.Container(padding=ft.Padding(left=20, right=20, top=0, bottom=0), content=ft.Column([
                ft.Row([img_avatar], alignment=ft.MainAxisAlignment.CENTER),
                ft.Column([txt_nome, txt_elemento], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                ft.Divider(height=20, color="amber"),
                criar_secao(t("habilidades"), "⚔️", "amber", col_habilidades),
                ft.Divider(height=8, color="transparent"),
                criar_secao(t("prioridades"), "🎯", "orange", col_prioridades),
                ft.Divider(height=8, color="transparent"),
                criar_secao(t("main_stats"), "📊", "cyan", col_main_stats),
                ft.Divider(height=8, color="transparent"),
                criar_secao(t("sub_stats"), "🔍", "purple", col_sub_stats),
                ft.Divider(height=8, color="transparent"),
                criar_secao(t("set_discos"), "💽", "green", col_discos_set),
                ft.Divider(height=20, color="transparent"),
            ])),
        ]

    # ── Vista: Lista de Agentes ──
    lista_agentes = ft.ListView(expand=True, spacing=2, padding=ft.Padding(left=16, right=16, top=10, bottom=10))

    def construir_lista():
        lista_agentes.controls.clear()
        for nome in db_personagens.keys():
            dados = db_personagens[nome]
            lista_agentes.controls.append(
                ft.ListTile(
                    leading=ft.Image(src=dados.get("url_imagem", ""), width=44, height=44, fit="contain", border_radius=22),
                    title=ft.Text(nome, weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(traduzir_termo(dados.get("elemento", "")), size=12, color="cyan"),
                    on_click=lambda e, n=nome: abrir_agente(n),
                )
            )

    construir_lista()

    vista_agentes = ft.Container(
        visible=True,
        expand=True,
        content=ft.Column([
            ft.Container(
                padding=ft.Padding(left=20, top=20, right=0, bottom=10),
                content=ft.Text(t("agentes"), size=22, weight=ft.FontWeight.BOLD, color="amber"),
            ),
            lista_agentes,
        ]),
    )

    # ── Vista: Pity ──
    def calcular_taxa(pity_count):
        if pity_count < 75:
            return 0.006
        progresso = (pity_count - 74) / (89 - 74)
        return 0.006 + progresso * (0.66 - 0.006)

    def simular_pull():
        bid = banner_selecionado["id"]
        return random.random() < calcular_taxa(pity_dados.get(bid, {}).get("pity", 0))

    def obter_rank():
        return "A" if random.random() < 0.06 else "B"

    banners_ativos = [b for b in banners if b.get("ativo")]
    banner_selecionado = banners_ativos[0] if banners_ativos else None

    # Garante entradas no pity_dados para cada banner
    # Limpa estrutura antiga se necessário
    for b in banners_ativos:
        bid = b["id"]
        if bid not in pity_dados or not isinstance(pity_dados.get(bid), dict):
            pity_dados[bid] = {"pity": 0, "garantido": False, "historico": []}
        # Garante que os campos existem
        pity_dados[bid].setdefault("pity", 0)
        pity_dados[bid].setdefault("garantido", False)
        pity_dados[bid].setdefault("historico", [])

    def dados_banner():
        return pity_dados.get(banner_selecionado["id"], {"pity": 0, "garantido": False, "historico": []})

    txt_banner_nome = ft.Text(value="", size=18, weight=ft.FontWeight.BOLD, color="amber")
    img_banner = ft.Image(src="", width=90, height=90, fit="contain", visible=False)
    txt_banner_datas = ft.Text(value="", size=12, color="white54")
    txt_pity_count = ft.Text(value="0", size=44, weight=ft.FontWeight.BOLD, color="white")
    txt_garantido_status = ft.Text(value="", size=13, color="orange")
    txt_resultado = ft.Text(value="", size=14, weight=ft.FontWeight.BOLD, color="white")
    lista_historico = ft.ListView(expand=True, spacing=2, padding=ft.Padding(left=8, right=8, top=4, bottom=4))

    # Botões de seleção de banner
    botoes_banner = ft.Row(spacing=10)

    def selecionar_banner(banner):
        nonlocal banner_selecionado
        banner_selecionado = banner
        atualizar_banner_ui()
        atualizar_vista_pity()
        page.update()

    def construir_botoes_banner():
        botoes_banner.controls.clear()
        for b in banners_ativos:
            selecionado = banner_selecionado and b["id"] == banner_selecionado["id"]
            botoes_banner.controls.append(
                ft.Button(
                    content=ft.Text(b["nome"], size=13, weight=ft.FontWeight.BOLD),
                    style=ft.ButtonStyle(
                        bgcolor="amber" if selecionado else "white12",
                        color="black" if selecionado else "white",
                    ),
                    on_click=lambda e, ban=b: selecionar_banner(ban),
                )
            )

    def atualizar_banner_ui():
        construir_botoes_banner()
        if banner_selecionado:
            txt_banner_nome.value = banner_selecionado["nome"]
            img_banner.src = banner_selecionado.get("url_imagem", "")
            img_banner.visible = True
            txt_banner_datas.value = f"{banner_selecionado.get('data_inicio', '')} → {banner_selecionado.get('data_fim', '')}"
        else:
            txt_banner_nome.value = t("sem_banner")
            img_banner.visible = False
            txt_banner_datas.value = ""

    def atualizar_vista_pity():
        d = dados_banner()
        txt_pity_count.value = str(d.get("pity", 0))
        txt_garantido_status.value = t("garantido_ativo") if d.get("garantido") else ""
        lista_historico.controls.clear()
        for item in reversed(d.get("historico", [])[-50:]):
            rank = item["rank"]
            cor = "amber" if rank == "S" else ("blue" if rank == "A" else "white38")
            icone = "⭐" if rank == "S" else ("🔵" if rank == "A" else "⚪")
            nota = f"  {item.get('nota', '')}" if item.get("nota") else ""
            lista_historico.controls.append(
                ft.Text(f"{icone} Pull #{item['numero']} — {rank}-Rank{nota}", size=13, color=cor)
            )

    atualizar_banner_ui()
    atualizar_vista_pity()

    def fechar_dialogo(dialogo):
        dialogo.open = False
        page.update()

    def fazer_pull(qtd):
        if not banner_selecionado:
            return
        bid = banner_selecionado["id"]
        d = pity_dados[bid]

        for _ in range(qtd):
            d["pity"] += 1
            numero = len(d["historico"]) + 1

            if d["pity"] >= 90 or random.random() < calcular_taxa(d["pity"]):
                if d["garantido"]:
                    nota = f"{banner_selecionado['nome']} — {t('garantido')}"
                    d["garantido"] = False
                    popup_titulo = t("s_rank_obtido")
                    popup_cor = "amber"
                else:
                    if random.random() < 0.5:
                        nota = f"{banner_selecionado['nome']} — {t('ganhou_5050')}"
                        popup_titulo = t("s_rank_obtido")
                        popup_cor = "amber"
                    else:
                        nota = t("perdeu_5050")
                        d["garantido"] = True
                        popup_titulo = "💔 50/50"
                        popup_cor = "red"
                d["historico"].append({"numero": numero, "rank": "S", "nota": nota})
                d["pity"] = 0
                txt_resultado.value = f"{t('s_rank_obtido')} {nota}"
                txt_resultado.color = "amber"

                salvar_pity()
                atualizar_vista_pity()

                dialogo = ft.AlertDialog(
                    modal=True,
                    title=ft.Text(popup_titulo, color=popup_cor, weight=ft.FontWeight.BOLD),
                    content=ft.Text(nota, size=14),
                    actions=[ft.TextButton("OK", on_click=lambda e: fechar_dialogo(dialogo))],
                    open=True,
                )
                page.overlay.append(dialogo)
                page.update()
                return
            else:
                rank = obter_rank()
                d["historico"].append({"numero": numero, "rank": rank, "nota": ""})
                txt_resultado.value = f"{t(f'{rank.lower()}_rank')} (pity: {d['pity']})"
                txt_resultado.color = "white54"

        salvar_pity()
        atualizar_vista_pity()
        page.update()

    def limpar_historico(e):
        if not banner_selecionado:
            return
        pity_dados[banner_selecionado["id"]]["historico"] = []
        txt_resultado.value = ""
        salvar_pity()
        atualizar_vista_pity()
        page.update()

    txt_pity_label = ft.Text(t("pity_atual"), size=13, color="white54")
    txt_historico_label = ft.Text(t("historico"), size=16, weight=ft.FontWeight.BOLD, color="white")
    txt_banner_label = ft.Text(t("banner_atual"), size=13, color="white54")

    def atualizar_textos_pity():
        txt_pity_label.value = t("pity_atual")
        txt_historico_label.value = t("historico")
        txt_banner_label.value = t("banner_atual")
        atualizar_vista_pity()

    vista_pity = ft.Container(
        visible=False,
        expand=True,
        content=ft.Column(
            scroll="adaptive",
            controls=[
                ft.Container(
                    padding=ft.Padding(left=20, right=20, top=20, bottom=16),
                    content=ft.Column([
                        # Seleção de banner
                        txt_banner_label,
                        ft.Divider(height=8, color="transparent"),
                        botoes_banner,
                        ft.Divider(height=10, color="transparent"),
                        ft.Row([
                            img_banner,
                            ft.Column([
                                txt_banner_nome,
                                txt_banner_datas,
                            ], spacing=4),
                        ], spacing=16),

                        ft.Divider(height=16, color="white10"),

                        # Contador pity
                        txt_pity_label,
                        ft.Row([
                            txt_pity_count,
                            ft.Text("/ 90", size=22, color="white54"),
                        ], spacing=6, vertical_alignment=ft.CrossAxisAlignment.END),
                        txt_garantido_status,

                        ft.Divider(height=8, color="transparent"),
                        txt_resultado,
                        ft.Divider(height=10, color="transparent"),

                        # Botões de pull
                        ft.Row([
                            ft.Button(
                                content=ft.Text(f"1 {t('pull')}", size=14, weight=ft.FontWeight.BOLD),
                                style=ft.ButtonStyle(bgcolor="amber", color="black"),
                                on_click=lambda e: fazer_pull(1),
                            ),
                            ft.Button(
                                content=ft.Text(f"10 {t('pulls')}", size=14, weight=ft.FontWeight.BOLD),
                                style=ft.ButtonStyle(bgcolor="orange", color="black"),
                                on_click=lambda e: fazer_pull(10),
                            ),
                        ], spacing=12),

                        ft.Divider(height=16, color="white10"),

                        # Histórico
                        ft.Row([
                            txt_historico_label,
                            ft.TextButton(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.DELETE_OUTLINE, size=16),
                                    ft.Text(t("limpar"), size=13),
                                ], spacing=4, tight=True),
                                on_click=limpar_historico,
                            ),
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Container(height=220, content=lista_historico),
                    ]),
                ),
            ]
        )
    )

    # ── Vista: Definições ──
    dd_idioma = ft.Dropdown(
        value=idioma_atual,
        width=200,
        options=[
            ft.DropdownOption(key="pt", text="🇵🇹 Português"),
            ft.DropdownOption(key="en", text="🇬🇧 English"),
        ],
        on_select=lambda e: mudar_idioma(dd_idioma.value),
    )

    txt_def_titulo = ft.Text(t("definicoes"), size=22, weight=ft.FontWeight.BOLD, color="amber")
    txt_idioma_label = ft.Text(t("idioma"), size=16, color="white70")
    txt_sobre_titulo = ft.Text(t("sobre_titulo"), size=16, weight=ft.FontWeight.BOLD, color="amber")
    txt_sobre_texto = ft.Text(t("sobre_texto"), size=13, color="white70")
    txt_sobre_dev = ft.Text(t("sobre_dev"), size=13, color="white54", italic=True)

    vista_definicoes = ft.Container(
        visible=False,
        expand=True,
        content=ft.Column([
            ft.Container(padding=ft.Padding(left=20, top=20, right=0, bottom=20), content=txt_def_titulo),
            ft.Container(
                padding=ft.Padding(left=20, right=20, top=0, bottom=0),
                content=ft.Column([
                    txt_idioma_label,
                    ft.Divider(height=8, color="transparent"),
                    dd_idioma,
                    ft.Divider(height=24, color="white10"),
                    txt_sobre_titulo,
                    ft.Divider(height=8, color="transparent"),
                    txt_sobre_texto,
                    ft.Divider(height=12, color="transparent"),
                    txt_sobre_dev,
                ]),
            ),
        ]),
    )

    # ── NavigationBar ──
    nav_bar = ft.NavigationBar(
        selected_index=0,
        on_change=lambda e: mostrar_vista(e.control.selected_index),
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.PEOPLE_OUTLINE, selected_icon=ft.Icons.PEOPLE, label=""),
            ft.NavigationBarDestination(icon=ft.Icons.STAR_OUTLINE, selected_icon=ft.Icons.STAR, label=""),
            ft.NavigationBarDestination(icon=ft.Icons.SETTINGS_OUTLINED, selected_icon=ft.Icons.SETTINGS, label=""),
        ],
    )

    def atualizar_labels():
        nav_bar.destinations[0].label = t("agentes")
        nav_bar.destinations[1].label = t("pity")
        nav_bar.destinations[2].label = t("definicoes")

    atualizar_labels()

    # ── Navegação ──
    def mostrar_vista(indice):
        vista_agentes.visible = False
        vista_detalhe.visible = False
        vista_pity.visible = False
        vista_definicoes.visible = False
        if indice == 0:
            vista_agentes.visible = True
        elif indice == 1:
            vista_pity.visible = True
        elif indice == 2:
            vista_definicoes.visible = True
        nav_bar.selected_index = indice
        page.update()

    def abrir_agente(nome):
        carregar_detalhe(nome)
        vista_agentes.visible = False
        vista_pity.visible = False
        vista_definicoes.visible = False
        vista_detalhe.visible = True
        page.update()

    def mudar_idioma(lang):
        nonlocal idioma_atual
        idioma_atual = lang
        txt_def_titulo.value = t("definicoes")
        txt_idioma_label.value = t("idioma")
        txt_sobre_titulo.value = t("sobre_titulo")
        txt_sobre_texto.value = t("sobre_texto")
        txt_sobre_dev.value = t("sobre_dev")
        atualizar_labels()
        construir_lista()
        btn_voltar.content.controls[1].value = t("voltar")
        atualizar_textos_pity()
        page.update()

    # ── Layout principal ──
    conteudo = ft.SafeArea(
        expand=True,
        content=ft.Column([
            vista_agentes,
            vista_detalhe,
            vista_pity,
            vista_definicoes,
        ]),
    )

    page.add(
        ft.Column([
            conteudo,
            nav_bar,
        ], expand=True, spacing=0)
    )


ft.run(main)
