import flet as ft
import json
import os

ARQUIVO_DADOS = "zzz_agents.json"
ARQUIVO_PROGRESSO = "progresso.json"

def main(page: ft.Page):
    # Configurações base do app
    page.title = "ZZZ Task Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.scroll = "adaptive"
    
    # Deixamos o padding geral normal, o SafeArea resolve o topo!
    page.padding = 30
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Estados do app
    db_personagens = {}
    progresso_salvo = {}
    agente_atual = None


    # Carregar Dados e Progresso
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            db_personagens = json.load(f)
    
    if os.path.exists(ARQUIVO_PROGRESSO):
        with open(ARQUIVO_PROGRESSO, "r", encoding="utf-8") as f:
            progresso_salvo = json.load(f)

    def salvar_progresso():
        with open(ARQUIVO_PROGRESSO, "w", encoding="utf-8") as f:
            json.dump(progresso_salvo, f, indent=4, ensure_ascii=False)

   # --- Elementos Visuais ---
    img_avatar = ft.Image(src="", width=140, height=140, fit="contain", visible=False)
    txt_nome = ft.Text(value="", size=26, weight=ft.FontWeight.BOLD, color="amber")
    txt_elemento = ft.Text(value="", size=14, italic=True, color="cyan")
    
    col_habilidades = ft.Column()
    col_prioridades = ft.Column()
    col_main_stats = ft.Column()
    col_sub_stats = ft.Column()
    col_discos_set = ft.Column()

    container_dados = ft.Column(visible=False, expand=True)

    def mudar_agente(e):
        nonlocal agente_atual
        if not agente_atual or agente_atual not in db_personagens:
            return

        dados = db_personagens[agente_atual]

        if dados.get("url_imagem"):
            img_avatar.src = dados["url_imagem"]
            img_avatar.visible = True
        else:
            img_avatar.visible = False

        txt_nome.value = agente_atual
        txt_elemento.value = dados.get("elemento", "")

        if agente_atual not in progresso_salvo:
            progresso_salvo[agente_atual] = {}

        # Habilidades
        col_habilidades.controls.clear()
        for hab in dados.get("habilidades", []):
            checkbox_id = f"hab_{hab}"
            estado_inicial = progresso_salvo[agente_atual].get(checkbox_id, False)
            
            def on_check_hab(e, cid=checkbox_id):
                progresso_salvo[agente_atual][cid] = e.control.value
                salvar_progresso()

            col_habilidades.controls.append(
                ft.Checkbox(label=hab, value=estado_inicial, on_change=on_check_hab)
            )

        # Prioridades
        # 2. NOVA ALTERAÇÃO: Atualizar Prioridades transformando em Checkboxes interativos
        col_prioridades.controls.clear()
        for prio in dados.get("prioridades", []):
            # Criamos um ID único adicionando o prefixo 'prio_' para guardar no JSON de progresso
            checkbox_prio_id = f"prio_{prio}"
            estado_prio_inicial = progresso_salvo[agente_atual].get(checkbox_prio_id, False)
            
            # Função para salvar quando clicas na prioridade
            def on_check_prio(e, cid=checkbox_prio_id):
                progresso_salvo[agente_atual][cid] = e.control.value
                salvar_progresso()

            # Adicionamos o Checkbox à coluna em vez do ft.Text antigo
            col_prioridades.controls.append(
                ft.Checkbox(
                    label=prio, 
                    value=estado_prio_inicial, 
                    on_change=on_check_prio,
                    label_style=ft.TextStyle(color="white70", size=14) # Mantém a cor discreta original
                )
            )

        # Main Stats
        col_main_stats.controls.clear()
        for stat in dados.get("Discos Main stats", []):
            col_main_stats.controls.append(ft.Text(f"• {stat}", size=14, color="white70"))

        # Sub-Stats
        col_sub_stats.controls.clear()
        if "Discos Sub-stats" in dados:
            sub_linha = ", ".join(dados["Discos Sub-stats"])
            col_sub_stats.controls.append(ft.Text(sub_linha, size=14, color="white70"))

        # Set de Discos
        col_discos_set.controls.clear()
        if "Discos" in dados:
            discos_linha = ", ".join(dados["Discos"])
            col_discos_set.controls.append(ft.Text(discos_linha, size=14, color="white70"))

        container_dados.visible = True
        page.update()

    # Dropdown adaptável
    # Substituto perfeito: Abre sempre para baixo como uma pequena lista suspensa
    dropdown_agentes = ft.PopupMenuButton(
        content=ft.Text("Selecionar Agente", size=16, weight=ft.FontWeight.BOLD, color="white"),
        items=[
            ft.PopupMenuItem(
                content=ft.Text(nome), # CORREÇÃO: Usamos content=ft.Text() em vez de text=nome
                on_click=lambda e, n=nome: selecionar_agente_popup(n)
            ) for nome in db_personagens.keys()
        ],
    )

    # Função para processar a escolha do Menu Suspenso
    def selecionar_agente_popup(nome_selecionado):
        nonlocal agente_atual
        agente_atual = nome_selecionado
        
        # Atualiza o texto visual do botão principal
        dropdown_agentes.content = ft.Text(f"Agente: {agente_atual}", size=16, weight=ft.FontWeight.BOLD, color="amber")
        
        # Simula o evento para a tua função original 'mudar_agente' rodar sem perceber a diferença
        class EventoSimulado:
            def __init__(self):
                self.control = dropdown_agentes
        
        mudar_agente(EventoSimulado())

    def criar_secao(titulo, icone, cor_titulo, conteudo_coluna):
        return ft.Container(
            content=ft.Column([
                ft.Row([ft.Text(f"{icone} {titulo}", size=16, weight=ft.FontWeight.BOLD, color=cor_titulo)]),
                conteudo_coluna
            ]),
            padding=10,
            border_radius=10,
            border=ft.Border(
                top=ft.BorderSide(1, "white10"), bottom=ft.BorderSide(1, "white10"),
                left=ft.BorderSide(1, "white10"), right=ft.BorderSide(1, "white10")
            ),
            bgcolor="white05"
        )

    container_dados.controls = [
        ft.Row([img_avatar], alignment=ft.MainAxisAlignment.CENTER),
        ft.Column([txt_nome, txt_elemento], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
        ft.Divider(height=30, color="amber"),
        
        criar_secao("Habilidades (Progresso)", "⚔️", "amber", col_habilidades),
        ft.Divider(height=10, color="transparent"),
        criar_secao("Prioridades de Cultivo", "🎯", "orange", col_prioridades),
        ft.Divider(height=8, color="transparent"),
        criar_secao("Discos Main Stats", "📊", "cyan", col_main_stats),
        ft.Divider(height=10, color="transparent"),
        criar_secao("Discos Sub-Stats", "🔍", "purple", col_sub_stats),
        ft.Divider(height=10, color="transparent"),
        criar_secao("Set de Discos", "💽", "green", col_discos_set),
    ]
# --- ESTRUTURA MOBILE CORRETA ---
    # 1. Criamos a SafeArea pura (sem argumentos de margem que causem erros)
    conteudo_protegido = ft.SafeArea(
        content=ft.Container(
            # 2. Usamos o Container para dar o espaçamento de segurança que queres
            padding=5, 
            content=ft.Column([
                ft.Row([dropdown_agentes], alignment=ft.MainAxisAlignment.CENTER),
                ft.Divider(height=30, color="transparent"),
                container_dados
            ])
        )
    )

    # Adiciona a SafeArea estruturada à página
    page.add(conteudo_protegido)


ft.run(main)