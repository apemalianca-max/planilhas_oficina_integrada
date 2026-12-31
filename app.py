import traceback
import streamlit as st

try:
    # --- O SEU CÓDIGO ORIGINAL COMEÇA AQUI ---
    import hashlib
    import html
    import json
    import re
    import secrets
    import unicodedata
    import uuid
    from datetime import date, datetime, timedelta
    from functools import lru_cache
    from pathlib import Path
    from urllib.parse import quote, urlsplit
    import pandas as pd
    from sqlalchemy import create_engine, text
    from sqlalchemy.exc import IntegrityError, SQLAlchemyError

    # (Pode colar o resto do seu código original logo abaixo disto)

except Exception as e:
    st.error("⚠️ ERRO CRÍTICO NO ARRANQUE DO APLICATIVO:")
    st.code(traceback.format_exc())
    st.stop()

TITULO = "Auto Peças & Mecânica Aliança"
CNPJ_NUMERO = "29027383000173"
ENDERECO_EMPRESA = "Rua Carajás, Qd. 54, Lt. 01, S/N, Centro"
TELEFONE_NUMERO = "6136122894"
MULTA_MORATORIA = 0.02
JUROS_MORA_MES = 0.01
LOGO = Path(__file__).resolve().parent / "logo_alianca.jpg"


def mostrar_logo(largura: int = 180) -> None:
    st.image(LOGO, width=largura, alt="Logo Auto Peças e Mecânica Aliança")


def estilo_login() -> None:
    st.html(
        """
        <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stBottom"] {
          background: #021524;
        }
        [data-testid="stHeader"] { background: #021524; }
        [data-testid="stDecoration"] { display: none; }
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3 {
          color: #f7fbff;
          text-align: center;
        }
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p {
          color: #d5e4ee;
          text-align: center;
        }
        [data-testid="stMain"] [data-testid="stImage"] {
          display: flex;
          justify-content: center;
        }
        [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
        [data-testid="stMain"] label {
          color: #f7fbff;
        }
        [data-testid="stMain"] input {
          background: #f4f8fb;
          color: #021524;
          border: 1px solid #7ad7f0;
          caret-color: #021524;
        }
        [data-testid="stMain"] [data-testid="stForm"] {
          border-color: #1d4d66;
        }
        </style>
        """
    )


def estilo_responsivo() -> None:
    st.html(
        """
        <style>
        [data-testid="stElementToolbar"] {
          display: none !important;
        }
        .st-key-menu_navegacao [data-testid="stElementContainer"],
        .st-key-menu_next [data-testid="stElementContainer"] {
          flex: 1 1 9rem;
          min-width: 0;
        }
        .st-key-menu_navegacao button,
        .st-key-menu_next button {
          width: 100%;
          min-width: 0;
          white-space: normal;
          overflow-wrap: anywhere;
        }
        @media (min-width: 769px) and (max-width: 1024px) {
          [data-testid="stMainBlockContainer"] {
            padding-left: 1.25rem !important;
            padding-right: 1.25rem !important;
          }
          [data-testid="stHorizontalBlock"]:not(.st-key-menu_navegacao):not(.st-key-menu_next):not(.st-key-menu_modulos) {
            flex-wrap: wrap !important;
            align-items: stretch !important;
          }
          [data-testid="stHorizontalBlock"]:not(.st-key-menu_navegacao):not(.st-key-menu_next):not(.st-key-menu_modulos) > div {
            flex: 1 1 calc(50% - 0.5rem) !important;
            width: calc(50% - 0.5rem) !important;
            min-width: 0 !important;
          }
        }
        @media (max-width: 768px) {
          html, body {
            overflow-x: hidden;
          }
          [data-testid="stAppViewContainer"],
          [data-testid="stMain"],
          [data-testid="stMainBlockContainer"] {
            max-width: 100vw;
            overflow-x: hidden;
          }
          [data-testid="stMainBlockContainer"] {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
          }
          [data-testid="stMain"] h1 {
            font-size: 1.35rem !important;
            line-height: 1.25 !important;
            text-wrap: balance;
          }
          [data-testid="stMain"] h2 {
            font-size: 1.12rem !important;
            line-height: 1.3 !important;
          }
          [data-testid="stMain"] h3 {
            font-size: 1rem !important;
          }
          [data-testid="stMetricValue"] {
            font-size: 1.25rem !important;
          }
          [data-testid="stImage"] img {
            max-width: 100% !important;
            height: auto !important;
          }
          [data-testid="stHorizontalBlock"],
          [data-testid="stColumn"],
          [data-testid="stVerticalBlock"] {
            min-width: 0 !important;
            max-width: 100% !important;
          }
          [data-testid="stHorizontalBlock"]:not(.st-key-menu_navegacao):not(.st-key-menu_next):not(.st-key-menu_modulos) {
            flex-direction: column !important;
            align-items: stretch !important;
          }
          [data-testid="stHorizontalBlock"]:not(.st-key-menu_navegacao):not(.st-key-menu_next):not(.st-key-menu_modulos) > div {
            width: 100% !important;
            flex: 1 1 auto !important;
          }
          button, [data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button,
          [data-testid="stDownloadButton"] button, [data-testid="stLinkButton"] a,
          [data-testid="stPopover"] > button, [data-baseweb="button"] {
            min-height: 44px !important;
            min-width: 44px;
          }
          input, textarea, select, [data-baseweb="input"] input, [data-baseweb="textarea"] textarea {
            font-size: 16px !important;
          }
          [data-testid="stTextInput"] input,
          [data-testid="stNumberInput"] input,
          [data-testid="stDateInput"] input,
          [data-testid="stSelectbox"] [data-baseweb="select"] > div,
          [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
            min-height: 44px !important;
          }
          [data-testid="stCheckbox"] label,
          [data-testid="stRadio"] label {
            min-height: 44px;
            display: flex;
            align-items: center;
          }
          [data-testid="stDataFrame"],
          [data-testid="stDataFrameResizable"],
          [data-testid="stDataEditor"] {
            width: 100% !important;
            max-width: 100% !important;
          }
          [data-testid="stDialog"] {
            align-items: flex-end;
          }
          [data-testid="stDialog"] > div,
          [role="dialog"] {
            width: calc(100vw - 0.75rem) !important;
            max-width: calc(100vw - 0.75rem) !important;
            max-height: calc(100dvh - 0.75rem) !important;
            margin: 0.35rem auto !important;
            overflow: auto !important;
          }
          [data-testid="stSidebar"] button {
            min-height: 44px !important;
          }
          [data-testid="stSidebarCollapsedControl"] button,
          [data-testid="stExpandSidebarButton"] button {
            width: 44px !important;
            height: 44px !important;
            min-height: 44px !important;
          }
          .st-key-menu_modulos [data-testid="stHorizontalBlock"],
          .st-key-menu_next [data-testid="stHorizontalBlock"],
          .st-key-menu_navegacao [data-testid="stHorizontalBlock"] {
            flex-direction: row !important;
          }
          .st-key-menu_modulos,
          .st-key-menu_modulos [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            width: 100% !important;
          }
          .st-key-menu_modulos [data-testid="stElementContainer"] {
            flex: 1 1 100% !important;
            width: 100% !important;
          }
          .st-key-menu_modulos button {
            min-width: 0 !important;
            width: 100% !important;
            min-height: 48px !important;
          }
          .st-key-menu_navegacao,
          .st-key-menu_next {
            position: sticky;
            top: 0.25rem;
            max-width: 100%;
            overflow: visible;
          }
          .st-key-menu_next [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            justify-content: flex-start !important;
            row-gap: 0.4rem !important;
          }
          .st-key-menu_next [data-testid="stHorizontalBlock"] > div {
            width: auto !important;
            flex: 0 0 auto !important;
          }
          .st-key-menu_navegacao,
          .st-key-menu_navegacao[data-testid="stHorizontalBlock"] {
            flex-direction: row !important;
            flex-wrap: wrap !important;
            justify-content: flex-start !important;
            width: 100% !important;
          }
          .st-key-menu_navegacao > div,
          .st-key-menu_next [data-testid="stHorizontalBlock"] > div {
            width: calc(50% - 0.4rem) !important;
            flex: 1 1 calc(50% - 0.4rem) !important;
          }
          .st-key-menu_next button,
          .st-key-menu_navegacao button {
            min-height: 44px !important;
            width: 100% !important;
            white-space: normal !important;
            overflow-wrap: anywhere;
          }
          [data-testid="stDownloadButton"] button,
          [data-testid="stFormSubmitButton"] button {
            width: 100% !important;
          }
        }
        @media (max-width: 380px) {
          .st-key-menu_navegacao > div,
          .st-key-menu_next [data-testid="stHorizontalBlock"] > div {
            width: 100% !important;
            flex-basis: 100% !important;
          }
        }
        @media print {
          @page { margin: 12mm; }
          html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background: #fff !important;
            color: #000 !important;
            overflow: visible !important;
          }
          [data-testid="stHeader"], [data-testid="stSidebar"],
          [data-testid="stSidebarCollapsedControl"], [data-testid="stToolbar"],
          [data-testid="stStatusWidget"], [data-testid="stDecoration"],
          [data-testid="stBottom"], [data-testid="stElementToolbar"],
          .barra-superior, .st-key-menu_navegacao, .st-key-menu_next,
          .st-key-menu_modulos, [data-testid="stForm"],
          [data-testid="stButton"], [data-testid="stDownloadButton"],
          [data-testid="stFormSubmitButton"], [data-testid="stLinkButton"],
          [data-testid="stPopover"], [data-testid="stSelectbox"],
          [data-testid="stTextInput"], [data-testid="stNumberInput"],
          [data-testid="stDateInput"], [data-testid="stMultiSelect"],
          [data-testid="stCheckbox"], [data-testid="stRadio"] {
            display: none !important;
          }
          [data-testid="stMainBlockContainer"] {
            max-width: none !important;
            padding: 0 !important;
          }
          [data-testid="stHorizontalBlock"], [data-testid="stColumn"],
          [data-testid="stDataFrame"], [data-testid="stDataEditor"] {
            overflow: visible !important;
            max-width: none !important;
          }
          [data-testid="stDataFrame"], [data-testid="stDataEditor"],
          [data-testid="stMetric"] {
            break-inside: avoid;
          }
          [data-testid="stMetricValue"] {
            font-size: 12pt !important;
          }
          h1, h2, h3, p, label {
            color: #000 !important;
          }
          * {
            -webkit-print-color-adjust: economy !important;
            print-color-adjust: economy !important;
          }
        }
        </style>
        """
    )
    st.html(
        """
        <script>
        (function () {
          if (window.__traduzirPainel) window.__traduzirPainel.disconnect();
          document.documentElement.lang = "pt-BR";
          const mapa = {
            "Sort ascending": "Ordem crescente",
            "Sort descending": "Ordem decrescente",
            "Autosize": "Ajustar largura",
            "Pin column": "Fixar coluna",
            "Unpin column": "Desafixar coluna",
            "Hide column": "Ocultar coluna",
            "Statistics": "Estatísticas",
            "Format": "Formato",
            "Copy column name": "Copiar nome da coluna",
            "Dataframe column menu": "Menu da coluna",
            "Automatic": "Automático",
            "Localized": "Local",
            "Plain": "Simples",
            "Compact": "Compacto",
            "Dollar": "Dólar",
            "Yen": "Iene",
            "Percent": "Porcentagem",
            "Scientific": "Científico",
            "Accounting": "Contábil",
            "Duration": "Duração",
            "Distance": "Distância",
            "Calendar": "Calendário",
            "Values": "Valores",
            "Empty": "Vazios",
            "Distinct": "Distintos",
            "Average": "Média",
            "Standard deviation": "Desvio padrão",
            "Minimum": "Mínimo",
            "Maximum": "Máximo",
            "25th percentile": "1º quartil",
            "Median": "Mediana",
            "75th percentile": "3º quartil",
            "Sum": "Soma",
            "Minimum length": "Menor tamanho",
            "Maximum length": "Maior tamanho",
            "Average length": "Tamanho médio",
            "Show/hide columns": "Mostrar ou ocultar colunas",
            "Download as CSV": "Baixar CSV",
            "Search": "Pesquisar",
            "Fullscreen": "Tela cheia",
            "Choose an option": "Escolha uma opção",
            "Choose options": "Escolha as opções",
            "Choose or add an option": "Escolha ou acrescente uma opção",
            "No results": "Nenhum resultado",
            "No options": "Nenhuma opção",
            "Clear all": "Limpar tudo",
            "Open": "Abrir",
            "Type to search": "Digite para pesquisar",
            "Select...": "Selecione...",
            "Press Enter to apply": "Pressione Enter para aplicar",
            "Press Enter to submit form": "Pressione Enter para enviar",
            "Press Ctrl+Enter to apply": "Pressione Ctrl+Enter para aplicar",
            "Press Ctrl+Enter to submit form": "Pressione Ctrl+Enter para enviar",
            "Press ⌘+Enter to apply": "Pressione ⌘+Enter para aplicar",
            "Press ⌘+Enter to submit form": "Pressione ⌘+Enter para enviar"
          };
          const seletor = [
            "[data-testid='stDataFrameColumnMenu']",
            ".stDataFrameStatisticsMenu",
            ".stDataFrameColumnFormattingMenu",
            "[data-testid='stElementToolbar']",
            "[data-testid='InputInstructions']",
            "[data-testid='stSelectbox']",
            "[data-testid='stMultiSelect']",
            "[data-baseweb='popover']",
            "[data-baseweb='menu']",
            "[data-baseweb='calendar']"
          ].join(",");
          function traduzir(el) {
            const andar = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
            let no;
            while ((no = andar.nextNode())) {
              const limpo = no.nodeValue.trim();
              if (mapa[limpo]) no.nodeValue = no.nodeValue.replace(limpo, mapa[limpo]);
            }
            const ajustar = (item) => {
              ["title", "aria-label"].forEach((attr) => {
                const valor = item.getAttribute(attr);
                if (valor && mapa[valor]) item.setAttribute(attr, mapa[valor]);
              });
            };
            if (el.matches) ajustar(el);
            el.querySelectorAll("[title], [aria-label]").forEach(ajustar);
          }
          let pendente = false;
          function aplicar() {
            pendente = false;
            document.querySelectorAll(seletor).forEach(traduzir);
          }
          function agendar() {
            if (pendente) return;
            pendente = true;
            requestAnimationFrame(aplicar);
          }
          agendar();
          window.__traduzirPainel = new MutationObserver(agendar);
          window.__traduzirPainel.observe(document.body, {childList: true, subtree: true, characterData: true});
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )

ABA_GERAL = "Visão geral"
ABA_OS = "Ordens de Serviço"
ABA_DOSSIE = "Dossiê Completo por Placa"
ABA_FIN = "Financeiro"
ABA_CLI = "Clientes"
ABA_NF = "Notas Fiscais (NFS-e)"
ABA_USUARIOS = "Usuários"
ABA_LOG = "Log"
ABA_CRUZ = "Cruzamento"
ABAS = [ABA_GERAL, ABA_OS, ABA_DOSSIE, ABA_FIN, ABA_CLI, ABA_NF]
ABA_RECEBER = "Contas a receber"
ABA_PAGAR = "Contas a pagar"
CHAVES_MENU = {
    ABA_GERAL: "nav_visao",
    ABA_OS: "nav_os",
    ABA_DOSSIE: "nav_dossie",
    ABA_FIN: "nav_financeiro",
    ABA_CLI: "nav_clientes",
    ABA_NF: "nav_notas",
    ABA_USUARIOS: "nav_usuarios",
    ABA_LOG: "nav_log",
    ABA_CRUZ: "nav_cruzamento",
    ABA_RECEBER: "nav_receber",
    ABA_PAGAR: "nav_pagar",
}

OS_RESUMO_COLS = [
    "id_os",
    "nome_cliente",
    "placa",
    "veiculo",
    "km",
    "data_entrada",
    "situacao",
]
OS_RESUMO_NOMES = {
    "id_os": "Número da O.S.",
    "nome_cliente": "Cliente",
    "placa": "Placa",
    "veiculo": "Veículo",
    "km": "Km",
    "data_entrada": "Data de Entrada",
    "situacao": "Situação",
}
OS_DETALHE_COLS = [
    "descricao",
    "mecanico",
    "quantidade",
    "valor_unitario",
    "valor_total",
]
OS_DETALHE_NOMES = {
    "descricao": "Descrição",
    "mecanico": "Mecânico",
    "quantidade": "Quantidade",
    "valor_unitario": "Valor unitário",
    "valor_total": "Total",
}
FIN_COLS = [
    "os",
    "nome",
    "quitado",
    "vencimento",
    "valor",
    "valor_pago",
    "tipo",
    "forma_pagamento",
    "parcela",
    "dt_pagamento",
    "descricao",
    "obs_conta",
    "desconto",
    "data_lancamento",
    "emissao",
    "departamento",
    "documento",
    "conta",
]
ABERTAS_COLS = [
    "id",
    "os",
    "nome",
    "quitado",
    "vencimento",
    "dias_vencidos",
    "valor",
    "valor_pago",
    "saldo",
    "dt_pagamento",
    "obs_conta",
    "forma_pagamento",
    "parcela",
    "descricao",
]
CAMPOS_BAIXA = ["quitado", "valor_pago", "dt_pagamento", "obs_conta"]
DIAS_EDICAO_BAIXA = 7
NF_COLS = [
    "numero_nf",
    "id_nf",
    "nome_cliente",
    "id_cliente",
    "placa",
    "tipo_nf",
    "ref_nf",
    "ref_id",
    "data_cadastro",
    "status_nf",
    "motivo_nf",
    "date_recebimento_status",
    "pdf_nf",
    "xml_nf",
]
MONEY_COLS = {
    "valor",
    "valor_pago",
    "saldo",
    "desconto",
    "valor_unitario",
    "valor_total",
    "total_itens",
    "orc_desconto",
    "Valor unitário",
    "Total",
}
DATE_COLS = {
    "data_entrada",
    "Data de Entrada",
    "data_saida",
    "prev_atend_data",
    "previsao_atend_data",
    "vencimento",
    "dt_pagamento",
    "data_lancamento",
    "emissao",
    "data_cadastro",
    "date_recebimento_status",
    "importado_em",
}
SITUACAO_SQL = (
    "CASE WHEN situacao LIKE 'AGUARDANDO APROVA%' "
    "THEN 'AGUARDANDO APROVAÇÃO' ELSE situacao END"
)
ABERTO_SQL = "tipo = 'Receita' AND lower(IFNULL(quitado, '')) <> 'sim'"


def brl(value) -> str:
    if value is None or pd.isna(value):
        return "R$ 0,00"
    text = f"{float(value):,.2f}"
    text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {text}"


def inteiro(value) -> str:
    if value is None or pd.isna(value):
        return "0"
    return f"{int(value):,}".replace(",", ".")


_ACENTOS = "áàâãäåéèêëíìîïóòôõöúùûüýÿçñ"
_SEM_ACENTO = "aaaaaaeeeeiiiiooooouuuuyycn"


def sem_acento(texto: str) -> str:
    base = unicodedata.normalize("NFD", str(texto).casefold())
    sem_marca = "".join(caractere for caractere in base if unicodedata.category(caractere) != "Mn")
    return sem_marca.translate(str.maketrans(_ACENTOS, _SEM_ACENTO))


def like(text: str) -> str:
    escaped = sem_acento(text).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def comparar_busca(expressao: str) -> str:
    return (
        "translate(lower(COALESCE(CAST("
        + expressao
        + " AS TEXT), '')), '"
        + _ACENTOS
        + "', '"
        + _SEM_ACENTO
        + "') LIKE ? ESCAPE '\\'"
    )


def comparar_compacto(expressao: str) -> str:
    return (
        "translate(lower(COALESCE(CAST("
        + expressao
        + " AS TEXT), '')), '"
        + _ACENTOS
        + "-./ #', '"
        + _SEM_ACENTO
        + "') LIKE ? ESCAPE '\\'"
    )


def _compacto_busca(texto: str) -> str:
    return "".join(caractere for caractere in sem_acento(texto) if caractere.isalnum())


def _parece_placa(texto: str) -> bool:
    compacto = _compacto_busca(texto)
    return len(compacto) >= 5 and any(c.isalpha() for c in compacto) and any(c.isdigit() for c in compacto)


_RE_VALOR = re.compile(
    r"r\$\s*\d{1,3}(?:\.\d{3})+,\d{1,2}"
    r"|r\$\s*\d+,\d{1,2}"
    r"|r\$\s*\d+\.\d{1,2}"
    r"|\d{1,3}(?:\.\d{3})+,\d{1,2}"
    r"|\d+,\d{1,2}"
    r"|\d+\.\d{1,2}"
)


def _valor_busca(texto: str) -> float | None:
    limpo = re.sub(r"\s+", "", sem_acento(texto).replace("r$", ""))
    if not limpo:
        return None
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d{1,2}", limpo) or re.fullmatch(r"\d+,\d{1,2}", limpo):
        return round(float(limpo.replace(".", "").replace(",", ".")), 2)
    if re.fullmatch(r"\d+\.\d{1,2}", limpo):
        return round(float(limpo), 2)
    if re.fullmatch(r"\d+", limpo):
        return float(limpo)
    return None


def contem_termo(serie: pd.Series, termo: str) -> pd.Series:
    alvo = sem_acento(termo.strip())
    if not alvo:
        return pd.Series(False, index=serie.index)
    return serie.fillna("").astype(str).map(sem_acento).str.contains(alvo, regex=False)


def numero_exato_busca(texto: str) -> str:
    bruto = (texto or "").strip()
    if not bruto:
        return ""
    limpo = re.sub(r"[\s.#-]", "", bruto)
    if limpo.isdigit():
        return str(int(limpo))
    return ""


def numeros_de_nota(texto: str) -> list[str]:
    vistos: list[str] = []
    for pedaco in re.findall(r"\d{3,}", texto or ""):
        numero = str(int(pedaco))
        if numero != "0" and numero not in vistos:
            vistos.append(numero)
        if len(vistos) >= 4:
            break
    return vistos


def _expr_nota(expressao: str) -> str:
    return (
        "NULLIF(ltrim(regexp_replace(COALESCE(CAST("
        + expressao
        + " AS TEXT), ''), '[^0-9]', '', 'g'), '0'), '')"
    )


def _sql_notas_os_oficina(coluna_os: str) -> tuple[str, int]:
    nota_d = _expr_nota("dnf.nota_fiscal")
    nota_v = _expr_nota("vnf.nota")
    return (
        "("
        "EXISTS (SELECT 1 FROM oficina_nfse nfs "
        "WHERE lower(COALESCE(nfs.ref_nf, '')) = 'os' AND nfs.numero_nf > 0 "
        f"AND ltrim(CAST(nfs.ref_id AS TEXT), '0') = ltrim(CAST({coluna_os} AS TEXT), '0') "
        "AND ltrim(CAST(nfs.numero_nf AS TEXT), '0') = ?) "
        "OR EXISTS (SELECT 1 FROM next_pedido_detalhe dnf "
        "LEFT JOIN next_venda_item vnf "
        "ON ltrim(COALESCE(vnf.codvenda, ''), '0') = ltrim(COALESCE(dnf.codvenda, ''), '0') "
        f"WHERE ltrim(COALESCE(dnf.os_oficina, ''), '0') = ltrim(CAST({coluna_os} AS TEXT), '0') "
        f"AND ({nota_d} = ? OR {nota_v} = ?))"
        ")",
        3,
    )


def _sql_notas_os_next(coluna: str) -> tuple[str, int]:
    nota_d = _expr_nota("dnf.nota_fiscal")
    nota_v = _expr_nota("vnf.nota")
    nota_s = _expr_nota("snf.nota")
    return (
        "("
        "EXISTS (SELECT 1 FROM next_pedido_detalhe dnf "
        "LEFT JOIN next_venda_item vnf "
        "ON ltrim(COALESCE(vnf.codvenda, ''), '0') = ltrim(COALESCE(dnf.codvenda, ''), '0') "
        f"WHERE ltrim(COALESCE(dnf.codos, ''), '0') = ltrim(CAST({coluna} AS TEXT), '0') "
        f"AND ({nota_d} = ? OR {nota_v} = ?)) "
        "OR EXISTS (SELECT 1 FROM next_nf_saida snf "
        "JOIN next_pedido_detalhe dnf "
        "ON ltrim(COALESCE(dnf.codorcamento, ''), '0') = ltrim(COALESCE(snf.orcamento, ''), '0') "
        f"WHERE ltrim(COALESCE(dnf.codos, ''), '0') = ltrim(CAST({coluna} AS TEXT), '0') "
        f"AND {nota_s} = ?) "
        "OR EXISTS (SELECT 1 FROM oficina_nfse nfs "
        "JOIN next_pedido_detalhe dnf "
        "ON ltrim(COALESCE(dnf.os_oficina, ''), '0') = ltrim(CAST(nfs.ref_id AS TEXT), '0') "
        "WHERE lower(COALESCE(nfs.ref_nf, '')) = 'os' AND nfs.numero_nf > 0 "
        f"AND ltrim(COALESCE(dnf.codos, ''), '0') = ltrim(CAST({coluna} AS TEXT), '0') "
        "AND ltrim(CAST(nfs.numero_nf AS TEXT), '0') = ?)"
        ")",
        4,
    )


def _sql_notas_pedido(coluna_venda: str) -> tuple[str, int]:
    nota_d = _expr_nota("dnf.nota_fiscal")
    nota_item = _expr_nota("v.nota")
    return (
        "("
        f"{nota_item} = ? "
        "OR EXISTS (SELECT 1 FROM next_pedido_detalhe dnf "
        f"WHERE ltrim(COALESCE(dnf.codvenda, ''), '0') = ltrim(COALESCE({coluna_venda}, ''), '0') "
        f"AND {nota_d} = ?) "
        "OR EXISTS (SELECT 1 FROM oficina_nfse nfs "
        "JOIN next_pedido_detalhe dnf "
        "ON ltrim(COALESCE(dnf.os_oficina, ''), '0') = ltrim(CAST(nfs.ref_id AS TEXT), '0') "
        "WHERE lower(COALESCE(nfs.ref_nf, '')) = 'os' AND nfs.numero_nf > 0 "
        f"AND ltrim(COALESCE(dnf.codvenda, ''), '0') = ltrim(COALESCE({coluna_venda}, ''), '0') "
        "AND ltrim(CAST(nfs.numero_nf AS TEXT), '0') = ?)"
        ")",
        3,
    )


def _sql_notas_detalhe(alias: str = "d") -> tuple[str, int]:
    nota_d = _expr_nota(f"{alias}.nota_fiscal")
    nota_v = _expr_nota("vnf.nota")
    nota_s = _expr_nota("snf.nota")
    return (
        "("
        f"{nota_d} = ? "
        "OR EXISTS (SELECT 1 FROM next_venda_item vnf "
        f"WHERE ltrim(COALESCE(vnf.codvenda, ''), '0') = ltrim(COALESCE({alias}.codvenda, ''), '0') "
        f"AND {nota_v} = ?) "
        "OR EXISTS (SELECT 1 FROM next_nf_saida snf "
        f"WHERE ltrim(COALESCE(snf.orcamento, ''), '0') = ltrim(COALESCE({alias}.codorcamento, ''), '0') "
        f"AND {nota_s} = ?) "
        "OR EXISTS (SELECT 1 FROM oficina_nfse nfs "
        "WHERE lower(COALESCE(nfs.ref_nf, '')) = 'os' AND nfs.numero_nf > 0 "
        f"AND ltrim(CAST(nfs.ref_id AS TEXT), '0') = ltrim(COALESCE({alias}.os_oficina, ''), '0') "
        "AND ltrim(CAST(nfs.numero_nf AS TEXT), '0') = ?)"
        ")",
        4,
    )


def _sql_notas_orcamento(coluna: str) -> tuple[str, int]:
    nota_d = _expr_nota("dnf.nota_fiscal")
    nota_s = _expr_nota("snf.nota")
    return (
        "("
        "EXISTS (SELECT 1 FROM next_nf_saida snf "
        f"WHERE ltrim(COALESCE(snf.orcamento, ''), '0') = ltrim(CAST({coluna} AS TEXT), '0') "
        f"AND {nota_s} = ?) "
        "OR EXISTS (SELECT 1 FROM next_pedido_detalhe dnf "
        f"WHERE ltrim(COALESCE(dnf.codorcamento, ''), '0') = ltrim(CAST({coluna} AS TEXT), '0') "
        f"AND {nota_d} = ?) "
        "OR EXISTS (SELECT 1 FROM oficina_nfse nfs "
        "JOIN next_pedido_detalhe dnf "
        "ON ltrim(COALESCE(dnf.os_oficina, ''), '0') = ltrim(CAST(nfs.ref_id AS TEXT), '0') "
        "WHERE lower(COALESCE(nfs.ref_nf, '')) = 'os' AND nfs.numero_nf > 0 "
        f"AND ltrim(COALESCE(dnf.codorcamento, ''), '0') = ltrim(CAST({coluna} AS TEXT), '0') "
        "AND ltrim(CAST(nfs.numero_nf AS TEXT), '0') = ?)"
        ")",
        3,
    )


def _sql_notas_lancamento() -> tuple[str, int]:
    nota_d = _expr_nota("dnf.nota_fiscal")
    nota_v = _expr_nota("vnf.nota")
    return (
        "("
        "EXISTS (SELECT 1 FROM next_pedido_detalhe dnf "
        "LEFT JOIN next_venda_item vnf "
        "ON ltrim(COALESCE(vnf.codvenda, ''), '0') = ltrim(COALESCE(dnf.codvenda, ''), '0') "
        f"WHERE ltrim(COALESCE(dnf.codvenda, ''), '0') = {_PEDIDO_NO_HISTORICO} "
        f"AND ({nota_d} = ? OR {nota_v} = ?)) "
        "OR EXISTS (SELECT 1 FROM oficina_nfse nfs "
        "JOIN next_pedido_detalhe dnf "
        "ON ltrim(COALESCE(dnf.os_oficina, ''), '0') = ltrim(CAST(nfs.ref_id AS TEXT), '0') "
        "WHERE lower(COALESCE(nfs.ref_nf, '')) = 'os' AND nfs.numero_nf > 0 "
        f"AND ltrim(COALESCE(dnf.codvenda, ''), '0') = {_PEDIDO_NO_HISTORICO} "
        "AND ltrim(CAST(nfs.numero_nf AS TEXT), '0') = ?) "
        "OR ltrim(split_part(COALESCE(duplicata, ''), '/', 1), '0') = ?"
        ")",
        4,
    )


def anexar_busca_nota(partes: list, params: list, texto: str, consulta) -> None:
    sql, quantidade = consulta
    for numero in numeros_de_nota(texto):
        partes.append(sql)
        params.extend([numero] * quantidade)


def _query_chaves(sql: str, chaves: list[str]) -> pd.DataFrame:
    unicos: list[str] = []
    for valor in chaves:
        chave = _chave_numero(valor)
        if chave and chave not in unicos:
            unicos.append(chave)
    if not unicos:
        return pd.DataFrame()
    vezes = sql.count("{marcas}")
    frames = []
    for inicio in range(0, len(unicos), 400):
        lote = unicos[inicio : inicio + 400]
        marcas = ", ".join("?" for _ in lote)
        frames.append(query(sql.replace("{marcas}", marcas), tuple(lote * vezes)))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def _guardar_nota(mapa: dict[str, list], chave, tipo: str, numero) -> None:
    codigo = _chave_numero(chave)
    nota = _chave_numero(numero)
    if not codigo or not nota:
        return
    par = (tipo, nota)
    lista = mapa.setdefault(codigo, [])
    if par not in lista:
        lista.append(par)


def _texto_notas(pares: list[tuple[str, str]] | None) -> str:
    if not pares:
        return ""
    vistos = []
    for tipo, numero in pares:
        rotulo = f"{tipo} {numero}"
        if rotulo not in vistos:
            vistos.append(rotulo)
    return " · ".join(vistos)


def _mapa_de_frame(frame: pd.DataFrame) -> dict[str, str]:
    mapa: dict[str, list] = {}
    if frame is None or frame.empty:
        return {}
    for linha in frame.itertuples(index=False):
        _guardar_nota(mapa, linha.chave, str(linha.tipo), linha.numero)
    return {chave: _texto_notas(pares) for chave, pares in mapa.items()}


def mapa_notas_os_oficina(numeros: list[str]) -> dict[str, str]:
    nfs = _query_chaves(
        """
        SELECT ltrim(CAST(ref_id AS TEXT), '0') AS chave, 'NFS-e' AS tipo,
               ltrim(CAST(numero_nf AS TEXT), '0') AS numero
        FROM oficina_nfse
        WHERE numero_nf > 0
          AND lower(COALESCE(ref_nf, '')) = 'os'
          AND ltrim(CAST(ref_id AS TEXT), '0') IN ({marcas})
        """,
        numeros,
    )
    nfe = _query_chaves(
        """
        SELECT chave, 'NF-e' AS tipo, numero FROM (
            SELECT ltrim(COALESCE(os_oficina, ''), '0') AS chave,
                   """
        + _expr_nota("nota_fiscal")
        + """ AS numero
            FROM next_pedido_detalhe
            WHERE ltrim(COALESCE(os_oficina, ''), '0') IN ({marcas})
            UNION
            SELECT ltrim(COALESCE(d.os_oficina, ''), '0'),
                   """
        + _expr_nota("v.nota")
        + """
            FROM next_pedido_detalhe d
            JOIN next_venda_item v
              ON ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(d.codvenda, ''), '0')
            WHERE ltrim(COALESCE(d.os_oficina, ''), '0') IN ({marcas})
              AND TRIM(COALESCE(v.nota, '')) <> ''
        ) notas
        WHERE numero IS NOT NULL
        """,
        numeros,
    )
    return _mapa_de_frame(pd.concat([nfs, nfe], ignore_index=True) if not nfs.empty or not nfe.empty else nfs)


def mapa_notas_pedido(numeros: list[str]) -> dict[str, str]:
    frame = _query_chaves(
        """
        SELECT chave, tipo, numero FROM (
            SELECT ltrim(COALESCE(codvenda, ''), '0') AS chave, 'NF-e' AS tipo,
                   """
        + _expr_nota("nota_fiscal")
        + """ AS numero
            FROM next_pedido_detalhe
            WHERE ltrim(COALESCE(codvenda, ''), '0') IN ({marcas})
            UNION
            SELECT ltrim(COALESCE(codvenda, ''), '0'), 'NF-e',
                   """
        + _expr_nota("nota")
        + """
            FROM next_venda_item
            WHERE ltrim(COALESCE(codvenda, ''), '0') IN ({marcas})
              AND TRIM(COALESCE(nota, '')) <> ''
            UNION
            SELECT ltrim(COALESCE(d.codvenda, ''), '0'), 'NFS-e',
                   ltrim(CAST(nfs.numero_nf AS TEXT), '0')
            FROM next_pedido_detalhe d
            JOIN oficina_nfse nfs
              ON lower(COALESCE(nfs.ref_nf, '')) = 'os'
             AND nfs.numero_nf > 0
             AND ltrim(CAST(nfs.ref_id AS TEXT), '0') = ltrim(COALESCE(d.os_oficina, ''), '0')
            WHERE ltrim(COALESCE(d.codvenda, ''), '0') IN ({marcas})
        ) notas
        WHERE numero IS NOT NULL AND numero <> ''
        """,
        numeros,
    )
    return _mapa_de_frame(frame)


def mapa_notas_os_next(numeros: list[str]) -> dict[str, str]:
    frame = _query_chaves(
        """
        SELECT chave, tipo, numero FROM (
            SELECT ltrim(COALESCE(d.codos, ''), '0') AS chave, 'NF-e' AS tipo,
                   """
        + _expr_nota("d.nota_fiscal")
        + """ AS numero
            FROM next_pedido_detalhe d
            WHERE ltrim(COALESCE(d.codos, ''), '0') IN ({marcas})
            UNION
            SELECT ltrim(COALESCE(d.codos, ''), '0'), 'NF-e',
                   """
        + _expr_nota("v.nota")
        + """
            FROM next_pedido_detalhe d
            JOIN next_venda_item v
              ON ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(d.codvenda, ''), '0')
            WHERE ltrim(COALESCE(d.codos, ''), '0') IN ({marcas})
              AND TRIM(COALESCE(v.nota, '')) <> ''
            UNION
            SELECT ltrim(COALESCE(d.codos, ''), '0'), 'NF-e',
                   """
        + _expr_nota("snf.nota")
        + """
            FROM next_pedido_detalhe d
            JOIN next_nf_saida snf
              ON ltrim(COALESCE(snf.orcamento, ''), '0') = ltrim(COALESCE(d.codorcamento, ''), '0')
            WHERE ltrim(COALESCE(d.codos, ''), '0') IN ({marcas})
              AND TRIM(COALESCE(snf.nota, '')) <> ''
            UNION
            SELECT ltrim(COALESCE(d.codos, ''), '0'), 'NFS-e',
                   ltrim(CAST(nfs.numero_nf AS TEXT), '0')
            FROM next_pedido_detalhe d
            JOIN oficina_nfse nfs
              ON lower(COALESCE(nfs.ref_nf, '')) = 'os'
             AND nfs.numero_nf > 0
             AND ltrim(CAST(nfs.ref_id AS TEXT), '0') = ltrim(COALESCE(d.os_oficina, ''), '0')
            WHERE ltrim(COALESCE(d.codos, ''), '0') IN ({marcas})
        ) notas
        WHERE chave <> '' AND numero IS NOT NULL AND numero <> ''
        """,
        numeros,
    )
    return _mapa_de_frame(frame)


def mapa_notas_orcamento(numeros: list[str]) -> dict[str, str]:
    frame = _query_chaves(
        """
        SELECT chave, tipo, numero FROM (
            SELECT ltrim(COALESCE(orcamento, ''), '0') AS chave, 'NF-e' AS tipo,
                   """
        + _expr_nota("nota")
        + """ AS numero
            FROM next_nf_saida
            WHERE ltrim(COALESCE(orcamento, ''), '0') IN ({marcas})
              AND TRIM(COALESCE(nota, '')) <> ''
            UNION
            SELECT ltrim(COALESCE(codorcamento, ''), '0'), 'NF-e',
                   """
        + _expr_nota("nota_fiscal")
        + """
            FROM next_pedido_detalhe
            WHERE ltrim(COALESCE(codorcamento, ''), '0') IN ({marcas})
            UNION
            SELECT ltrim(COALESCE(d.codorcamento, ''), '0'), 'NFS-e',
                   ltrim(CAST(nfs.numero_nf AS TEXT), '0')
            FROM next_pedido_detalhe d
            JOIN oficina_nfse nfs
              ON lower(COALESCE(nfs.ref_nf, '')) = 'os'
             AND nfs.numero_nf > 0
             AND ltrim(CAST(nfs.ref_id AS TEXT), '0') = ltrim(COALESCE(d.os_oficina, ''), '0')
            WHERE ltrim(COALESCE(d.codorcamento, ''), '0') IN ({marcas})
        ) notas
        WHERE chave <> '' AND numero IS NOT NULL AND numero <> ''
        """,
        numeros,
    )
    return _mapa_de_frame(frame)


def _nota_duplicata(valor) -> str:
    texto = texto_limpo(valor)
    if not texto:
        return ""
    return numero_exato_busca(texto.split("/", 1)[0])


_RE_NOTA_HISTORICO = re.compile(
    r"(?i)(?:nota fiscal(?: de entrada)?|nfs-?e|nf-?e|nro\.?|nf)\s*(\d{3,})"
)


def _numeros_nota_historico(texto: str) -> list[str]:
    vistos = []
    for achado in _RE_NOTA_HISTORICO.finditer(texto or ""):
        numero = str(int(achado.group(1)))
        if numero not in vistos:
            vistos.append(numero)
    return vistos


def _juntar_rotulo_nota(texto: str, tipo: str, numero: str) -> str:
    if not numero:
        return texto
    rotulo = f"{tipo} {numero}"
    if rotulo in (texto or ""):
        return texto
    return f"{texto} · {rotulo}" if texto else rotulo


@st.cache_data(ttl=120, show_spinner=False)
def _numeros_nfe_emitidas() -> set[str]:
    frame = query(
        f"""
        SELECT {_expr_nota("nota")} AS numero
        FROM next_nf_saida
        WHERE TRIM(COALESCE(nota, '')) <> ''
        """
    )
    if frame.empty:
        return set()
    return {str(valor) for valor in frame["numero"].tolist() if str(valor or "").strip()}


def serie_notas_lancamento(contas: pd.DataFrame, tipo: str) -> list[str]:
    if contas is None or contas.empty:
        return []
    historico_col = "descricao" if "descricao" in contas.columns else "historico"
    duplicata_col = "duplicata" if "duplicata" in contas.columns else "parcela" if "parcela" in contas.columns else ""
    historicos = contas[historico_col].tolist() if historico_col in contas.columns else [""] * len(contas)
    duplicatas = contas[duplicata_col].tolist() if duplicata_col else [""] * len(contas)
    if tipo == "pagar":
        linhas = []
        for historico, duplicata in zip(historicos, duplicatas, strict=True):
            texto = ""
            numero = _nota_duplicata(duplicata)
            if numero:
                texto = _juntar_rotulo_nota(texto, "NF-e", numero)
            for extra in _numeros_nota_historico(texto_limpo(historico)):
                texto = _juntar_rotulo_nota(texto, "NF-e", extra)
            linhas.append(texto)
        return linhas
    pedidos = [numero_pedido_texto(valor) for valor in historicos]
    mapa = mapa_notas_pedido(pedidos)
    emitidas = _numeros_nfe_emitidas()
    linhas = []
    for historico, duplicata, pedido in zip(historicos, duplicatas, pedidos, strict=True):
        pedido_num = _chave_numero(pedido)
        texto = mapa.get(pedido_num, "")
        numero = _nota_duplicata(duplicata)
        if (
            numero
            and numero != pedido_num
            and numero in emitidas
            and f"NF-e {numero}" not in texto
            and f"NFS-e {numero}" not in texto
        ):
            texto = _juntar_rotulo_nota(texto, "NF-e", numero)
        for extra in _numeros_nota_historico(texto_limpo(historico)):
            if extra == pedido_num or extra not in emitidas:
                continue
            if f"NF-e {extra}" not in texto and f"NFS-e {extra}" not in texto:
                texto = _juntar_rotulo_nota(texto, "NF-e", extra)
        linhas.append(texto)
    return linhas


def mostrar_bloco_notas(texto: str) -> None:
    st.markdown("**Notas fiscais**")
    st.caption((texto or "").strip() or "Sem nota fiscal vinculada.")


def card_numero_exato(titulo: str, chave: str, ajuda: str) -> str:
    with st.container(border=True):
        st.markdown(f"**{titulo}**")
        digitado = st.text_input(
            titulo,
            key=chave,
            placeholder="Só o número",
            label_visibility="collapsed",
            help=ajuda,
        )
        numero = numero_exato_busca(digitado)
        if (digitado or "").strip() and not numero:
            st.caption("Digite só o número, sem texto.")
        elif numero:
            st.caption("Este número é exato e pode ser usado junto com o campo de pesquisa.")
    return numero


def termos_busca(texto: str) -> list[str]:
    bruto = sem_acento(texto.strip())
    if not bruto:
        return []
    limpo = "".join(caractere for caractere in bruto if caractere.isalnum())
    termos = [bruto]
    if limpo and limpo != bruto:
        termos.append(limpo)
    return termos


def numero_os(valor) -> int | None:
    if valor is None:
        return None
    try:
        if pd.isna(valor):
            return None
    except TypeError:
        pass
    texto = str(valor).strip()
    if not texto or texto.lower() == "none":
        return None
    try:
        return int(float(texto))
    except ValueError:
        return None


def data_br(valor) -> str:
    if valor is None:
        return ""
    try:
        if pd.isna(valor):
            return ""
    except TypeError:
        pass
    texto = str(valor).strip()
    if not texto or texto.lower() == "none":
        return ""
    parsed = pd.to_datetime(texto, errors="coerce")
    if pd.isna(parsed):
        return texto
    if parsed.strftime("%H:%M:%S") == "00:00:00":
        return parsed.strftime("%d/%m/%Y")
    return parsed.strftime("%d/%m/%Y %H:%M")


def texto_limpo(valor) -> str:
    if valor is None:
        return ""
    try:
        if pd.isna(valor):
            return ""
    except TypeError:
        pass
    if not isinstance(valor, str):
        return str(valor).strip()
    return str(repair_text(valor)).strip()


def clausula_pesquisa_oficina(termo: str, params: list) -> str:
    termos = termos_busca(termo)
    if not termos:
        return ""
    partes = []
    for campo in ("os", "nome"):
        for item in termos:
            partes.append(comparar_busca(campo))
            params.append(like(item))
    for item in termos:
        anexar_busca_nota(partes, params, item, _sql_notas_os_oficina("oficina_financeiro.os"))
    existe = []
    for campo in (
        "o.id_os",
        "o.nome_cliente",
        "o.placa",
        "o.placa_veiculo",
        "o.mecanico",
        "o.obs",
    ):
        for item in termos:
            existe.append(comparar_busca(campo))
            params.append(like(item))
    partes.append(
        "EXISTS (SELECT 1 FROM oficina_os o WHERE o.id_os = oficina_financeiro.os AND ("
        + " OR ".join(existe)
        + "))"
    )
    return " AND (" + " OR ".join(partes) + ")"


def repair_text(value):
    if not isinstance(value, str) or "Ã" not in value:
        return value
    try:
        return value.encode("latin1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return value


def format_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for column in out.columns:
        if out[column].dtype == object:
            out[column] = out[column].map(repair_text)
        if column in DATE_COLS:
            parsed = pd.to_datetime(out[column], errors="coerce")
            has_time = parsed.dt.strftime("%H:%M:%S").fillna("00:00:00").ne("00:00:00")
            formatted = parsed.dt.strftime("%d/%m/%Y")
            formatted = formatted.where(~has_time, parsed.dt.strftime("%d/%m/%Y %H:%M"))
            out[column] = formatted.where(parsed.notna(), "")
        elif column not in MONEY_COLS and pd.api.types.is_numeric_dtype(out[column]):
            numeric = pd.to_numeric(out[column], errors="coerce")
            inteiros = numeric.dropna()
            if not inteiros.empty and inteiros.mod(1).eq(0).all():
                out[column] = numeric.map(lambda valor: "" if pd.isna(valor) else str(int(valor)))
    for column in out.columns:
        if out[column].dtype == object:
            out[column] = out[column].where(out[column].notna(), "")
    return out


ALTURA_LINHA_PLANILHA = 72
ALTURA_LINHA_ROTULO = 40
LIMITE_BAIXAS_RECENTES = 300
LIMITE_GRADE_IMAGEM = 80
_LARGURA_HISTORICO = 320
_LARGURA_OBSERVACAO = 420
_LINHAS_TEXTO_GRADE = 4


def _linhas_do_texto(texto: str, largura: int) -> int:
    bruto = str(texto or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not bruto or bruto == "—":
        return 1
    caracteres = max(16, (largura - 16) // 7)
    total = 0
    for bloco in bruto.split("\n"):
        palavras = bloco.split()
        if not palavras:
            total += 1
            continue
        atual = ""
        for palavra in palavras:
            while len(palavra) > caracteres:
                if atual:
                    total += 1
                    atual = ""
                total += 1
                palavra = palavra[caracteres:]
            if not palavra:
                continue
            proposta = palavra if not atual else f"{atual} {palavra}"
            if len(proposta) <= caracteres:
                atual = proposta
            else:
                total += 1
                atual = palavra
        if atual:
            total += 1
    return max(1, total)


def _altura_linhas_grade(linhas: int) -> int:
    linhas = max(1, min(linhas, _LINHAS_TEXTO_GRADE))
    return 14 + 20 * (linhas - 1) + 8


def altura_textos_pagar(historicos, observacoes, minimo: int) -> int:
    """Altura da linha na medida do texto, sem esticar pelo lançamento mais longo.

    A grade só quebra o texto quando a linha passa de 4rem.
    """
    maior = 1
    for texto in historicos:
        maior = max(maior, _linhas_do_texto(texto, _LARGURA_HISTORICO))
    for texto in observacoes:
        maior = max(maior, _linhas_do_texto(texto, _LARGURA_OBSERVACAO))
    if maior <= 1:
        return minimo
    return max(minimo, 72, _altura_linhas_grade(maior))


def mostrar_planilha(dados, **kwargs):
    kwargs.setdefault("row_height", ALTURA_LINHA_PLANILHA)
    return st.dataframe(dados, **kwargs)


def pagina_tabela(frame: pd.DataFrame, chave: str, tamanho_inicial: int = 50) -> pd.DataFrame:
    if frame.empty:
        return frame
    if len(frame) <= tamanho_inicial:
        st.session_state[f"pagina_tabela_{chave}"] = 0
        return frame
    opcoes_tamanho = [25, 50, 100]
    tamanho_padrao = tamanho_inicial if tamanho_inicial in opcoes_tamanho else 50
    tamanho = st.selectbox(
        "Linhas por página",
        opcoes_tamanho,
        index=opcoes_tamanho.index(tamanho_padrao),
        key=f"tamanho_pagina_{chave}",
    )
    total_paginas = max(1, (len(frame) + tamanho - 1) // tamanho)
    chave_pagina = f"pagina_tabela_{chave}"
    pagina = int(st.session_state.get(chave_pagina, 0))
    pagina = max(0, min(pagina, total_paginas - 1))
    st.session_state[chave_pagina] = pagina
    inicio = pagina * tamanho
    fim = min(inicio + tamanho, len(frame))
    anterior, informacao, proxima = st.columns([1, 2, 1], vertical_alignment="center")
    if anterior.button(
        "Anterior",
        key=f"pagina_anterior_{chave}",
        disabled=pagina == 0,
        width="stretch",
    ):
        st.session_state[chave_pagina] = pagina - 1
        st.rerun()
    informacao.caption(
        f"Página {pagina + 1} de {total_paginas} · linhas {inicio + 1}–{fim} de {len(frame)}"
    )
    if proxima.button(
        "Próxima",
        key=f"pagina_proxima_{chave}",
        disabled=pagina >= total_paginas - 1,
        width="stretch",
    ):
        st.session_state[chave_pagina] = pagina + 1
        st.rerun()
    return frame.iloc[inicio:fim]


def column_config(columns: list[str]) -> dict:
    config = {}
    for column in columns:
        if column in MONEY_COLS:
            config[column] = st.column_config.NumberColumn(column.replace("_", " "), format="R$ %.2f")
        elif column == "dias_vencidos":
            config[column] = st.column_config.TextColumn("Dias vencidos")
        elif column in {"pdf_nf", "xml_nf"}:
            config[column] = st.column_config.LinkColumn(column.replace("_", " "), display_text="abrir")
        else:
            config[column] = st.column_config.Column(column.replace("_", " "))
    return config


def _round_numeric(sql: str) -> str:
    """PostgreSQL só aceita ROUND(numeric, int); o SQLite aceitava double."""
    marca = "ROUND("
    saida = []
    inicio = 0
    while True:
        posicao = sql.find(marca, inicio)
        if posicao < 0:
            saida.append(sql[inicio:])
            break
        saida.append(sql[inicio:posicao])
        profundidade = 0
        virgula = None
        cursor = posicao + len(marca) - 1
        while cursor < len(sql):
            caractere = sql[cursor]
            if caractere == "(":
                profundidade += 1
            elif caractere == ")":
                profundidade -= 1
                if profundidade == 0:
                    break
            elif caractere == "," and profundidade == 1 and virgula is None:
                virgula = cursor
            cursor += 1
        if virgula is None or cursor >= len(sql):
            saida.append(sql[posicao : cursor + 1])
        else:
            expressao = sql[posicao + len(marca) : virgula]
            escala = sql[virgula:cursor]
            saida.append(f"ROUND(({expressao})::numeric{escala})")
        inicio = cursor + 1
    return "".join(saida)


def _sql_pg(sql: str, params: tuple = ()) -> tuple[str, dict]:
    sql = _round_numeric(sql.replace("IFNULL(", "COALESCE("))
    partes = sql.split("?")
    if len(partes) - 1 != len(params):
        raise ValueError(
            f"A consulta tem {len(partes) - 1} marcadores e {len(params)} parâmetros."
        )
    bind = {f"p{indice}": valor for indice, valor in enumerate(params)}
    convertido = partes[0]
    for indice in range(len(params)):
        convertido += f":p{indice}" + partes[indice + 1]
    return convertido, bind


def _supabase_url() -> str:
    if "SUPABASE_URL" in st.secrets:
        url = str(st.secrets["SUPABASE_URL"])
    else:
        url = str(st.secrets["supabase"]["url"])
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


@st.cache_resource
def engine():
    try:
        eng = create_engine(_supabase_url(), pool_pre_ping=True)
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        return eng
    except Exception as e:
        print(f"ERRO CRITICO SUPABASE: {e}")
        raise e


@st.cache_data(ttl=120, show_spinner=False)
def query(sql: str, params: tuple = ()) -> pd.DataFrame:
    convertido, bind = _sql_pg(sql, params)
    return pd.read_sql(text(convertido), engine(), params=bind)


def scalar(sql: str, params: tuple = ()):
    frame = query(sql, params)
    if frame.empty:
        return None
    return frame.iat[0, 0]


def options(sql: str) -> list[str]:
    frame = query(sql)
    values = []
    for raw in frame.iloc[:, 0].dropna().tolist():
        text = repair_text(str(raw)).strip()
        if text and text not in values:
            values.append(text)
    return values


def pintar_faixa(frame: pd.DataFrame, tinta: str, exceto: set[str] | None = None):
    pular = exceto or set()

    def cor(linha):
        return ["" if coluna in pular else tinta for coluna in linha.index]

    return frame.style.apply(cor, axis=1)


def pintar_situacao_aberta(frame: pd.DataFrame, exceto: set[str] | None = None):
    pular = exceto or set()

    def cor(linha):
        texto = "" if "Situação" not in linha.index or pd.isna(linha["Situação"]) else str(linha["Situação"]).strip().casefold()
        tinta = "background-color: #ffe4cc; color: #7c2d12; font-weight: 700" if texto == "aberto" else ""
        return ["" if coluna in pular else tinta for coluna in linha.index]

    return frame.style.apply(cor, axis=1)


def pintar_nao_pagas(frame: pd.DataFrame, exceto: set[str] | None = None):
    pular = exceto or set()
    hoje = date.today()

    def cor(linha):
        status = "" if "quitado" not in linha.index or pd.isna(linha["quitado"]) else str(linha["quitado"]).strip().casefold()
        quando = data_iso(linha["dt_pagamento"]) if "dt_pagamento" in linha.index else None
        if status == "sim" and baixa_recente(quando, hoje):
            tinta = "background-color: #d7ebf8; color: #16324f"
        elif status != "sim":
            tinta = "background-color: #ffe4cc; color: #7c2d12"
        else:
            tinta = ""
        return ["" if coluna in pular else tinta for coluna in linha.index]

    return frame.style.apply(cor, axis=1)


def show_table(df: pd.DataFrame, key: str, legenda: str | None = None, destacar: bool = False) -> None:
    texto = legenda or f"{inteiro(len(df))} linha(s) neste resultado"
    st.caption(texto)
    if df.empty:
        st.info("Nenhum registro encontrado com esses filtros.")
        return
    visible = format_frame(df)
    pagina = pagina_tabela(visible, key)
    tabela = pintar_nao_pagas(pagina) if destacar and "quitado" in pagina.columns else pagina
    mostrar_planilha(
        tabela,
        width="stretch",
        hide_index=True,
        height=420,
        column_config=column_config(list(pagina.columns)),
    )
    st.download_button(
        "Baixar CSV deste resultado",
        data=visible.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{key}.csv",
        mime="text/csv",
        key=f"download_{key}",
    )


def obs_os_existe(termo: str, vinculo: str, condicao: str = "") -> tuple[str, list]:
    termos = termos_busca(termo)
    if not termos:
        return "", []
    partes = []
    valores = []
    for item in termos:
        partes.append(comparar_busca("o.obs"))
        valores.append(like(item))
    filtro = f" AND {condicao}" if condicao else ""
    sql = (
        f"EXISTS (SELECT 1 FROM oficina_os o WHERE o.id_os = {vinculo}{filtro} AND ("
        + " OR ".join(partes)
        + "))"
    )
    return sql, valores


def text_clause(
    columns: list[str],
    text: str,
    params: list,
    extras: list[tuple[str, list]] | None = None,
) -> str:
    extras = [(sql, valores) for sql, valores in (extras or []) if sql]
    termos = termos_busca(text)
    if not termos and not extras:
        return ""
    parts = []
    for item in termos:
        token = like(item)
        for column in columns:
            parts.append(comparar_busca(column))
            params.append(token)
    for sql, valores in extras:
        parts.append(sql)
        params.extend(valores)
    if not parts:
        return ""
    return " AND (" + " OR ".join(parts) + ")"


def date_clause(column: str, start, end, params: list) -> str:
    sql = ""
    if start is not None:
        sql += f" AND {column} >= ?"
        params.append(start.isoformat())
    if end is not None:
        sql += f" AND {column} <= ?"
        params.append(end.isoformat())
    return sql


def in_clause(column: str, selected: list[str], params: list) -> str:
    if not selected:
        return ""
    params.extend(selected)
    marks = ", ".join("?" for _ in selected)
    return f" AND {column} IN ({marks})"


def soltar_filtro_aberto() -> None:
    st.session_state.financeiro_aberto = False


def ir_financeiro_aberto() -> None:
    quitados = options(
        "SELECT DISTINCT quitado FROM oficina_financeiro WHERE quitado IS NOT NULL ORDER BY 1"
    )
    st.session_state.aba = ABA_FIN
    st.session_state.busca_fin = ""
    st.session_state.tipo_fin = ["Receita"]
    st.session_state.quitado_fin = [valor for valor in quitados if valor.casefold() != "sim"]
    st.session_state.pop("fin_de", None)
    st.session_state.pop("fin_ate", None)
    st.session_state.financeiro_aberto = True


def _botao_ultimas_baixas(origem: str, chave: str) -> None:
    _, centro, _ = st.columns([2, 1.2, 2])
    with centro:
        if st.button("Últimas baixas", key=f"ultimas_{chave}", type="primary", width="stretch"):
            st.session_state.ultimas_lista = origem


def mostrar_lembrete_baixa() -> None:
    _botao_ultimas_baixas("oficina", "oficina")


def ultimas_baixas_oficina() -> pd.DataFrame:
    return query(
        """
        SELECT id, os, nome, quitado, valor_pago, dt_pagamento, descricao
        FROM oficina_financeiro
        WHERE tipo = 'Receita'
          AND (
            lower(COALESCE(quitado, '')) = 'sim'
            OR COALESCE(valor_pago, 0) > 0.004
          )
        ORDER BY substr(COALESCE(dt_pagamento, ''), 1, 10) DESC, id DESC
        LIMIT 20
        """
    )


def visao_geral() -> None:
    aberto = scalar(
        "SELECT SUM(valor - valor_pago) FROM oficina_financeiro WHERE " + ABERTO_SQL
    )
    qtd_aberto = int(scalar("SELECT COUNT(*) FROM oficina_financeiro WHERE " + ABERTO_SQL) or 0)
    _, card, _ = st.columns([1, 2, 1])
    with card:
        st.markdown(
            f"""
            <div style="background:#fff6ed;border:2px solid #c2410c;border-radius:14px;padding:18px 22px;">
              <div style="font-size:0.95rem;color:#9a3412;font-weight:700;">Em aberto (receita)</div>
              <div style="font-size:2rem;line-height:1.15;color:#7c2d12;font-weight:800;margin-top:4px;">{brl(aberto)}</div>
              <div style="color:#9a3412;margin-top:6px;">{inteiro(qtd_aberto)} contas de receita ainda não quitadas</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "Ver contas em aberto",
            type="primary",
            on_click=ir_financeiro_aberto,
            width="stretch",
        )
    dialogos_da_visao_oficina()


def _clausula_em_texto(expressao: str, termo: str) -> tuple[str, list]:
    """Cada palavra precisa aparecer no texto, em qualquer ordem."""
    tokens = [parte for parte in re.split(r"[\s,;]+", sem_acento(termo).strip()) if parte][:12]
    if not tokens:
        return "", []
    clausulas: list[str] = []
    params: list = []
    for token in tokens:
        compacto = _compacto_busca(token)
        if len(compacto) >= 3:
            clausulas.append("(" + comparar_busca(expressao) + " OR " + comparar_compacto(expressao) + ")")
            params.extend([like(token), like(compacto)])
        else:
            clausulas.append(comparar_busca(expressao))
            params.append(like(token))
    return " AND ".join(clausulas), params


def _sql_os_por_produto(termo: str) -> tuple[str, str, list]:
    """O.S. da oficina cujo pedido usou um produto com esse código, nome ou aplicação."""
    catalogo, params_catalogo = _clausula_busca_produto(termo)
    if not catalogo:
        return "", "", []
    linha, params_linha = _clausula_em_texto(
        "concat_ws(' ', COALESCE(CAST(v.produto AS TEXT), ''), COALESCE(CAST(v.cod_original AS TEXT), ''), COALESCE(CAST(v.cod_fabricante AS TEXT), ''))",
        termo,
    )
    item, params_item = _clausula_em_texto("COALESCE(CAST(i.codproduto AS TEXT), '')", termo)
    with_sql = f"""
        WITH produtos_os AS (
            SELECT trim(p.codigo) AS codigo,
                   NULLIF(trim(p.cod_original), '') AS cod_original,
                   NULLIF(trim(p.cod_fabricante), '') AS cod_fabricante
            FROM next_produto p
            {_LIGA_APLICACAO_PRODUTO}
            WHERE {catalogo}
        ),
        codigos_os AS (
            SELECT DISTINCT codigo
            FROM (
                SELECT codigo FROM produtos_os
                UNION ALL
                SELECT cod_original FROM produtos_os WHERE cod_original IS NOT NULL
                UNION ALL
                SELECT cod_fabricante FROM produtos_os WHERE cod_fabricante IS NOT NULL
                UNION ALL
                SELECT ltrim(codigo, '0')
                FROM produtos_os
                WHERE codigo ~ '^[0-9]+$' AND ltrim(codigo, '0') <> ''
                UNION ALL
                SELECT ltrim(cod_fabricante, '0')
                FROM produtos_os
                WHERE cod_fabricante ~ '^[0-9]+$' AND ltrim(cod_fabricante, '0') <> ''
                UNION ALL
                SELECT ltrim(cod_original, '0')
                FROM produtos_os
                WHERE cod_original ~ '^[0-9]+$' AND ltrim(cod_original, '0') <> ''
            ) codigos
            WHERE trim(COALESCE(codigo, '')) <> ''
        ),
        vendas_os AS (
            SELECT DISTINCT ltrim(trim(COALESCE(v.codvenda, '')), '0') AS codvenda
            FROM next_venda_item v
            WHERE trim(COALESCE(v.codvenda, '')) <> ''
              AND (
                    ({linha})
                    OR trim(v.cod_fabricante) IN (SELECT codigo FROM codigos_os)
                    OR trim(v.cod_original) IN (SELECT codigo FROM codigos_os)
                    OR (
                        ltrim(trim(COALESCE(v.cod_fabricante, '')), '0') <> ''
                        AND ltrim(trim(v.cod_fabricante), '0') IN (SELECT codigo FROM codigos_os)
                    )
                    OR (
                        ltrim(trim(COALESCE(v.cod_original, '')), '0') <> ''
                        AND ltrim(trim(v.cod_original), '0') IN (SELECT codigo FROM codigos_os)
                    )
              )
        ),
        itens_os AS (
            SELECT DISTINCT ltrim(trim(COALESCE(i.codos, '')), '0') AS codos
            FROM next_os_item i
            WHERE trim(COALESCE(i.codos, '')) <> ''
              AND (
                    ({item})
                    OR trim(i.codproduto) IN (SELECT codigo FROM codigos_os)
                    OR (
                        ltrim(trim(COALESCE(i.codproduto, '')), '0') <> ''
                        AND ltrim(trim(i.codproduto), '0') IN (SELECT codigo FROM codigos_os)
                    )
              )
        ),
        os_do_produto AS (
            SELECT DISTINCT ltrim(trim(d.os_oficina), '0') AS os
            FROM next_pedido_detalhe d
            WHERE trim(COALESCE(d.os_oficina, '')) <> ''
              AND (
                    ltrim(trim(COALESCE(d.codvenda, '')), '0') IN (SELECT codvenda FROM vendas_os)
                    OR (
                        trim(COALESCE(d.codos, '')) <> ''
                        AND ltrim(trim(d.codos), '0') IN (SELECT codos FROM itens_os)
                    )
              )
        )
    """
    return (
        with_sql,
        " AND ltrim(CAST(oficina_os.id_os AS TEXT), '0') IN (SELECT os FROM os_do_produto)",
        params_catalogo + params_linha + params_item,
    )


def _palavras_os_oficina(termo: str) -> list[str]:
    return [
        parte
        for parte in re.split(r"[\s,;]+", (termo or "").strip())
        if len(_compacto_busca(parte)) >= 2
    ][:12]


def _bloco_campos_os(palavra: str) -> tuple[str, list]:
    campos = (
        "id_os",
        "nome_cliente",
        "placa",
        "placa_veiculo",
        "modelo",
        "marca",
        "chassi",
        "cidade",
        "mecanico",
        "descricao",
        "obs",
        "nome_funcionario",
    )
    partes = [comparar_busca(campo) for campo in campos]
    params = [like(palavra)] * len(campos)
    compacto = _compacto_busca(palavra)
    if len(compacto) >= 3:
        for campo in ("placa", "placa_veiculo", "obs"):
            partes.append(comparar_compacto(campo))
            params.append(like(compacto))
    anexar_busca_nota(partes, params, palavra, _sql_notas_os_oficina("oficina_os.id_os"))
    return "(" + " OR ".join(partes) + ")", params


def _filtro_peca_pedido(palavra: str) -> tuple[str, list]:
    partes = [comparar_busca(campo) for campo in ("v.produto", "v.cod_original", "v.cod_fabricante")]
    params = [like(palavra)] * len(partes)
    compacto = _compacto_busca(palavra)
    if len(compacto) >= 3:
        partes.append(comparar_compacto("v.produto"))
        params.append(like(compacto))
    return "(" + " OR ".join(partes) + ")", params


def _subquery_os_observacao(placas: list[str], pecas: list[str], coluna: str) -> tuple[str, list]:
    """Pedidos em que a observação tem a placa e a mesma venda tem a peça."""
    if coluna not in {"os_oficina", "codos"}:
        raise ValueError(coluna)
    filtros_peca = []
    params: list = []
    for peca in pecas:
        sql, vals = _filtro_peca_pedido(peca)
        filtros_peca.append(sql)
        params.extend(vals)
    filtros_placa = []
    for placa in placas:
        filtros_placa.append(comparar_compacto("d.observacoes"))
        params.append(like(_compacto_busca(placa)))
    sql = (
        "SELECT ltrim(trim(d." + coluna + "), '0') "
        "FROM ("
        "SELECT DISTINCT ltrim(trim(COALESCE(v.codvenda, '')), '0') AS codvenda "
        "FROM next_venda_item v WHERE " + " AND ".join(filtros_peca) +
        ") pecas "
        "JOIN next_pedido_detalhe d "
        "ON ltrim(trim(COALESCE(d.codvenda, '')), '0') = pecas.codvenda "
        "WHERE trim(COALESCE(d." + coluna + ", '')) <> '' AND " + " AND ".join(filtros_placa)
    )
    return sql, params


def _where_busca_os_oficina(termo: str) -> tuple[str, list]:
    """Placa na observação do pedido, cruzada com a peça, aponta a O.S."""
    palavras = _palavras_os_oficina(termo)
    if not palavras:
        return "", []
    placas = []
    outras = []
    for palavra in palavras:
        if placas_no_texto(palavra):
            placas.append(palavra)
        else:
            outras.append(palavra)
    blocos = []
    params: list = []
    if placas and outras:
        trechos = []
        for palavra in placas + outras:
            sql, vals = _bloco_campos_os(palavra)
            trechos.append(sql)
            params.extend(vals)
        sub, vals_cruz = _subquery_os_observacao(placas, outras, "os_oficina")
        blocos.append(
            "(("
            + " AND ".join(trechos)
            + ") OR ltrim(CAST(oficina_os.id_os AS TEXT), '0') IN ("
            + sub
            + "))"
        )
        params.extend(vals_cruz)
    else:
        trechos = []
        for palavra in palavras:
            sql, vals = _bloco_campos_os(palavra)
            trechos.append(sql)
            params.extend(vals)
        if len(outras) >= 1 and not placas:
            peca_filtros = []
            peca_params: list = []
            for palavra in outras:
                sql, vals = _filtro_peca_pedido(palavra)
                peca_filtros.append(sql)
                peca_params.extend(vals)
            peca = (
                "ltrim(CAST(oficina_os.id_os AS TEXT), '0') IN ("
                "SELECT ltrim(trim(d.os_oficina), '0') "
                "FROM next_venda_item v "
                "JOIN next_pedido_detalhe d "
                "ON ltrim(trim(COALESCE(d.codvenda, '')), '0') = ltrim(trim(COALESCE(v.codvenda, '')), '0') "
                "WHERE trim(COALESCE(d.os_oficina, '')) <> '' AND "
                + " AND ".join(peca_filtros)
                + ")"
            )
            blocos.append("((" + " AND ".join(trechos) + ") OR " + peca + ")")
            params.extend(peca_params)
        else:
            blocos.extend(trechos)
    if not blocos:
        return "", []
    return " AND " + " AND ".join(blocos), params


def normalizar_placa(placa: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(placa or "").upper())


def gerar_pdf_dossie_placa(
    placa: str,
    historico: pd.DataFrame,
    faturamento: float,
) -> bytes:
    from io import BytesIO

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    saida = BytesIO()
    documento = SimpleDocTemplate(
        saida,
        pagesize=landscape(A4),
        leftMargin=8 * mm,
        rightMargin=8 * mm,
        topMargin=10 * mm,
        bottomMargin=10 * mm,
    )
    estilos = getSampleStyleSheet()
    celula = estilos["BodyText"]
    celula.fontSize = 6.5
    celula.leading = 8
    datas_validas = historico["data_os"].dropna()
    ultima_visita = data_br(datas_validas.iloc[-1]) if not datas_validas.empty else "Sem data"
    deltas = pd.to_numeric(historico["delta_km"], errors="coerce")
    deltas_validos = deltas[deltas >= 0]
    media_km = texto_km(deltas_validos.mean()) if not deltas_validos.empty else "Sem dados"
    elementos = [
        Paragraph(f"Dossiê completo por placa — {html.escape(placa)}", estilos["Title"]),
        Spacer(1, 4 * mm),
        Paragraph(
            f"Total de OS: {len(historico)} | Faturamento acumulado: "
            f"{brl(faturamento)} | Última visita: {ultima_visita} | "
            f"Último KM: {texto_km(historico.iloc[-1]['km_atual'])} | "
            f"Média entre passagens: {media_km} | "
            f"Gerado em: {date.today().strftime('%d/%m/%Y')}",
            estilos["BodyText"],
        ),
        Spacer(1, 4 * mm),
    ]
    cabecalho = [
        "OS",
        "Data",
        "Cliente",
        "Veículo",
        "KM anterior",
        "KM atual",
        "Delta KM",
        "Dias",
        "Valor OS",
        "Acumulado",
        "Serviços",
        "Alerta KM",
    ]
    linhas = [cabecalho]

    def paragrafo(valor: str) -> Paragraph:
        texto = html.escape(valor).replace("\n", "<br/>")
        return Paragraph(texto, celula)

    for _, linha in historico.iterrows():
        linhas.append(
            [
                paragrafo(str(linha["id_os"])),
                paragrafo(data_br(linha["data_os"]) or "Sem data"),
                paragrafo(texto_limpo(linha["nome_cliente"]) or "Sem cliente"),
                paragrafo(texto_limpo(linha["veiculo"]) or "Sem veículo"),
                paragrafo(texto_km(linha["km_anterior"])),
                paragrafo(texto_km(linha["km_atual"])),
                paragrafo(texto_km(linha["delta_km"])),
                paragrafo(inteiro(linha["dias_desde_anterior"])),
                paragrafo(brl(linha["valor_os"])),
                paragrafo(brl(linha["valor_acumulado"])),
                paragrafo(texto_limpo(linha["servicos"]) or "Sem serviços descritos"),
                paragrafo(texto_limpo(linha["alerta_km"])),
            ]
        )
    tabela = Table(
        linhas,
        repeatRows=1,
        colWidths=[
            12 * mm,
            19 * mm,
            27 * mm,
            24 * mm,
            17 * mm,
            17 * mm,
            17 * mm,
            11 * mm,
            21 * mm,
            23 * mm,
            63 * mm,
            23 * mm,
        ],
        hAlign="LEFT",
    )
    tabela.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16324f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 6.5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#c5d7ce")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f6f4")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    elementos.append(tabela)
    documento.build(elementos)
    return saida.getvalue()


def aba_dossie_placa() -> None:
    st.subheader(ABA_DOSSIE)
    with st.form("busca_dossie_placa", border=True):
        st.text_input(
            "Placa",
            key="entrada_dossie_placa",
            placeholder="Ex.: ABC-1234 ou ABC1D23",
            help="A busca ignora hífen, espaços e diferenças entre maiúsculas e minúsculas.",
        )
        buscar = st.form_submit_button("Buscar placa", type="primary")
    if buscar:
        st.session_state.dossie_placa_busca = normalizar_placa(
            st.session_state.get("entrada_dossie_placa", "")
        )
        st.session_state.pagina_tabela_dossie_placa = 0

    placa = str(st.session_state.get("dossie_placa_busca") or "")
    if not placa:
        st.info("Digite uma placa e clique em Buscar placa para consultar o histórico.")
        return

    try:
        historico = query(
            """
            SELECT id_os, placa_normalizada, nome_cliente, veiculo, data_os,
                   data_anterior, km_anterior, delta_km, km_atual, dias_desde_anterior,
                   valor_os, valor_acumulado, servicos, alerta_km
            FROM dossie_placa_historico
            WHERE placa_normalizada = ?
            ORDER BY data_os NULLS FIRST, id_os
            """,
            (placa,),
        )
    except SQLAlchemyError as erro:
        st.error(
            "Não foi possível carregar o dossiê. Confira se o SQL "
            "sql/dossie_placa.sql já foi executado no Supabase."
        )
        st.exception(erro)
        return

    if historico.empty:
        st.info(f"Nenhuma ordem de serviço encontrada para a placa {placa}.")
        return

    faturamento = float(pd.to_numeric(historico["valor_os"], errors="coerce").fillna(0).sum())
    ultima = historico.iloc[-1]
    datas_validas = historico["data_os"].dropna()
    ultima_visita = data_br(datas_validas.iloc[-1]) if not datas_validas.empty else "Sem data"
    deltas = pd.to_numeric(historico["delta_km"], errors="coerce")
    deltas_validos = deltas[deltas >= 0]
    media_km = (
        texto_km(deltas_validos.mean())
        if not deltas_validos.empty
        else "Sem dados"
    )
    km_ultimo = texto_km(ultima["km_atual"])
    with st.container(horizontal=True):
        st.metric("Total de OS", inteiro(len(historico)), border=True)
        st.metric("Faturamento acumulado", brl(faturamento), border=True)
        st.metric("Última visita", ultima_visita, border=True)
        st.metric("Último KM", km_ultimo, border=True)
        st.metric("Média de KM entre passagens", media_km, border=True)
    st.caption("A média considera apenas intervalos com KM válido e sem regressão do hodômetro.")

    rotulos = {
        "id_os": "Número da OS",
        "data_os": "Data atual",
        "data_anterior": "Data anterior",
        "nome_cliente": "Cliente",
        "veiculo": "Veículo",
        "km_anterior": "KM anterior",
        "km_atual": "KM atual",
        "delta_km": "Delta KM",
        "dias_desde_anterior": "Dias desde a passagem anterior",
        "valor_os": "Valor da OS",
        "valor_acumulado": "Faturamento acumulado",
        "servicos": "Serviços e itens",
        "alerta_km": "Alerta de KM",
    }
    exportacao = historico.rename(columns=rotulos).copy()
    exportacao.insert(0, "Placa", placa)
    exibicao = pd.DataFrame(
        {
            "Número da OS": historico["id_os"].map(lambda valor: inteiro(valor)),
            "Data atual": historico["data_os"].map(lambda valor: data_br(valor) or "Sem data"),
            "Data anterior": historico["data_anterior"].map(
                lambda valor: data_br(valor) or "—"
            ),
            "Cliente": historico["nome_cliente"].map(lambda valor: texto_limpo(valor) or "—"),
            "Veículo": historico["veiculo"].map(lambda valor: texto_limpo(valor) or "—"),
            "KM anterior": historico["km_anterior"].map(texto_km),
            "KM atual": historico["km_atual"].map(texto_km),
            "Delta KM": historico["delta_km"].map(texto_km),
            "Dias desde a passagem anterior": historico["dias_desde_anterior"].map(
                lambda valor: inteiro(valor) if pd.notna(valor) else "—"
            ),
            "Valor da OS": historico["valor_os"].map(brl),
            "Faturamento acumulado": historico["valor_acumulado"].map(brl),
            "Serviços e itens": historico["servicos"].map(
                lambda valor: texto_limpo(valor) or "Sem serviços descritos"
            ),
            "Alerta de KM": historico["alerta_km"],
        }
    )

    def destacar_alertas(linha):
        alerta = str(linha["Alerta de KM"])
        tinta = (
            "background-color: #ffe4cc; color: #7c2d12; font-weight: 700"
            if alerta in {"KM ausente", "Regressão do hodômetro"}
            else ""
        )
        return [tinta] * len(linha)

    exibicao_pagina = pagina_tabela(exibicao, "dossie_placa")
    mostrar_planilha(
        exibicao_pagina.style.apply(destacar_alertas, axis=1),
        width="stretch",
        hide_index=True,
        column_config=column_config(list(exibicao_pagina.columns)),
        alt=f"Histórico cronológico de ordens de serviço da placa {placa}",
    )
    if len(historico) == 1:
        st.info("Esta placa tem apenas uma OS; ainda não há intervalo para calcular a média de KM.")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.download_button(
            "Baixar CSV",
            data=exportacao.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"dossie-{placa}.csv",
            mime="text/csv",
            key="download_dossie_csv",
        )
        st.download_button(
            "Baixar JSON",
            data=exportacao.to_json(
                orient="records", date_format="iso", force_ascii=False, indent=2
            ).encode("utf-8"),
            file_name=f"dossie-{placa}.json",
            mime="application/json",
            key="download_dossie_json",
        )
        st.download_button(
            "Baixar PDF",
            data=gerar_pdf_dossie_placa(placa, historico, faturamento),
            file_name=f"dossie-{placa}.pdf",
            mime="application/pdf",
            key="download_dossie_pdf",
        )


def aba_os() -> None:
    with st.form("busca_lista_os", border=True):
        f1, f2, f3, f4 = st.columns([2, 1, 1, 1])
        f1.text_input(
            "Pesquisar",
            placeholder="Placa, cliente, serviço, nº da OS ou da nota fiscal",
            key="busca_os",
            help="A placa na observação do pedido é cruzada com a peça desse pedido para achar a ordem.",
        )
        f2.text_input(
            "Produto",
            placeholder="Código, nome ou descrição",
            key="produto_os",
        )
        f3.date_input("Entrada de", value=None, key="os_de", format="DD/MM/YYYY")
        f4.date_input("Entrada até", value=None, key="os_ate", format="DD/MM/YYYY")
        card_numero_exato(
            "Número exato da O.S.",
            "ofi_num_os",
            "Acha só essa O.S. da Oficina Integrada. O campo de pesquisa continua valendo ao mesmo tempo.",
        )
        st.form_submit_button("Buscar", type="primary")
    texto = str(st.session_state.get("busca_os") or "")
    produto = str(st.session_state.get("produto_os") or "")
    inicio = st.session_state.get("os_de")
    fim = st.session_state.get("os_ate")
    numero_os_exato = numero_exato_busca(st.session_state.get("ofi_num_os"))
    if produto.strip() and not st.session_state.get("cest_produto_ok"):
        sincronizar_cest_produto()

    params: list = []
    where = " WHERE 1=1"
    clausula_texto, params_texto = _where_busca_os_oficina(texto)
    where += clausula_texto
    params.extend(params_texto)
    with_produto, filtro_produto, params_produto = _sql_os_por_produto(produto)
    where += filtro_produto
    where += date_clause("data_entrada", inicio, fim, params)
    params = params_produto + params
    if numero_os_exato:
        where += " AND ltrim(CAST(id_os AS TEXT), '0') = ?"
        params.append(numero_os_exato)
    sql = f"""
        {with_produto}
        SELECT id_os,
               MAX(nome_cliente) AS nome_cliente,
               COALESCE(
                   NULLIF(TRIM(MAX(placa)), ''),
                   NULLIF(TRIM(MAX(placa_veiculo)), '')
               ) AS placa,
               NULLIF(
                   TRIM(COALESCE(MAX(marca), '') || ' ' || COALESCE(MAX(modelo), '')),
                   ''
               ) AS veiculo,
               MAX(km) AS km,
               MAX(data_entrada) AS data_entrada,
               MAX({SITUACAO_SQL}) AS situacao
        FROM oficina_os
        {where}
        GROUP BY id_os
        ORDER BY MAX(data_entrada) DESC, id_os DESC
        LIMIT 401
    """
    resumo = query(sql, tuple(params))
    cortou_os = len(resumo) > 400
    resumo = resumo.head(400)
    resumo = resumo[OS_RESUMO_COLS]
    resumo["km"] = resumo["km"].map(texto_km)
    visivel = format_frame(resumo).rename(columns=OS_RESUMO_NOMES)
    visivel["Número da O.S."] = visivel["Número da O.S."].map(
        lambda valor: "" if numero_os(valor) is None else str(numero_os(valor))
    )
    mapa_notas = mapa_notas_os_oficina(visivel["Número da O.S."].tolist())
    visivel.insert(
        1,
        "Notas",
        [mapa_notas.get(str(valor), "") or "—" for valor in visivel["Número da O.S."].tolist()],
    )
    if cortou_os:
        st.caption(f"Exibindo as {inteiro(len(visivel))} O.S. mais recentes. Refine a pesquisa para ver outras ordens.")
    else:
        st.caption(f"{inteiro(len(visivel))} O.S. nesta lista, uma linha por ordem.")
    if visivel.empty:
        if not card_placa_oficina_top(texto):
            st.info("Nenhum registro encontrado com esses filtros.")
    else:
        st.caption("Clique no número da O.S. para abrir a ordem completa.")
        config = column_config(list(visivel.columns))
        config["Notas"] = st.column_config.TextColumn(
            "Notas",
            width=180,
            help="NF-e de produto e NFS-e de serviço vinculadas à ordem.",
        )
        config["Número da O.S."] = st.column_config.ButtonColumn(
            "Número da O.S.",
            type="primary",
            pinned=True,
            help="Clique para ver a OS completa",
            on_click=pedir_os,
            kwargs={"origem": "ordens", "chave": "os_click_lista"},
            key="os_click_lista",
        )
        visivel_pagina = pagina_tabela(visivel, "oficina_os")
        mostrar_planilha(
            visivel_pagina,
            width="stretch",
            hide_index=True,
            height=420,
            column_config=config,
            alt="Lista de ordens de serviço",
        )
        st.download_button(
            "Baixar CSV deste resultado",
            data=visivel.to_csv(index=False).encode("utf-8-sig"),
            file_name="oficina_os.csv",
            mime="text/csv",
            key="download_oficina_os",
        )
    if mostrar_dialogo_baixa():
        return
    if st.session_state.get("fin_os_perguntar") and st.session_state.get("fin_origem") == "ordens":
        dialogo_os()


def texto_banco(valor) -> str:
    if valor is None or pd.isna(valor):
        return ""
    return str(valor).strip()


def data_banco(valor) -> str | None:
    if valor is None or pd.isna(valor) or valor == "":
        return None
    if isinstance(valor, str):
        texto = valor.strip()
        return texto[:10] if texto else None
    if isinstance(valor, pd.Timestamp):
        return None if pd.isna(valor) else valor.date().isoformat()
    if hasattr(valor, "isoformat"):
        return valor.isoformat()[:10]
    return str(valor)[:10]


def valor_banco(valor) -> float:
    if valor is None or pd.isna(valor) or valor == "":
        return 0.0
    return round(float(valor), 2)


def data_iso(valor) -> date | None:
    if valor is None or valor is pd.NaT:
        return None
    try:
        if pd.isna(valor):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(valor, pd.Timestamp):
        return valor.date()
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor).strip()
    if not texto or texto.lower() == "none":
        return None
    texto = texto[:10]
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    parsed = pd.to_datetime(texto, errors="coerce", dayfirst=True)
    if pd.isna(parsed):
        return None
    return parsed.date()


def pagamento_cobre(pago: float, devido: float) -> bool:
    return devido > 0 and pago + 0.004 >= devido


def baixa_recente(quando: date | None, hoje: date | None = None) -> bool:
    if quando is None:
        return False
    return (hoje or date.today()) - quando <= timedelta(days=DIAS_EDICAO_BAIXA)


DIAS_TOPO_VENCIDO = 3
DESTAQUE_DIAS = "background-color: #9f1239; color: #ffffff; font-weight: 700"


def dias_em_atraso(vencimento, quitado, hoje: date | None = None) -> int | None:
    if texto_banco(quitado).casefold() == "sim":
        return None
    quando = data_iso(vencimento)
    if quando is None:
        return None
    dias = ((hoje or date.today()) - quando).days
    if dias <= 0:
        return None
    return dias


def chave_ordem_receber(vencimento, quitado, hoje: date | None = None) -> tuple[int, int]:
    hoje = hoje or date.today()
    quando = data_iso(vencimento)
    pago = texto_banco(quitado).casefold() == "sim"
    if pago:
        return (3, 0)
    if quando is None:
        return (2, 0)
    dias = (hoje - quando).days
    if 1 <= dias <= DIAS_TOPO_VENCIDO:
        return (0, -quando.toordinal())
    if dias > DIAS_TOPO_VENCIDO:
        return (1, quando.toordinal())
    return (2, quando.toordinal())


def ordenar_contas_receber(
    frame: pd.DataFrame,
    vencimento: str = "vencimento",
    quitado: str = "quitado",
    manter_aberto: list[bool] | None = None,
) -> pd.DataFrame:
    if frame.empty or vencimento not in frame.columns or quitado not in frame.columns:
        return frame
    hoje = date.today()
    chaves = []
    for indice, (quando, situacao) in enumerate(zip(frame[vencimento], frame[quitado], strict=True)):
        if manter_aberto and indice < len(manter_aberto) and manter_aberto[indice]:
            situacao = "Nao"
        chaves.append(chave_ordem_receber(quando, situacao, hoje))
    ordem = pd.DataFrame(chaves, index=frame.index, columns=["_grupo", "_posicao"])
    saida = frame.copy()
    saida["_grupo"] = ordem["_grupo"]
    saida["_posicao"] = ordem["_posicao"]
    return saida.sort_values(["_grupo", "_posicao"], kind="mergesort").drop(columns=["_grupo", "_posicao"])


def ordenar_busca_lancamento(
    frame: pd.DataFrame,
    em_aberto: list[bool] | None = None,
) -> pd.DataFrame:
    if frame.empty or "vencimento" not in frame.columns:
        return frame
    hoje = date.today()
    if em_aberto is None:
        em_aberto = [str(valor or "").strip().casefold() != "sim" for valor in frame["quitado"]]
    pagamentos = frame["data_pagamento"] if "data_pagamento" in frame.columns else [None] * len(frame)
    identificadores = frame["id"] if "id" in frame.columns else [0] * len(frame)
    chaves = []
    for vencimento, pagamento, aberto, identificador in zip(
        frame["vencimento"], pagamentos, em_aberto, identificadores, strict=True
    ):
        quando = data_iso(vencimento)
        pago_em = data_iso(pagamento)
        vencido = bool(aberto) and quando is not None and (hoje - quando).days > 0
        try:
            codigo = int(identificador)
        except (TypeError, ValueError):
            codigo = 0
        if vencido:
            grupo = 0
            posicao = quando.toordinal()
            desempate = codigo
        elif aberto:
            grupo = 1
            posicao = quando.toordinal() if quando is not None else 10**12
            desempate = codigo
        else:
            grupo = 2
            posicao = -pago_em.toordinal() if pago_em is not None else 10**12
            desempate = -codigo
        chaves.append((grupo, posicao, desempate))
    ordem = pd.DataFrame(chaves, index=frame.index, columns=["_grupo", "_posicao", "_id"])
    saida = frame.copy()
    saida["_grupo"] = ordem["_grupo"]
    saida["_posicao"] = ordem["_posicao"]
    saida["_id"] = ordem["_id"]
    return saida.sort_values(["_grupo", "_posicao", "_id"], kind="mergesort").drop(
        columns=["_grupo", "_posicao", "_id"]
    )


def _dias_celula(valor) -> int | None:
    if valor is None or valor is pd.NA:
        return None
    try:
        if pd.isna(valor):
            return None
    except TypeError:
        pass
    texto = str(valor).strip()
    if not texto or texto in {"—", "-", "None", "<NA>"}:
        return None
    try:
        numero = int(float(texto.replace(",", ".")))
    except ValueError:
        return None
    return numero if numero > 0 else None


def pintar_dias_vencidos(
    frame: pd.DataFrame,
    coluna: str,
    exceto: set[str] | None = None,
    faixa: str = "",
):
    if frame.empty or coluna not in frame.columns:
        return frame
    limite = int(pd.options.styler.render.max_elements)
    if frame.size > limite:
        pd.set_option("styler.render.max_elements", int(frame.size))
    pular = set(exceto or ())
    if not faixa:
        def cor_coluna(serie: pd.Series) -> list[str]:
            return [DESTAQUE_DIAS if _dias_celula(valor) else "" for valor in serie]

        return frame.style.apply(cor_coluna, subset=[coluna])

    def cor(linha):
        numero = _dias_celula(linha.get(coluna))
        saida = []
        for nome in linha.index:
            if nome in pular:
                saida.append("")
            elif nome == coluna and numero is not None:
                saida.append(DESTAQUE_DIAS)
            elif faixa and numero is not None:
                saida.append(faixa)
            else:
                saida.append("")
        return saida

    return frame.style.apply(cor, axis=1)


def serie_dias_vencidos(frame: pd.DataFrame) -> pd.Series:
    hoje = date.today()
    if frame.empty:
        return pd.Series(dtype="Int64")
    valores = [
        dias_em_atraso(vencimento, quitado, hoje)
        for vencimento, quitado in zip(frame["vencimento"], frame["quitado"], strict=True)
    ]
    return pd.Series(valores, index=frame.index, dtype="Int64")


def com_dias_vencidos(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty or "vencimento" not in frame.columns or "quitado" not in frame.columns:
        return frame
    saida = frame.copy()
    saida["dias_vencidos"] = serie_dias_vencidos(saida)
    colunas = [coluna for coluna in saida.columns if coluna != "dias_vencidos"]
    if "vencimento" in colunas:
        colunas.insert(colunas.index("vencimento") + 1, "dias_vencidos")
    else:
        colunas.append("dias_vencidos")
    return saida[colunas]


def regra_baixa(pago: float, devido: float, quitado: str, pagamento: date | None) -> tuple[str, date | None, bool]:
    if pagamento_cobre(pago, devido):
        return "Sim", pagamento or date.today(), False
    bloqueou = quitado.casefold() == "sim" or pagamento is not None
    return "Nao", None, bloqueou


def normalizar_baixas(editado: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    saida = editado.copy()
    bloqueadas: list[str] = []
    for indice, linha in saida.iterrows():
        pago = valor_banco(linha.valor_pago)
        devido = valor_banco(linha.valor)
        quitado, pagamento, bloqueou = regra_baixa(
            pago,
            devido,
            texto_banco(linha.quitado) or "Nao",
            data_iso(linha.dt_pagamento),
        )
        saida.at[indice, "quitado"] = quitado
        saida.at[indice, "dt_pagamento"] = pd.NaT if pagamento is None else pd.Timestamp(pagamento)
        saida.at[indice, "saldo"] = round(devido - pago, 2)
        if bloqueou:
            numero = numero_os(linha.os)
            bloqueadas.append(str(numero) if numero is not None else str(int(linha.id)))
    return saida, bloqueadas


def assinatura_baixa(frame: pd.DataFrame) -> tuple:
    linhas = []
    for linha in frame.itertuples(index=False):
        linhas.append(
            (
                int(linha.id),
                texto_banco(linha.quitado).casefold(),
                data_iso(linha.dt_pagamento),
                valor_banco(linha.valor_pago),
            )
        )
    return tuple(linhas)


def texto_km(valor) -> str:
    if valor is None:
        return "sem km"
    try:
        if pd.isna(valor):
            return "sem km"
    except TypeError:
        pass
    texto = str(valor).strip()
    if not texto or texto.lower() == "none":
        return "sem km"
    try:
        numero = float(texto)
    except ValueError:
        return f"{texto} km"
    if numero.is_integer():
        return f"{inteiro(numero)} km"
    return f"{numero:.1f}".replace(".", ",") + " km"


def _resumo_log(valor: str, limite: int = 80) -> str:
    texto = valor.strip()
    if not texto:
        return "vazio"
    if len(texto) <= limite:
        return texto
    return texto[:limite].rstrip() + "…"


def _sim_nao(valor: str) -> str:
    return "Sim" if valor.casefold() == "sim" else "Não"


def _descricao_baixa(linha, antes, quitado: str, pagamento: str | None, pago: float, obs: str) -> str:
    os_num = texto_banco(getattr(linha, "os", "")) or "sem número"
    cliente = texto_banco(getattr(linha, "nome", "")) or "sem cliente"
    partes: list[str] = []
    antes_pago = valor_banco(antes["valor_pago"])
    if antes_pago != pago:
        partes.append(f"valor pago de {brl(antes_pago)} para {brl(pago)}")
    antes_quitado = texto_banco(antes["quitado"]) or "Nao"
    if antes_quitado.casefold() != quitado.casefold():
        partes.append(f"quitado de {_sim_nao(antes_quitado)} para {_sim_nao(quitado)}")
    antes_data = data_banco(antes["dt_pagamento"])
    if antes_data != pagamento:
        partes.append(
            f"data de pagamento de {data_br(antes_data) or 'vazia'} para {data_br(pagamento) or 'vazia'}"
        )
    antes_obs = texto_banco(antes["obs_conta"])
    if antes_obs != obs:
        partes.append(f"observação de {_resumo_log(antes_obs)} para {_resumo_log(obs)}")
    mudancas = "; ".join(partes) if partes else "dados da baixa"
    return f"OS {os_num}, {cliente}, conta {int(linha.id)}: {mudancas}."


def gravar_baixas(editado: pd.DataFrame, original: pd.DataFrame) -> int:
    base = original.set_index("id")
    alteradas = 0
    with engine().begin() as conn:
        for linha in editado.itertuples(index=False):
            chave = int(linha.id)
            antes = base.loc[chave]
            pago = valor_banco(linha.valor_pago)
            quitado, quando, _bloqueou = regra_baixa(
                pago,
                valor_banco(linha.valor),
                texto_banco(linha.quitado) or "Nao",
                data_iso(linha.dt_pagamento),
            )
            pagamento = None if quando is None else quando.isoformat()
            obs = texto_banco(linha.obs_conta)
            if (
                texto_banco(antes["quitado"]).casefold() == quitado.casefold()
                and data_banco(antes["dt_pagamento"]) == pagamento
                and valor_banco(antes["valor_pago"]) == pago
                and texto_banco(antes["obs_conta"]) == obs
            ):
                continue
            conn.execute(
                text(
                    """
                    UPDATE oficina_financeiro
                    SET quitado = :quitado,
                        dt_pagamento = :pagamento,
                        valor_pago = :pago,
                        obs_conta = :obs
                    WHERE id = :id
                    """
                ),
                {
                    "quitado": quitado,
                    "pagamento": pagamento,
                    "pago": pago,
                    "obs": obs or None,
                    "id": chave,
                },
            )
            registrar_log(
                "Baixa",
                _descricao_baixa(linha, antes, quitado, pagamento, pago, obs),
                conn=conn,
            )
            alteradas += 1
    return alteradas


def pedir_os(origem: str, chave: str) -> None:
    click = st.session_state.get(chave)
    if click is None:
        return
    try:
        rotulo = click.label
    except AttributeError:
        rotulo = click["label"]
    numero = numero_os(rotulo)
    if numero is None:
        return
    st.session_state.fin_os_perguntar = numero
    st.session_state.fin_os_aberta = None
    st.session_state.fin_origem = origem


def voltar_financeiro() -> None:
    st.session_state.fin_rolar = st.session_state.get("fin_origem") or "abertas"
    st.session_state.fin_os_perguntar = None
    st.session_state.fin_os_aberta = None


def dispensar_os() -> None:
    if st.session_state.get("fin_os_perguntar") or st.session_state.get("fin_os_aberta"):
        st.session_state.fin_rolar = st.session_state.get("fin_origem") or "abertas"
    st.session_state.fin_os_perguntar = None
    st.session_state.fin_os_aberta = None


def observacoes_os(bloco: pd.DataFrame) -> list[str]:
    textos: list[str] = []
    if bloco.empty or "obs" not in bloco.columns:
        return textos
    for texto in bloco["obs"].dropna().map(repair_text):
        limpo = str(texto).strip()
        if limpo and limpo not in textos:
            textos.append(limpo)
    return textos


def servicos_da_os(bloco: pd.DataFrame) -> pd.DataFrame:
    colunas = ["descricao", "mecanico", "quantidade", "valor_unitario", "valor_total"]
    if bloco.empty:
        return pd.DataFrame(columns=colunas)
    tem_item = (
        bloco["descricao"].notna()
        | bloco["mecanico"].notna()
        | bloco["quantidade"].notna()
        | bloco["valor_total"].notna()
    )
    return bloco.loc[tem_item, colunas]


def _numero_documento(valor) -> float | None:
    if valor is None:
        return None
    try:
        if pd.isna(valor):
            return None
    except TypeError:
        pass
    return round(float(valor), 2)


def _conta_do_documento(frame: pd.DataFrame, coluna: str, alvo: float | None) -> dict | None:
    if frame.empty:
        return None

    def aberta(linha) -> bool:
        return str(linha["quitado"] or "").strip().casefold() != "sim"

    registros = [frame.iloc[indice] for indice in range(len(frame))]
    pool = [linha for linha in registros if aberta(linha)] or registros
    if alvo is not None:
        for linha in pool:
            valor = _numero_documento(linha[coluna])
            if valor is not None and abs(valor - alvo) < 0.02:
                return {
                    "id": int(linha["id"]),
                    "quitado": linha["quitado"],
                    "valor": valor,
                    "vencimento": linha["vencimento"],
                }
    linha = pool[0]
    return {
        "id": int(linha["id"]),
        "quitado": linha["quitado"],
        "valor": _numero_documento(linha[coluna]),
        "vencimento": linha["vencimento"],
    }


def valor_documento_os(numero: int) -> float | None:
    total = scalar("SELECT SUM(valor_total) FROM oficina_os WHERE id_os = ?", (numero,))
    valor = _numero_documento(total)
    if valor:
        return valor
    conta = conta_baixa_os(numero, None)
    if conta and conta["valor"]:
        return conta["valor"]
    return valor


def conta_baixa_os(numero: int, alvo: float | None) -> dict | None:
    frame = query(
        """
        SELECT id, quitado, valor, vencimento
        FROM oficina_financeiro
        WHERE ltrim(CAST(os AS text), '0') = ?
          AND lower(COALESCE(tipo, '')) = 'receita'
        ORDER BY id
        """,
        (str(int(numero)),),
    )
    return _conta_do_documento(frame, "valor", alvo)


def valor_documento_pedido(codigo: str) -> float | None:
    detalhe = detalhe_do_pedido(codigo)
    valor = _numero_documento(detalhe.get("valor_total"))
    if valor:
        return valor
    conta = conta_baixa_pedido(codigo, None)
    if conta and conta["valor"]:
        return conta["valor"]
    return valor


def conta_baixa_pedido(codigo: str, alvo: float | None) -> dict | None:
    chave = _chave_numero(codigo)
    if not chave:
        return None
    frame = query(
        f"""
        SELECT id, quitado, valor_liquido, vencimento
        FROM next_lancamento
        WHERE tipo = 'receber'
          AND {_PEDIDO_NO_HISTORICO} = ?
        ORDER BY id
        """,
        (chave,),
    )
    return _conta_do_documento(frame, "valor_liquido", alvo)


def mostrar_destaque_documento(rotulo: str, valor: float | None, vencimento, quitado) -> None:
    dias = dias_em_atraso(vencimento, quitado)
    quando = data_br(vencimento) or "Sem vencimento"
    pago = str(quitado or "").strip().casefold() == "sim"
    if dias:
        fundo = "#9f1239"
        numero_dias = str(dias)
        legenda_dias = "Dias vencidos"
    elif pago:
        fundo = "#0c6b4d"
        numero_dias = "Quitada"
        legenda_dias = "Situação"
    elif data_iso(vencimento) is not None:
        fundo = "#0c6b4d"
        numero_dias = "Em dia"
        legenda_dias = "Dias vencidos"
    else:
        fundo = "#16324f"
        numero_dias = "—"
        legenda_dias = "Dias vencidos"
    valor_txt = brl(valor) if valor is not None else "—"
    st.html(
        f"""
        <div style="background:{fundo};color:#f4fbf7;border-radius:12px;padding:0.9rem 1.1rem;margin:0 0 0.85rem;">
          <div style="font-size:0.95rem;font-weight:700;">{html.escape(rotulo)}</div>
          <div style="display:flex;gap:1.8rem;flex-wrap:wrap;margin-top:0.4rem;">
            <div>
              <div style="font-size:0.78rem;opacity:0.85;">Valor</div>
              <div style="font-size:1.7rem;font-weight:800;line-height:1.15;">{html.escape(valor_txt)}</div>
            </div>
            <div>
              <div style="font-size:0.78rem;opacity:0.85;">{html.escape(legenda_dias)}</div>
              <div style="font-size:1.7rem;font-weight:800;line-height:1.15;">{html.escape(numero_dias)}</div>
            </div>
            <div>
              <div style="font-size:0.78rem;opacity:0.85;">Vencimento</div>
              <div style="font-size:1.7rem;font-weight:800;line-height:1.15;">{html.escape(quando)}</div>
            </div>
          </div>
        </div>
        """
    )


def destaque_os_oficina(numero: int) -> None:
    valor = valor_documento_os(numero)
    conta = conta_baixa_os(numero, valor)
    mostrar_destaque_documento(
        f"O.S. {numero}",
        valor,
        conta["vencimento"] if conta else None,
        conta["quitado"] if conta else "",
    )


def destaque_pedido(codigo: str) -> None:
    valor = valor_documento_pedido(codigo)
    conta = conta_baixa_pedido(codigo, valor)
    mostrar_destaque_documento(
        f"Pedido {_chave_numero(codigo)}",
        valor,
        conta["vencimento"] if conta else None,
        conta["quitado"] if conta else "",
    )


def abrir_baixa_pedido(conta_id: int, quitado: bool) -> None:
    st.session_state.fin_os_perguntar = None
    st.session_state.fin_os_aberta = None
    st.session_state.modulo = "pv"
    st.session_state.tela_next = "receber"
    st.session_state.menu_next_aberto = "Financeiro"
    st.session_state.tela_next_rotulo = "Financeiro · Contas a receber"
    st.session_state.next_fin_lista = "receber"
    st.session_state.nx_visualizar = "Contas a receber"
    abrir_baixa_next(int(conta_id), ver=quitado)
    st.rerun()


def botao_baixa_pedido(codigo: str, chave: str) -> None:
    numero = _chave_numero(codigo)
    valor = valor_documento_pedido(numero)
    conta = conta_baixa_pedido(numero, valor)
    if not conta:
        st.caption(f"Sem conta de baixa do pedido {numero}.")
        return
    quitado = str(conta["quitado"] or "").strip().casefold() == "sim"
    if st.button(f"Baixa do pedido {numero}", type="primary", key=chave):
        abrir_baixa_pedido(int(conta["id"]), quitado)


def mostrar_baixas_pedidos(numeros: str, chave: str) -> None:
    partes = [parte.strip() for parte in (numeros or "").split(",") if parte.strip() and parte.strip() != "—"]
    if not partes:
        st.caption("Sem pedido vinculado para abrir a baixa.")
        return
    for pedido in partes:
        botao_baixa_pedido(pedido, f"{chave}_{pedido}")


def mostrar_baixa_documentos_pedido(codigo: str, detalhe: dict) -> None:
    pedido = _chave_numero(codigo)
    valor_pedido = valor_documento_pedido(pedido)
    conta_pedido = conta_baixa_pedido(pedido, valor_pedido)
    ordens = []
    for parte in str(_texto_detalhe(detalhe.get("os_oficina")) or "").split(","):
        numero = numero_os(parte)
        if numero is not None and numero not in ordens:
            ordens.append(numero)
    st.markdown("**Valor de cada documento**")
    st.caption("O valor mostrado é só o daquele documento. A baixa completa abre no botão.")
    colunas = st.columns(1 + len(ordens))
    with colunas[0]:
        st.metric(f"Pedido {pedido}", brl(valor_pedido) if valor_pedido is not None else "—")
        quitado = bool(conta_pedido) and str(conta_pedido["quitado"] or "").strip().casefold() == "sim"
        if conta_pedido and st.button("Baixa do pedido", type="primary", key=f"baixa_ped_card_{pedido}"):
            abrir_baixa_pedido(int(conta_pedido["id"]), quitado)
        elif not conta_pedido:
            st.caption("Sem conta de baixa deste pedido.")
    for indice, numero in enumerate(ordens, start=1):
        valor_os = valor_documento_os(numero)
        conta_os = conta_baixa_os(numero, valor_os)
        with colunas[indice]:
            st.metric(f"O.S. {numero}", brl(valor_os) if valor_os is not None else "—")
            if conta_os and st.button("Baixa da O.S.", type="primary", key=f"baixa_os_card_{pedido}_{numero}"):
                st.session_state.modulo = "os"
                st.session_state.aba = ABA_FIN
                st.session_state.cruz_doc_id = None
                st.session_state.nx_pedido_da_conta = False
                st.session_state.nx_os_da_conta = False
                quitado_os = str(conta_os["quitado"] or "").strip().casefold() == "sim"
                abrir_baixa(int(conta_os["id"]), ver=quitado_os)
                st.rerun()
            elif not conta_os:
                st.caption("Sem conta de baixa desta O.S.")


def mostrar_cartao_pedido(codigo: str, detalhe: dict) -> None:
    mostrar_vinculo_pedido(codigo, detalhe)
    chave = sem_acento(_chave_numero(codigo)).replace(" ", "_")
    with st.container(border=True):
        st.markdown("**Vínculos**")
        mostrar_codigos_vinculados(
            f"ped_card_{chave}",
            _chave_numero(codigo),
            _texto_detalhe(detalhe.get("codorcamento")),
            _texto_detalhe(detalhe.get("codos")),
            _texto_detalhe(detalhe.get("os_oficina")),
            texto_os_top(_texto_detalhe(detalhe.get("observacoes"))),
        )
        mostrar_bloco_notas(mapa_notas_pedido([_chave_numero(codigo)]).get(_chave_numero(codigo), ""))
        mostrar_baixa_documentos_pedido(codigo, detalhe)


def mostrar_baixa_documentos_os(numero: int) -> None:
    itens = pedidos_ligados("os_oficina", str(numero))
    pedidos = []
    for item in itens:
        codigo = _chave_numero(item.get("pedido"))
        if codigo and codigo not in pedidos:
            pedidos.append(codigo)
    valor_os = valor_documento_os(numero)
    conta_os = conta_baixa_os(numero, valor_os)
    st.markdown("**Valor de cada documento**")
    st.caption("O valor mostrado é só o daquele documento. A baixa completa abre no botão.")
    colunas = st.columns(1 + len(pedidos))
    with colunas[0]:
        st.metric(f"O.S. {numero}", brl(valor_os) if valor_os is not None else "—")
        if conta_os and colunas[0].button("Baixa da O.S.", type="primary", key=f"baixa_os_{numero}"):
            st.session_state.aba = ABA_FIN
            quitado_os = str(conta_os["quitado"] or "").strip().casefold() == "sim"
            abrir_baixa(int(conta_os["id"]), ver=quitado_os)
            st.rerun()
        elif not conta_os:
            st.caption("Sem conta de baixa desta O.S.")
    for indice, pedido in enumerate(pedidos, start=1):
        valor_pedido = valor_documento_pedido(pedido)
        conta_pedido = conta_baixa_pedido(pedido, valor_pedido)
        with colunas[indice]:
            st.metric(f"Pedido {pedido}", brl(valor_pedido) if valor_pedido is not None else "—")
            quitado = bool(conta_pedido) and str(conta_pedido["quitado"] or "").strip().casefold() == "sim"
            if conta_pedido and st.button(
                "Baixa do pedido",
                type="primary",
                key=f"baixa_ped_{numero}_{pedido}",
            ):
                abrir_baixa_pedido(int(conta_pedido["id"]), quitado)
            elif not conta_pedido:
                st.caption("Sem conta de baixa deste pedido.")


def render_os(numero: int) -> None:
    existe = int(scalar("SELECT COUNT(*) FROM oficina_os WHERE id_os = ?", (numero,)) or 0)
    if not existe:
        st.warning(f"A OS {numero} não está no histórico de ordens.")
        return
    destaque_os_oficina(numero)
    mostrar_pedidos_da_os("oficina", str(numero))
    cab = query(
        f"""
        SELECT MAX(nome_cliente) AS nome_cliente,
               COALESCE(NULLIF(TRIM(MAX(placa)), ''), NULLIF(TRIM(MAX(placa_veiculo)), '')) AS placa,
               MAX(km) AS km,
               NULLIF(TRIM(COALESCE(MAX(marca), '') || ' ' || COALESCE(MAX(modelo), '')), '') AS veiculo,
               MAX(data_entrada) AS data_entrada,
               MAX(data_saida) AS data_saida,
               MAX({SITUACAO_SQL}) AS situacao,
               string_agg(NULLIF(TRIM(obs), ''), E'\n') AS obs
        FROM oficina_os
        WHERE id_os = ?
        """,
        (numero,),
    )
    linha = cab.iloc[0]
    vinculos = codigos_do_vinculo(pedidos_ligados("os_oficina", str(numero)))
    with st.container(border=True):
        st.markdown("**Vínculos**")
        mostrar_codigos_vinculados(
            f"ofi_{numero}",
            vinculos["pedido"],
            vinculos["orcamento"],
            vinculos["os_next"],
            _juntar_codigos([str(numero), vinculos["os_oficina"]]),
            juntar_numeros(texto_os_top(_texto_detalhe(linha.obs)), vinculos.get("os_top")),
        )
        mostrar_bloco_notas(mapa_notas_os_oficina([str(numero)]).get(str(numero), ""))
        mostrar_baixa_documentos_os(numero)
    st.table(
        {
            "Cliente": texto_limpo(linha.nome_cliente),
            "Placa": texto_limpo(linha.placa),
            "Km": texto_km(linha.km),
            "Veículo": texto_limpo(linha.veiculo),
            "Entrada": data_br(linha.data_entrada),
            "Saída": data_br(linha.data_saida) or "sem saída",
            "Situação": texto_limpo(linha.situacao),
        },
        border="horizontal",
    )
    bloco = query(
        """
        SELECT obs, descricao, mecanico, quantidade, valor_unitario, valor_total
        FROM oficina_os
        WHERE id_os = ?
        ORDER BY id
        """,
        (numero,),
    )
    observacoes = observacoes_os(bloco)
    texto_cruz, refs_cruz = cruzamento_grupo(os_oficina=str(numero))
    nota_os = "\n\n".join(observacoes)
    nota_os = juntar_obs_cruzamento(nota_os, texto_cruz) or "Sem observações."
    st.markdown("**Observações**")
    if refs_cruz:
        esquerda, direita = st.columns([3, 1.4], vertical_alignment="top")
        with esquerda:
            st.text_area(
                "Observações",
                value=nota_os,
                height=140,
                disabled=True,
                label_visibility="collapsed",
                key=f"obs_fin_{numero}",
            )
        with direita:
            st.markdown("**Documentos**")
            mostrar_botoes_cruzamento(refs_cruz, f"os_fin_{numero}")
    else:
        st.text_area(
            "Observações",
            value=nota_os,
            height=120,
            disabled=True,
            label_visibility="collapsed",
            key=f"obs_fin_{numero}",
        )
    total_servicos = pd.to_numeric(bloco["valor_total"], errors="coerce").fillna(0).sum()
    with st.container(border=True):
        st.markdown("**Totais**")
        st.metric("Total dos serviços", brl(total_servicos))
        mostrar_pago_em_aberto(
            f"O.S. O. Integrada {numero}",
            pedido=vinculos["pedido"],
            os_oficina=_juntar_codigos([str(numero), vinculos["os_oficina"]]),
            os_next=vinculos["os_next"],
            os_top=juntar_numeros(texto_os_top(_texto_detalhe(linha.obs)), vinculos.get("os_top")),
        )
    itens = servicos_da_os(bloco).rename(columns=OS_DETALHE_NOMES)
    if itens.empty:
        st.caption("Nenhum item ou serviço lançado nesta O.S.")
        return
    mostrar_planilha(
        format_frame(itens),
        width="stretch",
        hide_index=True,
        column_config=column_config(list(itens.columns)),
        alt=f"Serviços da OS {numero}",
    )


@st.dialog("Ordem de serviço", width="large", on_dismiss=dispensar_os)
def dialogo_os() -> None:
    numero = numero_os(st.session_state.get("fin_os_perguntar"))
    if numero is None:
        return
    if st.session_state.get("fin_os_aberta") != numero:
        st.write(f"Deseja ver a OS {numero} completa?")
        confirmar, cancelar = st.columns(2)
        if cancelar.button("Não", width="stretch", key="nao_ver_os"):
            voltar_financeiro()
            st.rerun()
        if confirmar.button("Ver OS completa", type="primary", width="stretch", key="ver_os_completa"):
            st.session_state.fin_os_aberta = numero
            st.rerun(scope="fragment")
        return
    rotulo_voltar = (
        "Voltar à lista" if st.session_state.get("fin_origem") == "ordens" else "Voltar ao financeiro"
    )
    if st.button(rotulo_voltar, type="primary", key="voltar_fin_os"):
        voltar_financeiro()
        st.rerun()
    st.subheader(f"O.S. O. Integrada {numero}")
    render_os(numero)


def coluna_os(origem: str, chave: str):
    return st.column_config.ButtonColumn(
        "O.S.",
        type="primary",
        pinned=True,
        help="Clique para ver a OS completa",
        on_click=pedir_os,
        kwargs={"origem": origem, "chave": chave},
        key=chave,
    )


def ancora_fin(nome: str) -> None:
    st.html(f'<div id="fin-{nome}" style="scroll-margin-top:80px"></div>')


def limpar_pesquisa_fin() -> None:
    st.session_state.fin_termo = ""
    st.session_state.fin_termo_campo = ""
    st.session_state.os_opcao = "Em aberto"
    st.session_state.os_venc_de = None
    st.session_state.os_venc_ate = None
    st.session_state.os_baixa_de = None
    st.session_state.os_baixa_ate = None
    st.rerun()


def pesquisa_financeiro() -> str:
    opcoes = [rotulo for _chave, rotulo in _opcoes_lancamento("receber")]
    st.session_state.setdefault("os_opcao", "Em aberto")
    if st.session_state.get("os_opcao") not in opcoes:
        st.session_state.os_opcao = "Em aberto"
    for chave in ("os_venc_de", "os_venc_ate", "os_baixa_de", "os_baixa_ate"):
        st.session_state.setdefault(chave, None)
    with st.form("pesquisa_fin", border=True):
        busca, status = st.columns([3.2, 1.3], vertical_alignment="bottom")
        termo_digitado = busca.text_input(
            "Buscar",
            key="fin_termo_campo",
            placeholder="Cliente, placa, O.S., pedido, nota fiscal, mecânico ou valor. Pode combinar.",
            persist_state="session",
        )
        status.selectbox("Status", opcoes, key="os_opcao")
        venc_de, venc_ate, baixa_de, baixa_ate, pesquisar, limpar = st.columns(
            [1, 1, 1, 1, 0.7, 0.7], vertical_alignment="bottom"
        )
        venc_de.date_input("Vencimento de", format="DD/MM/YYYY", key="os_venc_de")
        venc_ate.date_input("Vencimento até", format="DD/MM/YYYY", key="os_venc_ate")
        baixa_de.date_input("Baixa de", format="DD/MM/YYYY", key="os_baixa_de")
        baixa_ate.date_input("Baixa até", format="DD/MM/YYYY", key="os_baixa_ate")
        pesquisou = pesquisar.form_submit_button("Buscar", type="primary", width="stretch")
        limpar.form_submit_button("Limpar", width="stretch", on_click=limpar_pesquisa_fin)
    if pesquisou:
        st.session_state.fin_termo = str(termo_digitado or "").strip()
    termo = str(st.session_state.get("fin_termo") or "").strip()
    st.caption(
        "Combine cliente, placa, número da O.S., do pedido, da NF-e, da NFS-e, mecânico, observação e valor da dívida. "
        "Também combina com vencimento, baixa e status."
    )
    return termo


def tabela_contas(frame: pd.DataFrame, origem: str, chave: str) -> None:
    if frame.empty:
        st.info("Nenhuma conta encontrada com esses filtros.")
        return
    if "os" in frame.columns:
        chaves_os = ["" if numero_os(valor) is None else str(numero_os(valor)) for valor in frame["os"].tolist()]
        mapa_notas = mapa_notas_os_oficina(chaves_os)
        frame = frame.copy()
        frame.insert(
            list(frame.columns).index("os") + 1,
            "Notas",
            [mapa_notas.get(chave_os, "") or "—" for chave_os in chaves_os],
        )
    visivel = format_frame(com_dias_vencidos(frame))
    if "os" in visivel.columns:
        visivel["os"] = visivel["os"].map(
            lambda valor: "" if numero_os(valor) is None else str(numero_os(valor))
        )
    config = column_config(list(visivel.columns))
    if "os" in visivel.columns:
        config["os"] = coluna_os(origem, chave)
    st.caption("Clique no número da O.S. para abrir a ordem.")
    pagina = pagina_tabela(visivel, f"financeiro_{origem}")
    tabela = pintar_nao_pagas(pagina, {"os"}) if "quitado" in pagina.columns else pagina
    mostrar_planilha(
        tabela,
        width="stretch",
        hide_index=True,
        height=420,
        column_config=config,
        alt="Contas do financeiro",
    )
    st.download_button(
        "Baixar CSV deste resultado",
        data=visivel.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"oficina_financeiro_{origem}.csv",
        mime="text/csv",
        key=f"download_fin_{origem}",
    )


def clausula_historico(termo: str, params: list) -> str:
    termos = termos_busca(termo)
    if not termos:
        return ""
    partes = []
    for campo in ("nome_cliente", "placa", "placa_veiculo", "obs"):
        for item in termos:
            partes.append(comparar_busca(campo))
            params.append(like(item))
    for item in termos:
        anexar_busca_nota(partes, params, item, _sql_notas_os_oficina("oficina_os.id_os"))
    return " AND (" + " OR ".join(partes) + ")"


def consultar_historico(termo: str) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    params: list = []
    filtro = clausula_historico(termo, params)
    total = int(
        scalar(
            "SELECT COUNT(*) FROM (SELECT id_os FROM oficina_os WHERE 1=1"
            f"{filtro} GROUP BY id_os)",
            tuple(params),
        )
        or 0
    )
    cab = query(
        f"""
        SELECT id_os,
               MAX(nome_cliente) AS nome_cliente,
               COALESCE(NULLIF(TRIM(MAX(placa)), ''), NULLIF(TRIM(MAX(placa_veiculo)), '')) AS placa,
               MAX(km) AS km,
               NULLIF(TRIM(COALESCE(MAX(marca), '') || ' ' || COALESCE(MAX(modelo), '')), '') AS veiculo,
               MAX(data_entrada) AS data_entrada,
               MAX(data_saida) AS data_saida,
               MAX({SITUACAO_SQL}) AS situacao
        FROM oficina_os
        WHERE 1=1{filtro}
        GROUP BY id_os
        ORDER BY MAX(data_entrada) DESC, id_os DESC
        LIMIT 60
        """,
        tuple(params),
    )
    if cab.empty:
        return cab, cab, total
    ids = tuple(int(valor) for valor in cab["id_os"].tolist())
    marcas = ", ".join("?" for _ in ids)
    detalhes = query(
        f"""
        SELECT id, id_os, obs, descricao, mecanico, quantidade, valor_unitario, valor_total
        FROM oficina_os
        WHERE id_os IN ({marcas})
        ORDER BY id_os, id
        """,
        ids,
    )
    return cab, detalhes, total


def marcar_historico(ids: list[int], marcado: bool) -> None:
    for item in ids:
        st.session_state[f"hist_marca_{item}"] = marcado


def qtd_txt(valor) -> str:
    if valor is None or pd.isna(valor):
        return ""
    numero = float(valor)
    if numero.is_integer():
        return str(int(numero))
    return f"{numero:.2f}".replace(".", ",")


def html_historico(cab: pd.DataFrame, detalhes: pd.DataFrame, termo: str) -> str:
    clientes = []
    for nome in cab["nome_cliente"].map(texto_limpo):
        if nome and nome not in clientes:
            clientes.append(nome)
    placas = []
    for placa in cab["placa"].map(texto_limpo):
        if placa and placa not in placas:
            placas.append(placa)
    blocos = []
    total_geral = 0.0
    for registro in cab.itertuples(index=False):
        numero = int(registro.id_os)
        bloco = detalhes[detalhes["id_os"] == numero] if not detalhes.empty else detalhes
        servicos = servicos_da_os(bloco)
        linhas = []
        total = 0.0
        for item in servicos.itertuples(index=False):
            valor = 0.0 if pd.isna(item.valor_total) else float(item.valor_total)
            total += valor
            linhas.append(
                "<tr>"
                f"<td>{html.escape(texto_limpo(item.descricao))}</td>"
                f"<td>{html.escape(texto_limpo(item.mecanico))}</td>"
                f"<td>{html.escape(qtd_txt(item.quantidade))}</td>"
                f"<td style='text-align:right'>{html.escape(brl(item.valor_unitario))}</td>"
                f"<td style='text-align:right'>{html.escape(brl(valor))}</td>"
                "</tr>"
            )
        total_geral += total
        observacoes = observacoes_os(bloco)
        obs_html = ""
        if observacoes:
            obs_html = "<p class='meta'><strong>Observações:</strong> " + html.escape(" | ".join(observacoes)) + "</p>"
        corpo = (
            "".join(linhas)
            if linhas
            else "<tr><td colspan='5'>Nenhum serviço lançado.</td></tr>"
        )
        blocos.append(
            f"<h2>OS {numero}</h2>"
            "<p class='meta'>"
            f"Cliente: {html.escape(texto_limpo(registro.nome_cliente) or 'não informado')}"
            f" · Placa: {html.escape(texto_limpo(registro.placa) or 'não informada')}"
            f" · Km: {html.escape(texto_km(registro.km))}"
            f" · Veículo: {html.escape(texto_limpo(registro.veiculo) or 'não informado')}"
            "</p>"
            "<p class='meta'>"
            f"Entrada: {html.escape(data_br(registro.data_entrada) or 'não informada')}"
            f" · Saída: {html.escape(data_br(registro.data_saida) or 'sem saída')}"
            f" · Situação: {html.escape(texto_limpo(registro.situacao) or 'não informada')}"
            "</p>"
            f"{obs_html}"
            "<table><thead><tr>"
            "<th>Serviço</th><th>Mecânico</th><th>Qtd.</th><th>Valor unitário</th><th>Total</th>"
            "</tr></thead><tbody>"
            f"{corpo}"
            f"<tr><td colspan='4' class='total'>Total da OS</td><td class='total'>{html.escape(brl(total))}</td></tr>"
            "</tbody></table>"
        )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Histórico — {html.escape(TITULO)}</title>
<style>
body {{ font-family: Arial, sans-serif; color: #1c2430; margin: 24px; }}
h1 {{ font-size: 20px; margin-bottom: 4px; }}
h2 {{ font-size: 16px; margin: 18px 0 4px; }}
table {{ width: 100%; border-collapse: collapse; margin: 8px 0 4px; }}
th, td {{ border: 1px solid #d0d5dd; padding: 6px 8px; font-size: 12px; text-align: left; }}
th {{ background: #f4f6f8; }}
.total {{ text-align: right; font-weight: bold; }}
.meta {{ color: #475467; margin: 0 0 6px; }}
</style>
</head>
<body>
<h1>{html.escape(TITULO)}</h1>
<p class="meta">Histórico de ordens de serviço para o cliente · emitido em {date.today().strftime("%d/%m/%Y")}</p>
<p class="meta">Pesquisa: {html.escape(termo)} · Cliente: {html.escape(", ".join(clientes) or "não informado")} · Placa: {html.escape(", ".join(placas) or "não informada")}</p>
{"".join(blocos)}
<p class="total">Total geral das OS selecionadas: {html.escape(brl(total_geral))}</p>
</body>
</html>"""


def disparar_impressao(documento: str) -> None:
    payload = json.dumps(documento)
    st.html(
        "<script>"
        "const janela = window.open('', '_blank');"
        f"if (janela) {{ janela.document.open(); janela.document.write({payload}); janela.document.close(); janela.focus(); janela.print(); }}"
        "</script>",
        unsafe_allow_javascript=True,
    )


def painel_historico() -> None:
    st.subheader("Pesquisar histórico")
    if st.button("Fechar pesquisa", key="fechar_historico"):
        st.session_state.historico_aberto = False
        st.rerun()
    with st.form("pesquisa_historico", border=True):
        campo, acao = st.columns([4, 1], vertical_alignment="bottom")
        digitado = campo.text_input(
            "Placa, nome do cliente ou observação",
            key="historico_campo",
            placeholder="Placa, nome do cliente ou observação",
            persist_state="session",
        )
        enviou = acao.form_submit_button("Buscar", type="primary", width="stretch")
    if enviou:
        st.session_state.historico_termo = digitado.strip()
    termo = st.session_state.get("historico_termo", "").strip()
    if not termo:
        st.info("Digite a placa, o nome do cliente ou um trecho da observação e clique em Buscar.")
        return
    cab, detalhes, total = consultar_historico(termo)
    if cab.empty:
        st.warning("Nenhuma ordem de serviço encontrada para essa pesquisa.")
        return
    if total > len(cab):
        st.caption(f"Mostrando {inteiro(len(cab))} de {inteiro(total)} ordens. Refine a pesquisa para ver as demais.")
    else:
        st.caption(f"{inteiro(len(cab))} ordem(ns) de serviço. Marque as que devem sair na impressão.")
    ids = [int(valor) for valor in cab["id_os"].tolist()]
    marcar, limpar = st.columns(2)
    marcar.button("Marcar todas", key="hist_marcar", on_click=marcar_historico, args=(ids, True), width="stretch")
    limpar.button("Desmarcar", key="hist_limpar", on_click=marcar_historico, args=(ids, False), width="stretch")
    escolhidas = [item for item in ids if st.session_state.get(f"hist_marca_{item}")]
    documento = ""
    if escolhidas:
        selecionadas = cab[cab["id_os"].isin(escolhidas)]
        documento = html_historico(selecionadas, detalhes, termo)
        st.download_button(
            "Baixar relatório",
            data=documento.encode("utf-8"),
            file_name="historico-cliente.html",
            mime="text/html",
            key="hist_download",
        )
    imprimir = st.button(
        "Imprimir selecionadas",
        type="primary",
        key="hist_imprimir",
        disabled=not escolhidas,
    )
    if imprimir and documento:
        st.session_state.historico_imprimir = documento
    if not escolhidas:
        st.caption("Marque uma ou mais OS para imprimir o relatório do cliente.")
    for registro in cab.itertuples(index=False):
        numero = int(registro.id_os)
        bloco = detalhes[detalhes["id_os"] == numero] if not detalhes.empty else detalhes
        itens = servicos_da_os(bloco).rename(columns=OS_DETALHE_NOMES)
        with st.container(border=True):
            st.checkbox(
                f"Imprimir OS {numero}",
                key=f"hist_marca_{numero}",
                persist_state="session",
            )
            st.markdown(
                f"**OS {numero}** · {texto_limpo(registro.nome_cliente) or 'Sem cliente'} · "
                f"{texto_limpo(registro.placa) or 'sem placa'} · {texto_km(registro.km)}"
            )
            st.caption(
                f"Entrada {data_br(registro.data_entrada) or 'não informada'} · "
                f"Saída {data_br(registro.data_saida) or 'sem saída'} · "
                f"{texto_limpo(registro.veiculo) or 'veículo não informado'}"
            )
            observacoes = observacoes_os(bloco)
            if observacoes:
                st.caption("Observações: " + " | ".join(observacoes))
            if itens.empty:
                st.caption("Nenhum serviço lançado.")
                continue
            mostrar_planilha(
                format_frame(itens),
                width="stretch",
                hide_index=True,
                column_config=column_config(list(itens.columns)),
                alt=f"Serviços da OS {numero}",
            )
            total_os = pd.to_numeric(bloco["valor_total"], errors="coerce").fillna(0).sum()
            st.caption(f"Total da OS: {brl(total_os)}")
    pendente = st.session_state.pop("historico_imprimir", None)
    if isinstance(pendente, str) and pendente:
        disparar_impressao(pendente)


def config_baixas(origem: str, chave: str) -> dict:
    bloqueadas = [coluna for coluna in ABERTAS_COLS if coluna not in CAMPOS_BAIXA]
    config = {
        "id": None,
        "os": coluna_os(origem, chave),
        "nome": st.column_config.TextColumn("Cliente", disabled=True),
        "quitado": st.column_config.SelectboxColumn("Quitado", options=["Nao", "Sim"], required=True),
        "vencimento": st.column_config.DateColumn("Vencimento", format="DD/MM/YYYY", disabled=True),
        "dias_vencidos": st.column_config.NumberColumn("Dias vencidos", format="%d", disabled=True),
        "valor": st.column_config.NumberColumn("Valor", format="R$ %.2f", disabled=True),
        "valor_pago": st.column_config.NumberColumn("Valor pago", format="R$ %.2f", min_value=0, step=0.01),
        "saldo": st.column_config.NumberColumn("Saldo", format="R$ %.2f", disabled=True),
        "dt_pagamento": st.column_config.DateColumn("Dt pagamento", format="DD/MM/YYYY"),
        "obs_conta": st.column_config.TextColumn("Obs conta", width=170),
        "forma_pagamento": st.column_config.TextColumn("Forma de pagamento", disabled=True),
        "parcela": st.column_config.NumberColumn("Parcela", format="%d", disabled=True),
        "descricao": st.column_config.TextColumn("Descrição", disabled=True, width=170),
    }
    for coluna in bloqueadas:
        if coluna in config and isinstance(config[coluna], dict):
            config[coluna]["disabled"] = True
    return config


def preparar_editor(contas: pd.DataFrame) -> pd.DataFrame:
    editor = com_dias_vencidos(contas)[ABERTAS_COLS].copy()
    editor["quitado"] = editor["quitado"].map(
        lambda valor: "Sim" if texto_banco(valor).casefold() == "sim" else "Nao"
    )
    for coluna in ("nome", "obs_conta", "forma_pagamento", "descricao"):
        editor[coluna] = editor[coluna].map(lambda valor: "" if pd.isna(valor) else str(valor))
    editor["os"] = editor["os"].map(lambda valor: "" if numero_os(valor) is None else str(numero_os(valor)))
    editor["valor_pago"] = pd.to_numeric(editor["valor_pago"], errors="coerce").fillna(0)
    editor["valor"] = pd.to_numeric(editor["valor"], errors="coerce").fillna(0)
    editor["saldo"] = pd.to_numeric(editor["saldo"], errors="coerce").fillna(0)
    editor["dt_pagamento"] = pd.to_datetime(editor["dt_pagamento"], errors="coerce")
    editor["vencimento"] = pd.to_datetime(editor["vencimento"], errors="coerce")
    return editor


def mesmo_conjunto(rascunho, banco: pd.DataFrame) -> bool:
    if not isinstance(rascunho, pd.DataFrame) or "id" not in rascunho.columns:
        return False
    return set(rascunho["id"].astype(int)) == set(banco["id"].astype(int))


def documento_empresa(numero: str) -> str:
    digitos = "".join(caractere for caractere in numero if caractere.isdigit())
    if len(digitos) != 14:
        return numero
    return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:12]}-{digitos[12:]}"


def telefone_empresa(numero: str) -> str:
    digitos = "".join(caractere for caractere in numero if caractere.isdigit())
    if len(digitos) == 10:
        return f"({digitos[:2]}) {digitos[2:6]}-{digitos[6:]}"
    if len(digitos) == 11:
        return f"({digitos[:2]}) {digitos[2:7]}-{digitos[7:]}"
    return numero


def _grupo_extenso(numero: int) -> str:
    unidades = (
        "zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove",
        "dez", "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete",
        "dezoito", "dezenove",
    )
    dezenas = ("", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa")
    centenas = (
        "", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos",
        "seiscentos", "setecentos", "oitocentos", "novecentos",
    )
    if numero == 100:
        return "cem"
    centena, resto = divmod(numero, 100)
    partes: list[str] = []
    if centena:
        partes.append(centenas[centena])
    if resto:
        if resto < 20:
            partes.append(unidades[resto])
        else:
            dezena, unidade = divmod(resto, 10)
            partes.append(dezenas[dezena] + (f" e {unidades[unidade]}" if unidade else ""))
    return " e ".join(partes)


def _inteiro_extenso(numero: int) -> str:
    if numero == 0:
        return "zero"
    escalas = ((10**9, "bilhão", "bilhões"), (10**6, "milhão", "milhões"), (10**3, "mil", "mil"))
    partes: list[str] = []
    resto = numero
    for tamanho, singular, plural in escalas:
        quantidade, resto = divmod(resto, tamanho)
        if not quantidade:
            continue
        if tamanho == 1000 and quantidade == 1:
            partes.append("mil")
        else:
            nome = singular if quantidade == 1 else plural
            partes.append(f"{_grupo_extenso(quantidade)} {nome}")
    if resto:
        partes.append(_grupo_extenso(resto))
    return " e ".join(partes)


def reais_por_extenso(valor: float) -> str:
    centavos_totais = int(round(abs(float(valor)) * 100))
    reais, centavos = divmod(centavos_totais, 100)

    def moeda(quantidade: int, singular: str, plural: str) -> str:
        if quantidade <= 0:
            return ""
        return f"{_inteiro_extenso(quantidade)} {singular if quantidade == 1 else plural}"

    texto_reais = moeda(reais, "real", "reais")
    texto_centavos = moeda(centavos, "centavo", "centavos")
    if texto_reais and texto_centavos:
        return f"{texto_reais} e {texto_centavos}"
    return texto_reais or texto_centavos or "zero real"


def encargos_legais(saldo: float, dias: int | None) -> tuple[float, float]:
    if saldo <= 0 or not dias or dias <= 0:
        return 0.0, 0.0
    multa = round(saldo * MULTA_MORATORIA, 2)
    juros = round(saldo * JUROS_MORA_MES * (dias / 30), 2)
    return juros, multa


def separar_obs_encargos(obs: str) -> tuple[str, float | None, float | None]:
    marca = "[[encargos "
    if marca not in obs:
        return obs.strip(), None, None
    limpo, _, resto = obs.partition(marca)
    miolo = resto.split("]]", 1)[0]
    juros = multa = None
    for parte in miolo.split():
        if "=" not in parte:
            continue
        chave, texto = parte.split("=", 1)
        try:
            numero = round(float(texto), 2)
        except ValueError:
            continue
        if chave == "juros":
            juros = numero
        elif chave == "multa":
            multa = numero
    return limpo.strip(), juros, multa


def _eh_linha_pagamento(texto: str) -> bool:
    texto = texto.strip()
    if "—" not in texto:
        return False
    data, _, resto = texto.partition("—")
    data = data.strip()
    if not resto.strip().startswith("R$"):
        return False
    if data == "sem data":
        return True
    return len(data) == 10 and data[2] == "/" and data[5] == "/"


def linha_pagamento(quando: date | None, valor: float, quitar: bool) -> str:
    data = data_br(quando) or "sem data"
    tipo = "quitação" if quitar else "parcial"
    return f"{data} — {brl(valor)} ({tipo})"


def separar_historico_pagamentos(obs: str) -> tuple[str, list[str]]:
    linhas = obs.replace("\r\n", "\n").split("\n")
    indice = next((i for i, linha in enumerate(linhas) if linha.strip() == "Pagamentos:"), None)
    if indice is None:
        return obs.strip(), []
    nota = "\n".join(linhas[:indice]).strip()
    historico = []
    for linha in linhas[indice + 1 :]:
        if _eh_linha_pagamento(linha):
            historico.append(linha.strip())
        elif linha.strip():
            nota = f"{nota}\n{linha.strip()}".strip()
    return nota, historico


def montar_obs_pagamentos(nota: str, historico: list[str]) -> str:
    nota = nota.strip()
    if not historico:
        return nota
    bloco = "Pagamentos:\n" + "\n".join(historico)
    if nota:
        return f"{nota}\n{bloco}"
    return bloco


MARCA_CRUZAMENTO = "Cruzamento:"


def sem_cruzamento(obs: str) -> str:
    texto = (obs or "").replace("\r\n", "\n")
    if MARCA_CRUZAMENTO not in texto:
        return texto.strip()
    return texto.split(MARCA_CRUZAMENTO, 1)[0].strip()


def juntar_obs_cruzamento(obs: str, texto: str) -> str:
    base = sem_cruzamento(obs)
    bloco = (texto or "").strip()
    if not bloco:
        return base
    if base:
        return f"{base}\n{bloco}"
    return bloco


def historico_para_obs(obs: str, ja_pago: float, data_anterior: date | None) -> str:
    nota, historico = separar_historico_pagamentos(obs)
    if ja_pago <= 0.004:
        return nota
    if not historico:
        historico = [linha_pagamento(data_anterior, ja_pago, False)]
    return montar_obs_pagamentos(nota, historico)


def obs_com_novo_pagamento(
    obs: str,
    *,
    ja_pago: float,
    data_anterior: date | None,
    pago_desta: float,
    data_nova: date | None,
    quitar: bool,
    reabrir: bool,
) -> str:
    if reabrir or ja_pago <= 0.004 or pago_desta <= 0.004:
        return obs.strip()
    nota, historico = separar_historico_pagamentos(obs)
    if not historico:
        historico = [linha_pagamento(data_anterior, ja_pago, False)]
    historico.append(linha_pagamento(data_nova, pago_desta, quitar))
    return montar_obs_pagamentos(nota, historico)


def obs_com_encargos(obs: str, juros: float, multa: float, gravar_marca: bool) -> str | None:
    limpo, _, _ = separar_obs_encargos(obs)
    if gravar_marca:
        limpo = f"{limpo}\n[[encargos juros={juros:.2f} multa={multa:.2f}]]".strip()
    return limpo or None


def garantir_encargos() -> bool:
    if "fin_tem_encargos" in st.session_state:
        return bool(st.session_state.fin_tem_encargos)
    try:
        with engine().begin() as conn:
            conn.execute(text("ALTER TABLE oficina_financeiro ADD COLUMN IF NOT EXISTS juros double precision"))
            conn.execute(text("ALTER TABLE oficina_financeiro ADD COLUMN IF NOT EXISTS multa double precision"))
        st.session_state.fin_tem_encargos = True
    except Exception:
        st.session_state.fin_tem_encargos = False
    return bool(st.session_state.fin_tem_encargos)


def buscar_conta(conta_id: int) -> pd.Series | None:
    extra = ", juros, multa" if garantir_encargos() else ""
    frame = query(
        f"""
        SELECT id, os, nome, quitado, vencimento, valor, valor_pago, dt_pagamento,
               obs_conta, forma_pagamento, parcela, descricao, desconto,
               data_lancamento, emissao, departamento, documento, conta, tipo
               {extra}
        FROM oficina_financeiro
        WHERE id = ?
        """,
        (int(conta_id),),
    )
    if frame.empty:
        return None
    return frame.iloc[0]


def _encargos_salvos(linha: pd.Series) -> tuple[float, float, bool]:
    if "juros" in linha.index and (pd.notna(linha["juros"]) or pd.notna(linha["multa"])):
        return valor_banco(linha["juros"]), valor_banco(linha["multa"]), True
    _, juros, multa = separar_obs_encargos(texto_banco(linha["obs_conta"]))
    if juros is None and multa is None:
        return 0.0, 0.0, False
    return valor_banco(juros), valor_banco(multa), True


def abrir_os_da_conta(numero: int, origem: str) -> None:
    st.session_state.fin_baixa_id = None
    st.session_state.fin_os_perguntar = int(numero)
    st.session_state.fin_os_aberta = None
    st.session_state.fin_origem = origem


def abrir_baixa(conta_id: int, reabrir: bool = False, ver: bool = False) -> None:
    st.session_state.fin_os_perguntar = None
    st.session_state.fin_os_aberta = None
    st.session_state.fin_baixa_id = int(conta_id)
    st.session_state.fin_baixa_reabrir = bool(reabrir)
    st.session_state.fin_baixa_ver = bool(ver) and not reabrir
    st.session_state.fin_baixa_init = None


def fechar_baixa() -> None:
    st.session_state.fin_baixa_id = None
    st.session_state.fin_baixa_reabrir = False
    st.session_state.fin_baixa_ver = False
    st.session_state.baixa_estorno = None


def _sync_data_pagamento(conta_id: int) -> None:
    pago = valor_banco(st.session_state.get(f"bx_pago_{conta_id}"))
    if pago > 0 and st.session_state.get(f"bx_data_{conta_id}") is None:
        st.session_state[f"bx_data_{conta_id}"] = date.today()


def _recalcular_encargos(conta_id: int, saldo: float, dias: int | None) -> None:
    juros, multa = encargos_legais(saldo, dias)
    st.session_state[f"bx_juros_{conta_id}"] = juros
    st.session_state[f"bx_multa_{conta_id}"] = multa


def valor_divida_exibida(valor, pago, juros=0, multa=0) -> float:
    principal = valor_banco(valor)
    recebido = valor_banco(pago)
    acrescimo = valor_banco(juros) + valor_banco(multa)
    if acrescimo > 0:
        return round(max(0.0, principal + acrescimo - recebido), 2)
    return round(max(0.0, principal - recebido), 2)


def gravar_conta_baixa(
    conta_id: int,
    *,
    pago: float,
    juros: float,
    multa: float,
    quando: date | None,
    obs: str,
    quitar: bool,
    estorno: bool = False,
) -> None:
    tem_colunas = garantir_encargos()
    pagamento = None if quando is None else quando.isoformat()
    quitado = "Sim" if quitar else "Nao"
    obs_banco = obs_com_encargos(obs, juros, multa, gravar_marca=not tem_colunas)
    with engine().begin() as conn:
        colunas = "valor_pago, quitado, dt_pagamento, obs_conta, os, nome"
        if tem_colunas:
            colunas += ", juros, multa"
        antes = conn.execute(
            text(f"SELECT {colunas} FROM oficina_financeiro WHERE id = :id"),
            {"id": int(conta_id)},
        ).mappings().first()
        if antes is None:
            return
        registrar_alteracoes(
            "baixa_oficina",
            texto_banco(antes["os"]) or str(conta_id),
            {
                "quitado": texto_banco(antes.get("quitado")),
                "valor_pago": antes.get("valor_pago"),
                "data_pagamento": data_br(antes.get("dt_pagamento")),
                "juros": antes.get("juros") if "juros" in antes else "",
                "multa": antes.get("multa") if "multa" in antes else "",
                "obs_conta": texto_banco(antes.get("obs_conta")),
            },
            {
                "quitado": quitado,
                "valor_pago": round(pago, 2),
                "data_pagamento": data_br(pagamento),
                "juros": round(juros, 2),
                "multa": round(multa, 2),
                "obs_conta": obs,
            },
            conn,
        )
        campos = """
            quitado = :quitado,
            dt_pagamento = :pagamento,
            valor_pago = :pago,
            obs_conta = :obs
        """
        params = {
            "quitado": quitado,
            "pagamento": pagamento,
            "pago": round(pago, 2),
            "obs": obs_banco,
            "id": int(conta_id),
        }
        if tem_colunas:
            campos += ", juros = :juros, multa = :multa"
            params["juros"] = round(juros, 2)
            params["multa"] = round(multa, 2)
        conn.execute(
            text(f"UPDATE oficina_financeiro SET {campos} WHERE id = :id"),
            params,
        )
        os_num = texto_banco(antes["os"]) or "sem número"
        cliente = texto_banco(antes["nome"]) or "sem cliente"
        if estorno:
            evento = "Estorno"
            detalhe = (
                f"OS {os_num}, {cliente}, conta {int(conta_id)}: estorno da baixa, "
                f"valor que estava pago {brl(antes.get('valor_pago'))}. A conta voltou a ficar em aberto."
            )
        else:
            evento = "Baixa"
            situacao = "quitada" if quitar else "parcial"
            detalhe = (
                f"OS {os_num}, {cliente}, conta {int(conta_id)}: baixa {situacao}, "
                f"valor pago {brl(pago)}, juros {brl(juros)}, multa {brl(multa)}, "
                f"pagamento em {data_br(pagamento) or 'sem data'}."
            )
        registrar_log(evento, detalhe, conn=conn)


def _obs_sem_pagamentos(obs: str) -> str:
    limpo, _, _ = separar_obs_encargos(sem_cruzamento(obs))
    nota, _ = separar_historico_pagamentos(limpo)
    return nota


def estornar_baixa_oficina(conta_id: int) -> None:
    linha = buscar_conta(int(conta_id))
    if linha is None:
        return
    gravar_conta_baixa(
        int(conta_id),
        pago=0,
        juros=0,
        multa=0,
        quando=None,
        obs=_obs_sem_pagamentos(texto_banco(linha["obs_conta"])),
        quitar=False,
        estorno=True,
    )


def estornar_baixa_next(conta_id: int) -> None:
    linha = buscar_next(int(conta_id))
    if linha is None:
        return
    gravar_next_baixa(
        int(conta_id),
        pago=0,
        juros=0,
        multa=0,
        quando=None,
        obs=_obs_sem_pagamentos(texto_banco(linha["obs_conta"])),
        quitar=False,
        estorno=True,
    )


def conta_tem_baixa(linha: pd.Series) -> bool:
    quitado = str(linha.get("quitado") or "").strip().casefold() == "sim"
    return valor_banco(linha.get("valor_pago")) > 0.004 or quitado


def botoes_estorno(origem: str, conta_id: int, linha: pd.Series) -> None:
    if not conta_tem_baixa(linha):
        return
    if not usuario_financeiro():
        st.caption("Somente o administrador pode estornar a baixa parcial ou completa.")
        return
    chave = f"{origem}_{int(conta_id)}"
    if st.session_state.get("baixa_estorno") == chave:
        st.warning(
            "Estornar esta baixa? O valor pago, a data e a lista de pagamentos saem da observação. "
            "A conta volta a ficar em aberto, seja a baixa parcial ou completa."
        )
        confirma, cancela = st.columns(2)
        if confirma.button("Confirmar estorno", type="primary", width="stretch", key=f"ok_est_{chave}"):
            if origem == "next":
                estornar_baixa_next(int(conta_id))
                fechar_baixa_next()
            else:
                estornar_baixa_oficina(int(conta_id))
                fechar_baixa()
            st.session_state.baixa_estorno = None
            st.session_state.baixa_aviso_texto = "Baixa estornada. A conta voltou a ficar em aberto."
            st.cache_data.clear()
            st.rerun()
        if cancela.button("Cancelar", width="stretch", key=f"no_est_{chave}"):
            st.session_state.baixa_estorno = None
            st.rerun()
        return
    if st.button("Estornar baixa", width="stretch", key=f"est_{chave}"):
        st.session_state.baixa_estorno = chave
        st.rerun()


def _estilo_documento() -> str:
    return """
    body { font-family: Georgia, "Times New Roman", serif; color: #1c2430; margin: 28px; }
    header { border-bottom: 2px solid #145c45; padding-bottom: 12px; margin-bottom: 18px; }
    h1 { font-family: Arial, sans-serif; font-size: 20px; margin: 0; letter-spacing: 0.04em; }
    h2 { font-family: Arial, sans-serif; font-size: 16px; margin: 4px 0 0; color: #145c45; }
    .empresa { margin: 4px 0 0; font-family: Arial, sans-serif; font-size: 12px; color: #3d4a42; }
    table { width: 100%; border-collapse: collapse; margin: 12px 0; }
    th, td { border: 1px solid #c5d7ce; padding: 7px 8px; font-size: 13px; text-align: left; vertical-align: top; }
    th { width: 34%; background: #f4fbf7; font-family: Arial, sans-serif; }
    .texto { font-size: 14px; line-height: 1.45; text-align: justify; }
    .carimbo { margin-top: 16px; font-family: Arial, sans-serif; font-weight: 700; color: #145c45; }
    .assinatura { margin-top: 56px; width: 280px; border-top: 1px solid #1c2430; padding-top: 6px;
                  font-family: Arial, sans-serif; font-size: 12px; }
    """


def _cabecalho_documento(titulo_doc: str) -> str:
    cnpj = html.escape(documento_empresa(CNPJ_NUMERO))
    endereco = html.escape(ENDERECO_EMPRESA)
    telefone = html.escape(telefone_empresa(TELEFONE_NUMERO))
    nome = html.escape(TITULO.upper())
    return f"""
    <header>
      <h1>{nome}</h1>
      <p class="empresa">CNPJ {cnpj}<br>{endereco}<br>Telefone {telefone}</p>
      <h2>{html.escape(titulo_doc)}</h2>
    </header>
    """


def _linha_doc(rotulo: str, valor: str) -> str:
    return f"<tr><th>{html.escape(rotulo)}</th><td>{html.escape(valor or '—')}</td></tr>"


def _eh_pagamento(dados: dict) -> bool:
    return bool(dados.get("pagar"))


def _titulo_quitacao(dados: dict) -> str:
    return "COMPROVANTE DE PAGAMENTO" if _eh_pagamento(dados) else "RECIBO DE QUITAÇÃO"


def _texto_quitacao(dados: dict) -> str:
    pessoa = html.escape(dados["cliente"])
    valor = html.escape(dados["valor_pago"])
    extenso = html.escape(dados["extenso"])
    descricao = html.escape(dados["descricao"])
    documento = html.escape(dados["os"])
    if _eh_pagamento(dados):
        return (
            f"Pagamos a <strong>{pessoa}</strong> a importância de "
            f"<strong>{valor}</strong> ({extenso}), "
            f"referente a {descricao}, documento nº {documento}."
        )
    return (
        f"Recebemos de <strong>{pessoa}</strong> a importância de "
        f"<strong>{valor}</strong> ({extenso}), "
        f"referente a {descricao}, OS nº {documento}, "
        "dando plena, rasa e irrevogável quitação do débito abaixo."
    )


def _tabela_quitacao(dados: dict) -> str:
    pessoa = "Fornecedor" if _eh_pagamento(dados) else "Cliente"
    numero = "Comprovante nº" if _eh_pagamento(dados) else "Recibo nº"
    referencia = "Nº documento" if _eh_pagamento(dados) else "Nº OS"
    return "".join(
        [
            _linha_doc(numero, dados["numero"]),
            _linha_doc(pessoa, dados["cliente"]),
            _linha_doc(referencia, dados["os"]),
            _linha_doc("Descrição", dados["descricao"]),
            _linha_doc("Parcela", dados["parcela"]),
            _linha_doc("Vencimento", dados["vencimento"]),
            _linha_doc("Valor da dívida", dados["divida"]),
            _linha_doc("Juros", dados["juros"]),
            _linha_doc("Multa", dados["multa"]),
            _linha_doc("Valor pago", dados["valor_pago"]),
            _linha_doc("Data do pagamento", dados["pagamento"]),
            _linha_doc("Obs", dados["obs"]),
        ]
    )


def html_recibo(dados: dict) -> str:
    titulo = _titulo_quitacao(dados)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{html.escape(titulo)} — {html.escape(TITULO)}</title>
<style>{_estilo_documento()}</style>
</head>
<body>
{_cabecalho_documento(titulo)}
<p class="texto">
{_texto_quitacao(dados)}
</p>
<table>
{_tabela_quitacao(dados)}
</table>
<p class="carimbo">{"PAGO" if _eh_pagamento(dados) else "QUITADO"}</p>
<p class="texto">{html.escape(ENDERECO_EMPRESA)}, {html.escape(dados["pagamento"])}.</p>
<div class="assinatura">{html.escape(TITULO)}<br>CNPJ {html.escape(documento_empresa(CNPJ_NUMERO))}</div>
</body>
</html>"""


def html_promissoria(dados: dict) -> str:
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Nota promissória — {html.escape(TITULO)}</title>
<style>{_estilo_documento()}</style>
</head>
<body>
{_cabecalho_documento("NOTA PROMISSÓRIA")}
<table>
{_linha_doc("Nº", dados["numero"])}
{_linha_doc("Valor", dados["valor"])}
{_linha_doc("Vencimento", dados["vencimento"])}
{_linha_doc("Nº OS", dados["os"])}
{_linha_doc("Praça de pagamento", ENDERECO_EMPRESA)}
</table>
<p class="texto">
Pagarei até {html.escape(dados["vencimento"])}, por esta única via de nota promissória, a
<strong>{html.escape(TITULO.upper())}</strong>, CNPJ {html.escape(documento_empresa(CNPJ_NUMERO))},
ou à sua ordem, a quantia de <strong>{html.escape(dados["valor"])}</strong>
({html.escape(dados["extenso"])}), em moeda corrente nacional, referente a
{html.escape(dados["descricao"])}, OS nº {html.escape(dados["os"])}.
</p>
<p class="texto">Pagável em {html.escape(ENDERECO_EMPRESA)}.</p>
<table>
{_linha_doc("Emitente", dados["cliente"])}
{_linha_doc("CPF/CNPJ do emitente", "")}
{_linha_doc("Data de emissão", dados["emissao"])}
{_linha_doc("Obs", dados["obs"])}
</table>
<div class="assinatura">Assinatura do emitente<br>{html.escape(dados["cliente"])}</div>
</body>
</html>"""


def _dados_documento(linha: pd.Series, juros: float, multa: float, pago: float, quando: date | None, obs: str) -> dict:
    cliente = texto_limpo(linha["nome"]) or "Cliente não informado"
    numero_ordem = numero_os(linha["os"])
    vencimento = data_br(linha["vencimento"]) or "não informado"
    return {
        "numero": str(int(linha["id"])),
        "cliente": cliente,
        "os": str(numero_ordem) if numero_ordem is not None else "—",
        "descricao": texto_limpo(linha["descricao"]) or "Serviços e peças",
        "parcela": texto_limpo(linha["parcela"]) or "—",
        "vencimento": vencimento,
        "vencimento_extenso": f"No vencimento de {vencimento}" if data_br(linha["vencimento"]) else "À vista",
        "divida": brl(valor_banco(linha["valor"])),
        "juros": brl(juros),
        "multa": brl(multa),
        "valor": brl(round(valor_banco(linha["valor"]) + juros + multa, 2)),
        "valor_pago": brl(pago),
        "extenso": reais_por_extenso(pago if pago else valor_banco(linha["valor"]) + juros + multa),
        "pagamento": data_br(quando) or "—",
        "emissao": date.today().strftime("%d/%m/%Y"),
        "obs": obs.strip() or "—",
        "pagar": str(linha.get("tipo", "")).strip().casefold() in {"pagar", "despesa"},
    }


def _dados_salvos(linha: pd.Series) -> dict:
    juros, multa, _ = _encargos_salvos(linha)
    quando = data_iso(linha["dt_pagamento"])
    obs, _, _ = separar_obs_encargos(texto_banco(linha["obs_conta"]))
    origem = "oficina" if "documento" in linha.index else "next"
    texto, _ = cruzamento_titulo(linha, origem)
    obs = juntar_obs_cruzamento(obs, texto)
    return _dados_documento(linha, juros, multa, valor_banco(linha["valor_pago"]), quando, obs)


def fragmento_recibo(dados: dict) -> str:
    cnpj = html.escape(documento_empresa(CNPJ_NUMERO))
    return f"""
    <div class="doc-baixa">
      <style>
        .doc-baixa {{ font-family: Georgia, "Times New Roman", serif; color: #1c2430; background: #fff;
                      border: 1px solid #c5d7ce; border-radius: 10px; padding: 18px 20px; }}
        .doc-baixa h2 {{ font-family: Arial, sans-serif; font-size: 18px; color: #145c45; margin: 8px 0; }}
        .doc-baixa .empresa {{ margin: 0; font-family: Arial, sans-serif; font-size: 12px; color: #3d4a42; }}
        .doc-baixa table {{ width: 100%; border-collapse: collapse; margin: 12px 0; }}
        .doc-baixa th, .doc-baixa td {{ border: 1px solid #c5d7ce; padding: 7px 8px; font-size: 14px;
                                         text-align: left; vertical-align: top; }}
        .doc-baixa th {{ width: 34%; background: #f4fbf7; font-family: Arial, sans-serif; }}
        .doc-baixa .texto {{ font-size: 14px; line-height: 1.45; text-align: justify; }}
        .doc-baixa .carimbo {{ margin-top: 12px; font-family: Arial, sans-serif; font-weight: 700; color: #145c45; }}
      </style>
      <p class="empresa">{html.escape(TITULO.upper())}<br>CNPJ {cnpj}<br>{html.escape(ENDERECO_EMPRESA)}</p>
      <h2>{html.escape(_titulo_quitacao(dados))}</h2>
      <p class="texto">
        {_texto_quitacao(dados)}
      </p>
      <table>
        {_tabela_quitacao(dados)}
      </table>
      <p class="carimbo">{"PAGO" if _eh_pagamento(dados) else "QUITADO"}</p>
      <p class="texto">{html.escape(ENDERECO_EMPRESA)}, {html.escape(dados["pagamento"])}.</p>
    </div>
    """


def mostrar_documento_baixa(linha: pd.Series, chave: str) -> None:
    dados = _dados_salvos(linha)
    st.html(fragmento_recibo(dados))
    juros, multa, _ = _encargos_salvos(linha)
    pago = valor_banco(linha["valor_pago"])
    quando = data_iso(linha["dt_pagamento"])
    obs, _, _ = separar_obs_encargos(texto_banco(linha["obs_conta"]))
    devido = round(valor_banco(linha["valor"]) + juros + multa, 2)
    restante = round(max(0.0, devido - pago), 2)
    dados_nota = dict(dados)
    valor_nota = restante if restante > 0 else devido
    dados_nota["valor"] = brl(valor_nota)
    dados_nota["extenso"] = reais_por_extenso(valor_nota)
    if dados.get("pagar"):
        if st.button("Imprimir comprovante de pagamento", width="stretch", key=f"{chave}_recibo"):
            disparar_impressao(html_recibo(dados))
        return
    i1, i2 = st.columns(2)
    if i1.button("Imprimir recibo quitado", width="stretch", key=f"{chave}_recibo"):
        disparar_impressao(html_recibo(dados))
    if i2.button("Imprimir nota promissória", width="stretch", key=f"{chave}_nota"):
        disparar_impressao(html_promissoria(dados_nota))


def _ficha_conta(linha: pd.Series, dias: int | None, *, ocultar_titulo: bool = False) -> None:
    numero = numero_os(linha["os"])
    pares = [
        ("Cliente", texto_limpo(linha["nome"]) or "—"),
        ("Nº OS", str(numero) if numero is not None else "—"),
        ("Notas fiscais", mapa_notas_os_oficina([str(numero)]).get(str(numero), "") or "—" if numero is not None else "—"),
        ("Descrição", texto_limpo(linha["descricao"]) or "—"),
        ("Parcela", texto_limpo(linha["parcela"]) or "—"),
    ]
    if not ocultar_titulo:
        pares.extend(
            [
                ("Vencimento", data_br(linha["vencimento"]) or "—"),
                ("Dias vencidos", str(dias) if dias else "—"),
                ("Valor original", brl(linha["valor"])),
                ("Já pago", brl(linha["valor_pago"])),
            ]
        )
    else:
        pares.append(("Dias vencidos", str(dias) if dias else "—"))
    pares.extend([
        ("Forma de pagamento", texto_limpo(linha["forma_pagamento"]) or "—"),
        ("Documento", texto_limpo(linha["documento"]) or "—"),
        ("Departamento", texto_limpo(linha["departamento"]) or "—"),
        ("Conta", texto_limpo(linha["conta"]) or "—"),
        ("Emissão", data_br(linha["emissao"]) or "—"),
        ("Lançamento", data_br(linha["data_lancamento"]) or "—"),
        ("Desconto", brl(linha["desconto"])),
    ])
    linhas = "".join(_linha_doc(rotulo, valor) for rotulo, valor in pares)
    st.html(
        "<style>.ficha-baixa th,.ficha-baixa td{border:1px solid #d5e4ee;padding:6px 8px;font-size:14px;text-align:left}"
        ".ficha-baixa{width:100%;border-collapse:collapse}.ficha-baixa th{width:34%;background:#f4f8fb}</style>"
        f"<table class='ficha-baixa'>{linhas}</table>"
    )


def _preparar_form_baixa(conta_id: int, linha: pd.Series, reabrir: bool) -> None:
    if st.session_state.get("fin_baixa_init") == conta_id:
        return
    juros, multa, tem_salvo = _encargos_salvos(linha)
    dias = dias_em_atraso(linha["vencimento"], "Nao" if reabrir else linha["quitado"])
    saldo = round(max(0.0, valor_banco(linha["valor"]) - valor_banco(linha["valor_pago"])), 2)
    if not tem_salvo:
        juros, multa = encargos_legais(valor_banco(linha["valor"]) if reabrir else saldo, dias)
    obs, _, _ = separar_obs_encargos(texto_banco(linha["obs_conta"]))
    obs = sem_cruzamento(obs)
    if not reabrir:
        obs = historico_para_obs(obs, valor_banco(linha["valor_pago"]), data_iso(linha["dt_pagamento"]))
    texto, refs = cruzamento_titulo(linha, "oficina")
    st.session_state[f"bx_cruz_{conta_id}"] = refs
    obs = juntar_obs_cruzamento(obs, texto)
    st.session_state[f"bx_juros_{conta_id}"] = float(juros)
    st.session_state[f"bx_multa_{conta_id}"] = float(multa)
    st.session_state[f"bx_obs_{conta_id}"] = obs
    st.session_state[f"bx_pago_{conta_id}"] = float(valor_banco(linha["valor_pago"]) if reabrir else 0.0)
    st.session_state[f"bx_data_{conta_id}"] = data_iso(linha["dt_pagamento"]) if reabrir else None
    st.session_state[f"bx_valor_{conta_id}"] = float(valor_banco(linha["valor"]))
    st.session_state[f"bx_ja_{conta_id}"] = float(valor_banco(linha["valor_pago"]))
    st.session_state[f"bx_venc_{conta_id}"] = data_iso(linha["vencimento"])
    st.session_state.fin_baixa_init = conta_id


def _totais_baixa(linha: pd.Series, conta_id: int, reabrir: bool) -> tuple[float, float, float, float]:
    juros = valor_banco(st.session_state.get(f"bx_juros_{conta_id}"))
    multa = valor_banco(st.session_state.get(f"bx_multa_{conta_id}"))
    pago_campo = valor_banco(st.session_state.get(f"bx_pago_{conta_id}"))
    ja_pago = (
        round(valor_banco(st.session_state.get(f"bx_ja_{conta_id}")), 2)
        if f"bx_ja_{conta_id}" in st.session_state
        else valor_banco(linha["valor_pago"])
    )
    pago_total = pago_campo if reabrir else round(ja_pago + pago_campo, 2)
    principal = (
        round(valor_banco(st.session_state.get(f"bx_valor_{conta_id}")), 2)
        if f"bx_valor_{conta_id}" in st.session_state
        else valor_banco(linha["valor"])
    )
    devido = round(principal + juros + multa, 2)
    return juros, multa, pago_total, devido


def _gravar_titulo_oficina(conta_id: int) -> None:
    valor = round(valor_banco(st.session_state.get(f"bx_valor_{conta_id}")), 2)
    pago = round(valor_banco(st.session_state.get(f"bx_ja_{conta_id}")), 2)
    vencimento = data_iso(st.session_state.get(f"bx_venc_{conta_id}"))
    if valor < 0 or pago < 0:
        return
    with engine().begin() as conn:
        antes = conn.execute(
            text(
                """
                SELECT os, nome, valor, valor_pago, vencimento
                FROM oficina_financeiro
                WHERE id = :id
                """
            ),
            {"id": int(conta_id)},
        ).mappings().first()
        if antes is None:
            return
        anterior_valor = round(float(antes["valor"] or 0), 2)
        anterior_pago = round(float(antes["valor_pago"] or 0), 2)
        anterior_venc = data_iso(antes["vencimento"])
        if (
            abs(anterior_valor - valor) < 0.005
            and abs(anterior_pago - pago) < 0.005
            and anterior_venc == vencimento
        ):
            return
        codigo = texto_banco(antes["os"]) or str(int(conta_id))
        registrar_alteracoes(
            "baixa_oficina",
            codigo,
            {"valor": anterior_valor, "valor_pago": anterior_pago, "vencimento": data_br(anterior_venc)},
            {"valor": valor, "valor_pago": pago, "vencimento": data_br(vencimento)},
            conn,
        )
        conn.execute(
            text(
                """
                UPDATE oficina_financeiro
                SET valor = :valor,
                    valor_pago = :pago,
                    vencimento = :vencimento
                WHERE id = :id
                """
            ),
            {
                "valor": valor,
                "pago": pago,
                "vencimento": None if vencimento is None else vencimento.isoformat(),
                "id": int(conta_id),
            },
        )
        nome = texto_banco(antes["nome"]) or "sem nome"
        registrar_log(
            "Alteração",
            (
                f"O.S. {codigo}, {nome}: vencimento {data_br(anterior_venc) or 'sem data'} para "
                f"{data_br(vencimento) or 'sem data'}, valor original de {brl(anterior_valor)} para {brl(valor)}, "
                f"já pago de {brl(anterior_pago)} para {brl(pago)}."
            ),
            modulo="Oficina",
            conn=conn,
        )
    st.cache_data.clear()


def _salvar_form_baixa(linha: pd.Series, conta_id: int, reabrir: bool, quitar: bool) -> None:
    _gravar_titulo_oficina(conta_id)
    juros, multa, pago_total, devido = _totais_baixa(linha, conta_id, reabrir)
    pago_campo = valor_banco(st.session_state.get(f"bx_pago_{conta_id}"))
    quando = data_iso(st.session_state.get(f"bx_data_{conta_id}"))
    if quitar and pago_total + 0.004 < devido:
        st.error("A baixa só é concluída quando o valor pago é igual ou maior que a dívida com juros e multa.")
        return
    if not quitar and pago_total + 0.004 >= devido:
        st.error("A baixa parcial fica para um valor menor que o total para quitação.")
        return
    if not quitar and not reabrir and pago_campo <= 0:
        st.error("Informe o valor pago nesta baixa parcial.")
        return
    if pago_total > 0 and quando is None:
        st.error("Informe a data do pagamento.")
        return
    obs = obs_com_novo_pagamento(
        sem_cruzamento(texto_banco(st.session_state.get(f"bx_obs_{conta_id}"))),
        ja_pago=(
            round(valor_banco(st.session_state.get(f"bx_ja_{conta_id}")), 2)
            if f"bx_ja_{conta_id}" in st.session_state
            else valor_banco(linha["valor_pago"])
        ),
        data_anterior=data_iso(linha["dt_pagamento"]),
        pago_desta=pago_campo,
        data_nova=quando,
        quitar=quitar,
        reabrir=reabrir,
    )
    gravar_conta_baixa(
        conta_id,
        pago=pago_total,
        juros=juros,
        multa=multa,
        quando=quando,
        obs=obs,
        quitar=quitar,
    )
    st.session_state.baixa_aviso = 1
    st.session_state.baixa_aviso_texto = (
        "Baixa registrada. A conta foi quitada." if quitar else "Baixa parcial registrada. A conta continua em aberto."
    )
    fechar_baixa()
    st.cache_data.clear()
    st.rerun()


@st.dialog("Baixa da conta", width="large", on_dismiss=fechar_baixa)
def dialogo_baixa() -> None:
    conta_id = st.session_state.get("fin_baixa_id")
    if not conta_id:
        return
    linha = buscar_conta(int(conta_id))
    if linha is None:
        st.warning("Esta conta não está mais no financeiro.")
        return
    reabrir = bool(st.session_state.get("fin_baixa_reabrir"))
    ver = bool(st.session_state.get("fin_baixa_ver")) and not reabrir
    _preparar_form_baixa(int(conta_id), linha, reabrir)
    dias = dias_em_atraso(st.session_state.get(f"bx_venc_{conta_id}", linha["vencimento"]), "Nao")
    if ver:
        st.subheader("Documento da baixa")
        _ficha_conta(linha, dias)
        refs_ver = list(st.session_state.get(f"bx_cruz_{conta_id}") or [])
        if refs_ver or MARCA_CRUZAMENTO in texto_banco(st.session_state.get(f"bx_obs_{conta_id}")):
            mostrar_obs_documentos(
                f"bx_obs_{conta_id}",
                refs_ver,
                f"ver_bx_{conta_id}",
                liberado=False,
                altura=160,
                somente_leitura=True,
            )
        mostrar_documento_baixa(linha, f"bx_doc_{conta_id}")
        botoes_estorno("oficina", int(conta_id), linha)
        if st.button("Reabrir baixa", type="primary", width="stretch", key=f"bx_reabrir_doc_{conta_id}"):
            st.session_state.fin_baixa_reabrir = True
            st.session_state.fin_baixa_ver = False
            st.session_state.fin_baixa_init = None
            st.rerun()
        return
    if reabrir:
        st.subheader("Reabrir baixa")
    _ficha_conta(linha, dias, ocultar_titulo=True)
    o1, o2, o3 = st.columns(3)
    o1.date_input(
        "Vencimento",
        format="DD/MM/YYYY",
        key=f"bx_venc_{conta_id}",
        on_change=_gravar_titulo_oficina,
        args=(int(conta_id),),
    )
    o2.number_input(
        "Valor original",
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key=f"bx_valor_{conta_id}",
        on_change=_gravar_titulo_oficina,
        args=(int(conta_id),),
        help="Valor sem juros e sem multa. A alteração é gravada ao sair do campo.",
    )
    o3.number_input(
        "Já pago",
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key=f"bx_ja_{conta_id}",
        on_change=_gravar_titulo_oficina,
        args=(int(conta_id),),
        help="O que já entrou nesta conta, sem incluir o valor desta baixa.",
    )
    liberado = indagar_edicao("baixa_oficina", str(conta_id), "esta baixa")
    principal = round(valor_banco(st.session_state.get(f"bx_valor_{conta_id}")), 2)
    ja_pago = round(valor_banco(st.session_state.get(f"bx_ja_{conta_id}")), 2)
    saldo = round(max(0.0, principal - ja_pago), 2)
    base_legal = principal if reabrir else saldo
    juros_lei, multa_lei = encargos_legais(base_legal, dias)
    st.caption(
        "Multa de 2% sobre o saldo vencido, uma vez (Código de Defesa do Consumidor, art. 52, § 1º). "
        "Juros de mora de 1% ao mês, proporcionais aos dias (mês de 30 dias), teto usual da relação de consumo "
        "quando não há índice contratado. Os valores sugeridos podem ser alterados antes de salvar. "
        f"Sugestão para {dias or 0} dia(s): juros {brl(juros_lei)} e multa {brl(multa_lei)}."
    )
    j1, j2, j3 = st.columns([1, 1, 1], vertical_alignment="bottom")
    j1.number_input("Juros", min_value=0.0, step=0.01, format="%.2f", key=f"bx_juros_{conta_id}", disabled=not liberado)
    j2.number_input("Multa", min_value=0.0, step=0.01, format="%.2f", key=f"bx_multa_{conta_id}", disabled=not liberado)
    j3.button(
        "Recalcular pela lei",
        key=f"bx_recalc_{conta_id}",
        on_click=_recalcular_encargos,
        args=(int(conta_id), base_legal, dias),
        width="stretch",
        disabled=not liberado,
    )
    rotulo_pago = "Valor pago" if reabrir else "Valor pago nesta baixa"
    p1, p2 = st.columns(2)
    p1.number_input(
        rotulo_pago,
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key=f"bx_pago_{conta_id}",
        on_change=_sync_data_pagamento,
        args=(int(conta_id),),
        disabled=not liberado,
    )
    p2.date_input(
        "Data do pagamento",
        format="DD/MM/YYYY",
        key=f"bx_data_{conta_id}",
        disabled=not liberado,
    )
    if valor_banco(linha["valor_pago"]) > 0.004 and not reabrir:
        st.caption(
            "A partir desta baixa, a observação lista cada pagamento com a data e o valor, "
            "desde a primeira parcial até a quitação."
        )
    obs_tela = texto_banco(st.session_state.get(f"bx_obs_{conta_id}"))
    altura_obs = 160 if MARCA_CRUZAMENTO in obs_tela else (140 if valor_banco(linha["valor_pago"]) > 0.004 else 80)
    mostrar_obs_documentos(
        f"bx_obs_{conta_id}",
        list(st.session_state.get(f"bx_cruz_{conta_id}") or []),
        f"bx_{conta_id}",
        liberado=liberado,
        altura=altura_obs,
        somente_leitura=False,
    )
    juros, multa, pago_total, devido = _totais_baixa(linha, int(conta_id), reabrir)
    restante = round(max(0.0, devido - pago_total), 2)
    r1, r2, r3 = st.columns(3)
    r1.metric("Total para quitação", brl(devido))
    r2.metric("Valor pago acumulado", brl(pago_total))
    r3.metric("Valor restante", brl(restante))
    pode_quitar = pago_total + 0.004 >= devido and pago_total > 0
    pode_parcial = pago_total + 0.004 < devido and (
        valor_banco(st.session_state.get(f"bx_pago_{conta_id}")) > 0 or reabrir
    )
    botoes_estorno("oficina", int(conta_id), linha)
    b1, b2 = st.columns(2)
    if b1.button("Salvar baixa", type="primary", width="stretch", key=f"bx_salvar_{conta_id}", disabled=not (liberado and pode_quitar)):
        _salvar_form_baixa(linha, int(conta_id), reabrir, True)
    if b2.button("Salvar baixa parcial", width="stretch", key=f"bx_parcial_{conta_id}", disabled=not (liberado and pode_parcial)):
        _salvar_form_baixa(linha, int(conta_id), reabrir, False)
    if not pode_quitar:
        st.caption("A baixa integral só fica disponível quando o valor pago é igual ou maior que o total para quitação.")
    quando = data_iso(st.session_state.get(f"bx_data_{conta_id}"))
    obs = texto_banco(st.session_state.get(f"bx_obs_{conta_id}"))
    dados = _dados_documento(linha, juros, multa, pago_total, quando, obs)
    dados_nota = dict(dados)
    valor_nota = restante if restante > 0 else devido
    dados_nota["valor"] = brl(valor_nota)
    dados_nota["extenso"] = reais_por_extenso(valor_nota)
    if dados.get("pagar"):
        if st.button(
            "Imprimir comprovante de pagamento",
            width="stretch",
            key=f"bx_recibo_{conta_id}",
            disabled=not pode_quitar,
        ):
            disparar_impressao(html_recibo(dados))
    else:
        i1, i2 = st.columns(2)
        if i1.button("Imprimir recibo quitado", width="stretch", key=f"bx_recibo_{conta_id}", disabled=not pode_quitar):
            disparar_impressao(html_recibo(dados))
        if i2.button("Imprimir nota promissória", width="stretch", key=f"bx_nota_{conta_id}"):
            disparar_impressao(html_promissoria(dados_nota))


def _celula_dias(dias: int | None) -> None:
    if not dias:
        st.write("—")
        return
    st.html(
        f"<div style='font-size:18px;font-weight:700;line-height:1.2;color:#9a3412'>{int(dias)}</div>"
    )


def _pedidos_das_os(numeros: list[str]) -> dict[str, str]:
    chaves = []
    for item in numeros:
        numero = numero_os(item)
        if numero is None:
            continue
        chave = str(numero)
        if chave not in chaves:
            chaves.append(chave)
    if not chaves:
        return {}
    marcas = ", ".join("?" for _ in chaves)
    frame = query(
        f"""
        SELECT ltrim(COALESCE(os_oficina, ''), '0') AS os,
               ltrim(COALESCE(codvenda, ''), '0') AS pedido
        FROM next_pedido_detalhe
        WHERE ltrim(COALESCE(os_oficina, ''), '0') IN ({marcas})
          AND COALESCE(codvenda, '') <> ''
        """,
        tuple(chaves),
    )
    grupos: dict[str, list[str]] = {}
    if frame.empty:
        return {}
    for os_numero, pedido in frame.itertuples(index=False):
        chave_os = _chave_numero(os_numero)
        chave_pedido = _chave_numero(pedido)
        if not chave_os or not chave_pedido:
            continue
        atual = grupos.setdefault(chave_os, [])
        if chave_pedido not in atual:
            atual.append(chave_pedido)
    return {
        os_numero: ", ".join(sorted(pedidos, key=lambda item: int(item) if str(item).isdigit() else str(item)))
        for os_numero, pedidos in grupos.items()
    }


def _indice_clique_os(click) -> int | None:
    if click is None:
        return None
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int):
        return indice
    return None


def _baixar_linha_os() -> None:
    indice = _indice_clique_os(st.session_state.get("os_click_doc"))
    ids = list(st.session_state.get("os_grade_ids") or [])
    quitados = list(st.session_state.get("os_grade_quitados") or [])
    if indice is None or not 0 <= indice < len(ids):
        return
    ver = bool(quitados[indice]) if indice < len(quitados) else False
    st.session_state.os_baixa_lote = None
    abrir_baixa(int(ids[indice]), False, ver)


def _alternar_marca_os(indice: int) -> None:
    ids = list(st.session_state.get("os_grade_ids") or [])
    quitados = list(st.session_state.get("os_grade_quitados") or [])
    if not isinstance(indice, int) or not 0 <= indice < len(ids):
        return
    if indice < len(quitados) and quitados[indice]:
        return
    _alternar_marca("os_lote_marcados", int(ids[indice]))


def _abrir_os_da_grade(indice: int) -> None:
    numeros = list(st.session_state.get("os_grade_numeros") or [])
    if not 0 <= indice < len(numeros) or numeros[indice] is None:
        return
    abrir_os_da_conta(int(numeros[indice]), "abertas")
    st.rerun()


def _abrir_pedido_da_grade(indice: int) -> None:
    pedidos = list(st.session_state.get("os_grade_pedidos") or [])
    if not 0 <= indice < len(pedidos):
        return
    numeros = _numeros_vinculo(str(pedidos[indice] or ""))
    if numeros:
        abrir_documento_next("pedido", numeros[0])


def _abrir_lote_os() -> None:
    ids = list(st.session_state.get("os_grade_ids") or [])
    quitados = list(st.session_state.get("os_grade_quitados") or [])
    abertos = {
        int(ids[indice])
        for indice, flag in enumerate(quitados)
        if not flag and indice < len(ids)
    }
    escolhidos: list[int] = []
    for valor in st.session_state.get("os_lote_marcados") or []:
        conta_id = int(valor)
        if conta_id in abertos and conta_id not in escolhidos:
            escolhidos.append(conta_id)
    if not escolhidos:
        st.session_state.os_lote_aviso = "Marque a conta em aberto. Conta quitada não entra na baixa em lote."
        return
    st.session_state.os_lote_aviso = None
    st.session_state.os_baixa_lote = escolhidos
    st.session_state.os_lote_quando = date.today()
    st.session_state.os_lote_encargos = False
    st.session_state.fin_baixa_id = None
    _limpar_selecao_grades()


def _fechar_lote_os() -> None:
    st.session_state.os_baixa_lote = None
    st.session_state.pop("os_lote_quando", None)
    st.session_state.pop("os_lote_encargos", None)


def _previa_lote_os(ids: list[int], quando: date, encargos: bool) -> list[dict]:
    if not ids:
        return []
    marcas = ", ".join("?" for _ in ids)
    frame = query(
        f"""
        SELECT id, os, nome, quitado, vencimento,
               COALESCE(valor, 0) AS valor,
               COALESCE(valor_pago, 0) AS valor_pago,
               dt_pagamento, obs_conta
        FROM oficina_financeiro
        WHERE id IN ({marcas})
        ORDER BY vencimento NULLS LAST, os, id
        """,
        tuple(int(valor) for valor in ids),
    )
    itens = []
    for linha in frame.to_dict("records"):
        if str(linha.get("quitado") or "").strip().casefold() == "sim":
            continue
        saldo = round(max(0.0, valor_banco(linha["valor"]) - valor_banco(linha["valor_pago"])), 2)
        juros, multa = _encargos_do_saldo(saldo, linha["vencimento"], quando, encargos)
        numero = numero_os(linha.get("os"))
        itens.append(
            {
                "id": int(linha["id"]),
                "codigo": f"O.S. {numero}" if numero is not None else "O.S.",
                "cliente": texto_limpo(linha.get("nome")) or "—",
                "vencimento": linha["vencimento"],
                "valor_pago": linha["valor_pago"],
                "obs_conta": linha.get("obs_conta"),
                "dt_pagamento": linha.get("dt_pagamento"),
                "saldo": saldo,
                "juros": juros,
                "multa": multa,
            }
        )
    return itens


def _salvar_lote_os() -> None:
    ids = [int(valor) for valor in (st.session_state.get("os_baixa_lote") or [])]
    quando = data_iso(st.session_state.get("os_lote_quando"))
    if quando is None:
        st.error("Informe a data do pagamento.")
        return
    encargos = bool(st.session_state.get("os_lote_encargos"))
    itens = _previa_lote_os(ids, quando, encargos)
    if not itens:
        st.error("Nenhuma conta em aberto para baixar.")
        return
    for item in itens:
        pago_desta = round(item["saldo"] + item["juros"] + item["multa"], 2)
        pago_total = round(valor_banco(item["valor_pago"]) + pago_desta, 2)
        obs = obs_com_novo_pagamento(
            sem_cruzamento(texto_banco(item.get("obs_conta"))),
            ja_pago=valor_banco(item["valor_pago"]),
            data_anterior=data_iso(item.get("dt_pagamento")),
            pago_desta=pago_desta,
            data_nova=quando,
            quitar=True,
            reabrir=False,
        )
        gravar_conta_baixa(
            int(item["id"]),
            pago=pago_total,
            juros=item["juros"],
            multa=item["multa"],
            quando=quando,
            obs=obs,
            quitar=True,
        )
    gravados = {int(item["id"]) for item in itens}
    st.session_state.os_lote_marcados = [
        int(valor)
        for valor in (st.session_state.get("os_lote_marcados") or [])
        if int(valor) not in gravados
    ]
    st.session_state.baixa_aviso = len(itens)
    st.session_state.baixa_aviso_texto = (
        f"Baixa de {inteiro(len(itens))} conta(s) da O.S. registrada em {data_br(quando)}."
    )
    _fechar_lote_os()
    st.cache_data.clear()
    st.rerun()


@st.dialog("Baixa dos selecionados", width="large", on_dismiss=_fechar_lote_os)
def dialogo_baixa_lote_os() -> None:
    ids = [int(valor) for valor in (st.session_state.get("os_baixa_lote") or [])]
    if not ids:
        return
    quando = data_iso(st.session_state.get("os_lote_quando")) or date.today()
    encargos = bool(st.session_state.get("os_lote_encargos"))
    itens = _previa_lote_os(ids, quando, encargos)
    if not itens:
        st.info("As contas marcadas já estão quitadas.")
        return
    total = round(sum(item["saldo"] + item["juros"] + item["multa"] for item in itens), 2)
    st.caption(
        f"{inteiro(len(itens))} conta(s) em aberto. "
        f"O pagamento quita o saldo de cada uma em {data_br(quando)}."
    )
    data_col, encargos_col = st.columns([1, 1.4], vertical_alignment="bottom")
    data_col.date_input("Data do pagamento", format="DD/MM/YYYY", key="os_lote_quando")
    encargos_col.checkbox(
        "Aplicar juros e multa previstos em lei",
        key="os_lote_encargos",
        help="Multa de 2% e juros de 1% ao mês, proporcionais aos dias até a data do pagamento.",
    )
    visivel = pd.DataFrame(
        {
            "Documento": [item["codigo"] for item in itens],
            "Cliente": [item["cliente"] for item in itens],
            "Vencimento": [data_br(item["vencimento"]) or "—" for item in itens],
            "Saldo": [item["saldo"] for item in itens],
            "Juros": [item["juros"] for item in itens],
            "Multa": [item["multa"] for item in itens],
        }
    )
    st.dataframe(
        visivel,
        width="stretch",
        hide_index=True,
        height=min(420, 48 + 36 * len(visivel)),
        column_config={
            "Saldo": st.column_config.NumberColumn("Saldo", format="R$ %.2f"),
            "Juros": st.column_config.NumberColumn("Juros", format="R$ %.2f"),
            "Multa": st.column_config.NumberColumn("Multa", format="R$ %.2f"),
        },
        alt="Contas da O.S. selecionadas para baixa",
    )
    st.metric("Total desta baixa", brl(total))
    if st.button("Confirmar baixa", type="primary", width="stretch", key="os_confirmar_lote"):
        _salvar_lote_os()


def listar_contas_abertas(contas: pd.DataFrame) -> None:
    celula = _celula_da_grade("os_grade_fin")
    if celula is not None:
        linha, coluna = celula
        if coluna == "Marcar":
            _alternar_marca_os(linha)
            st.rerun()
        elif coluna == "O.S.":
            _abrir_os_da_grade(linha)
        elif coluna == "Pedido":
            _abrir_pedido_da_grade(linha)
    ids = [int(valor) for valor in contas["id"].tolist()]
    numeros = [numero_os(valor) for valor in contas["os"].tolist()]
    quitados = [
        str(valor or "").strip().casefold() == "sim" for valor in contas["quitado"].tolist()
    ]
    mapa_pedidos = _pedidos_das_os(["" if numero is None else str(numero) for numero in numeros])
    pedidos = [
        mapa_pedidos.get(str(numero), "") if numero is not None else "" for numero in numeros
    ]
    st.session_state.os_grade_ids = ids
    st.session_state.os_grade_numeros = numeros
    st.session_state.os_grade_quitados = quitados
    st.session_state.os_grade_pedidos = pedidos
    mapa_pedido_aberto = mapa_total_pedidos(pedidos)
    mapa_os = mapa_aberto_os_oficina(["" if numero is None else str(numero) for numero in numeros])
    leve = len(contas) > LIMITE_GRADE_IMAGEM
    grupos_os = [
        _linhas_card_os("" if numero is None else str(numero), "Os Int.", mapa_os) for numero in numeros
    ]
    grupos_pedido = [
        _linhas_numero(texto, mapa_pedido_aberto, "Pedido") if texto else [] for texto in pedidos
    ]
    linhas_card = max([1, *[len(grupo) for grupo in grupos_os], *[len(grupo) for grupo in grupos_pedido]])
    altura = 36 if leve else _altura_comum(grupos_os, grupos_pedido)
    if leve:
        coluna_os = ["" if numero is None else str(numero) for numero in numeros]
        coluna_pedido = [texto or "—" for texto in pedidos]
    else:
        coluna_os = [_svg_rotulo("\n".join(grupo), _LARGURA_OS, altura) if grupo else None for grupo in grupos_os]
        coluna_pedido = [
            _svg_rotulo("\n".join(grupo), _LARGURA_PEDIDO, altura) if grupo else None for grupo in grupos_pedido
        ]
    marcados = {int(valor) for valor in (st.session_state.get("os_lote_marcados") or [])}
    dias = [
        dias_em_atraso(vencimento, quitado)
        for vencimento, quitado in zip(contas["vencimento"], contas["quitado"], strict=True)
    ]
    dividas = [
        valor_divida_exibida(
            valor,
            pago,
            juros,
            multa,
        )
        for valor, pago, juros, multa in zip(
            contas["valor"],
            contas["valor_pago"],
            contas["juros"] if "juros" in contas.columns else [0] * len(contas),
            contas["multa"] if "multa" in contas.columns else [0] * len(contas),
            strict=True,
        )
    ]
    mapa_notas = mapa_notas_os_oficina(["" if numero is None else str(numero) for numero in numeros])
    grade = {
        "O.S.": coluna_os,
        "Pedido": coluna_pedido,
        "Cliente": [texto_limpo(valor) or "—" for valor in contas["nome"].tolist()],
        "Notas": [
            mapa_notas.get("" if numero is None else str(numero), "") or "—" for numero in numeros
        ],
        "Descrição": [texto_limpo(valor) or "—" for valor in contas["descricao"].tolist()],
        "Vencimento": [data_br(valor) or "—" for valor in contas["vencimento"].tolist()],
        "Dias vencidos": dias,
        "Data pagto.": [data_br(valor) or "—" for valor in contas["dt_pagamento"].tolist()],
        "Valor da baixa": [valor_banco(valor) for valor in contas["valor_pago"].tolist()],
        "Valor da dívida": dividas,
        "Observação": [texto_banco(valor) for valor in contas["obs_conta"].tolist()],
        "Marcar": [
            None if flag else _marcador(conta_id in marcados, altura)
            for flag, conta_id in zip(quitados, ids, strict=True)
        ],
        "Documento": ["Ver documento" if flag else "Baixar" for flag in quitados],
    }
    visivel = pd.DataFrame(grade)
    aviso = st.session_state.pop("os_lote_aviso", None)
    if aviso:
        st.warning(aviso)
    _, acao = st.columns([3.4, 1.2])
    acao.button(
        "Baixar selecionados",
        type="primary",
        width="stretch",
        key="os_btn_baixa_lote",
        on_click=_abrir_lote_os,
        help="Abre a conferência das contas marcadas. A baixa só grava depois da confirmação.",
    )
    st.caption(
        "O cartão da O.S. abre a ordem. O cartão do pedido abre o pedido de peças e mostra o total do pedido. "
        "O marcador aparece só na conta em aberto. "
        "Baixar selecionados abre a data e os juros antes de gravar. "
        "Baixar abre o pagamento, os juros, a multa, a observação e a impressão. "
        "Ver documento abre a ficha do que já foi baixado."
    )
    tabela = visivel
    if not leve:
        tabela = pintar_dias_vencidos(
            tabela,
            "Dias vencidos",
            {"O.S.", "Pedido", "Documento", "Marcar"},
            VERMELHO,
        )
    config = {
        "O.S.": (
            st.column_config.TextColumn("O.S.", width=90, help="Clique para abrir a ordem.")
            if leve
            else st.column_config.ImageColumn(
                "O.S.",
                width=_LARGURA_OS,
                help="Clique para abrir a ordem.",
            )
        ),
        "Pedido": (
            st.column_config.TextColumn("Pedido", width=140, help="Clique para abrir o pedido de peças.")
            if leve
            else st.column_config.ImageColumn(
                "Pedido",
                width=_LARGURA_PEDIDO,
                help="Clique para abrir o pedido de peças. O valor é o total do pedido.",
            )
        ),
        "Cliente": st.column_config.TextColumn("Cliente", width=160),
        "Notas": st.column_config.TextColumn(
            "Notas",
            width=180,
            help="NF-e de produto e NFS-e de serviço vinculadas à O.S.",
        ),
        "Descrição": st.column_config.TextColumn("Descrição", width=220),
        "Vencimento": st.column_config.TextColumn("Vencimento", width=110),
        "Dias vencidos": st.column_config.NumberColumn("Dias vencidos", format="%d", width=90),
        "Data pagto.": st.column_config.TextColumn("Data pagto.", width=108),
        "Valor da baixa": st.column_config.NumberColumn("Valor da baixa", format="R$ %.2f", width=120),
        "Valor da dívida": st.column_config.NumberColumn("Valor da dívida", format="R$ %.2f", width=130),
        "Observação": st.column_config.TextColumn("Observação", width=220),
        "Marcar": st.column_config.ImageColumn(
            "Marcar",
            width=70,
            help="Marca esta conta em aberto para a baixa em lote.",
        ),
        "Documento": st.column_config.ButtonColumn(
            "Documento",
            type="primary",
            width=130,
            help="Abre a baixa da conta ou a ficha do que já foi baixado.",
            on_click=_baixar_linha_os,
            key="os_click_doc",
        ),
    }
    mostrar_planilha(
        tabela,
        width="stretch",
        hide_index=True,
        height=420 if altura <= 160 else min(720, altura + 48),
        row_height=altura,
        column_config=config,
        on_select="rerun",
        selection_mode="single-cell",
        key="os_grade_fin",
        alt="Contas do financeiro da O.S.",
    )
    exportar = visivel.drop(columns=["Marcar", "Documento"])
    if not leve:
        exportar = exportar.assign(
            **{
                "O.S.": ["" if numero is None else str(numero) for numero in numeros],
                "Pedido": [texto or "" for texto in pedidos],
            }
        )
    st.download_button(
        "Excel",
        data=exportar.to_csv(index=False).encode("utf-8-sig"),
        file_name="financeiro_os.csv",
        mime="text/csv",
        key="download_fin_os_lista",
    )


def _indice_clique(click) -> int | None:
    if click is None:
        return None
    try:
        indice = click.row
    except AttributeError:
        indice = click.get("row") if isinstance(click, dict) else None
    return indice if isinstance(indice, int) else None


def _click_os_recente() -> None:
    indice = _indice_clique(st.session_state.get("os_click_recente_num"))
    numeros = list(st.session_state.get("os_recentes_numeros") or [])
    if indice is None or not 0 <= indice < len(numeros) or not str(numeros[indice]).strip():
        return
    abrir_os_da_conta(int(numeros[indice]), "recentes")


def _click_reabrir_recente() -> None:
    indice = _indice_clique(st.session_state.get("os_click_reabrir"))
    ids = list(st.session_state.get("os_recentes_ids") or [])
    if indice is None or not 0 <= indice < len(ids):
        return
    abrir_baixa(int(ids[indice]), True)


def listar_baixas_recentes(contas: pd.DataFrame) -> None:
    numeros_recentes = ["" if numero_os(valor) is None else str(numero_os(valor)) for valor in contas["os"].tolist()]
    mapa_notas = mapa_notas_os_oficina(numeros_recentes)
    st.session_state.os_recentes_numeros = numeros_recentes
    st.session_state.os_recentes_ids = [int(valor) for valor in contas["id"].tolist()]
    visivel = pd.DataFrame(
        {
            "Nº OS": [numero or "—" for numero in numeros_recentes],
            "Descrição": [texto_limpo(valor) or "—" for valor in contas["descricao"].tolist()],
            "Notas": [mapa_notas.get(numero, "") or "—" for numero in numeros_recentes],
            "Pagamento": [data_br(valor) or "—" for valor in contas["dt_pagamento"].tolist()],
            "Valor pago": pd.to_numeric(contas["valor_pago"], errors="coerce"),
            "Reabrir baixa": ["Reabrir baixa"] * len(contas),
        }
    )
    mostrar_planilha(
        visivel,
        width="stretch",
        hide_index=True,
        height=min(480, max(160, 48 + len(contas) * 36)),
        row_height=36,
        column_config={
            "Nº OS": st.column_config.ButtonColumn(
                "Nº OS",
                type="primary",
                width="small",
                help="Clique para abrir a ordem.",
                on_click=_click_os_recente,
                key="os_click_recente_num",
            ),
            "Descrição": st.column_config.TextColumn("Descrição", width=220),
            "Notas": st.column_config.TextColumn("Notas", width=180),
            "Pagamento": st.column_config.TextColumn("Pagamento", width="small"),
            "Valor pago": st.column_config.NumberColumn("Valor pago", format="R$ %.2f"),
            "Reabrir baixa": st.column_config.ButtonColumn(
                "Reabrir baixa",
                width="small",
                on_click=_click_reabrir_recente,
                key="os_click_reabrir",
            ),
        },
        alt="Baixas recentes da O.S.",
    )


def editor_baixas(contas: pd.DataFrame, origem: str, chave: str, legenda: str) -> None:
    versao_chave = f"baixa_versao_{origem}"
    rascunho_chave = f"rascunho_{origem}"
    st.session_state.setdefault(versao_chave, 0)
    liberado = indagar_edicao("editor_baixa", origem, "estas contas")
    banco = preparar_editor(contas)
    rascunho = st.session_state.get(rascunho_chave)
    visivel = rascunho if mesmo_conjunto(rascunho, banco) else banco
    st.caption(legenda)
    alerta = st.session_state.pop(f"baixa_alerta_{origem}", None)
    if alerta:
        st.warning(alerta)
    alterado = st.data_editor(
        pintar_nao_pagas(visivel, {"os"}),
        width="stretch",
        hide_index=True,
        height=560 if origem == "abertas" else 360,
        row_height=ALTURA_LINHA_PLANILHA,
        num_rows="fixed",
        disabled=list(ABERTAS_COLS) if not liberado else [coluna for coluna in ABERTAS_COLS if coluna not in CAMPOS_BAIXA],
        column_config=config_baixas(origem, chave),
        key=f"editor_{origem}_{st.session_state[versao_chave]}",
        alt="Contas com baixa editável",
    )
    ajustado, bloqueadas = normalizar_baixas(alterado)
    if assinatura_baixa(ajustado) != assinatura_baixa(alterado):
        st.session_state[rascunho_chave] = ajustado
        st.session_state[versao_chave] += 1
        if bloqueadas:
            lista = ", ".join(bloqueadas[:8])
            st.session_state[f"baixa_alerta_{origem}"] = (
                "Quitado e Dt pagamento só preenchem quando o valor pago é igual ou maior "
                f"que o valor da conta. Ajuste nas OS {lista}."
            )
        st.rerun()
    if liberado and st.button("Salvar baixas", type="primary", key=f"salvar_{origem}"):
        st.session_state.baixa_aviso = gravar_baixas(ajustado, banco)
        st.session_state[rascunho_chave] = None
        st.session_state[versao_chave] += 1
        st.cache_data.clear()
        st.rerun()


def _data_filtro_os(valor) -> str:
    if valor is None:
        return ""
    if hasattr(valor, "isoformat"):
        return valor.isoformat()
    return str(valor)[:10]


def _sql_opcao_oficina(rotulo: str, params: list) -> str:
    codigo = "aberto"
    for chave, nome in _opcoes_lancamento("receber"):
        if nome == rotulo:
            codigo = chave
            break
    hoje = date.today().isoformat()
    aberto = " AND lower(IFNULL(quitado, '')) <> 'sim'"
    quitada = " AND lower(IFNULL(quitado, '')) = 'sim'"
    venc = "substr(IFNULL(vencimento, ''), 1, 10)"
    pag = "substr(IFNULL(dt_pagamento, ''), 1, 10)"
    if codigo == "todos":
        return ""
    if codigo == "aberto":
        return aberto
    if codigo == "vencidas":
        params.append(hoje)
        return f" AND {venc} <> '' AND {venc} < ?" + aberto
    if codigo.startswith("ate"):
        dias = int(codigo.removeprefix("ate"))
        params.append(hoje)
        params.append((date.today() + timedelta(days=dias)).isoformat())
        return f" AND {venc} >= ? AND {venc} <= ?" + aberto
    if codigo == "vencer":
        params.append(hoje)
        return f" AND {venc} > ?" + aberto
    if codigo == "vencer_dia":
        params.append(hoje)
        return f" AND {venc} = ?" + aberto
    if codigo == "efetivadas":
        return quitada
    if codigo == "efetivadas_dia":
        params.append(hoje)
        return quitada + f" AND {pag} = ?"
    return aberto


def _clausula_lista_os(termo: str, params: list) -> str:
    termos = termos_busca(termo)
    if not termos:
        return ""
    partes = []
    for campo in ("os", "nome", "descricao", "obs_conta", "documento"):
        for item in termos:
            partes.append(comparar_busca(campo))
            params.append(like(item))
    existe = []
    for campo in ("o.id_os", "o.nome_cliente", "o.placa", "o.placa_veiculo", "o.mecanico", "o.obs"):
        for item in termos:
            existe.append(comparar_busca(campo))
            params.append(like(item))
    partes.append(
        "EXISTS (SELECT 1 FROM oficina_os o WHERE o.id_os = oficina_financeiro.os AND ("
        + " OR ".join(existe)
        + "))"
    )
    pedidos = []
    for item in termos:
        valor = _valor_busca(item)
        if valor is not None:
            partes.append("ABS(ROUND(COALESCE(valor, 0) - COALESCE(valor_pago, 0), 2) - ?) < 0.005")
            params.append(valor)
            partes.append("ABS(COALESCE(valor, 0) - ?) < 0.005")
            params.append(valor)
        if item.isdigit():
            pedidos.append(str(int(item)))
        anexar_busca_nota(partes, params, item, _sql_notas_os_oficina("oficina_financeiro.os"))
    if pedidos:
        marcas = ", ".join("?" for _ in pedidos)
        partes.append(
            "EXISTS (SELECT 1 FROM next_pedido_detalhe d "
            "WHERE ltrim(CAST(oficina_financeiro.os AS text), '0') = ltrim(COALESCE(d.os_oficina, ''), '0') "
            f"AND ltrim(COALESCE(d.codvenda, ''), '0') IN ({marcas}))"
        )
        params.extend(pedidos)
    return " AND (" + " OR ".join(partes) + ")"


def _where_lista_os(params: list) -> str:
    termo = str(st.session_state.get("fin_termo") or "").strip()
    status = st.session_state.get("os_opcao") or "Em aberto"
    sql = "WHERE tipo = 'Receita'"
    sql += _sql_opcao_oficina(status, params)
    for chave, coluna in (
        ("os_venc_de", "vencimento"),
        ("os_venc_ate", "vencimento"),
        ("os_baixa_de", "dt_pagamento"),
        ("os_baixa_ate", "dt_pagamento"),
    ):
        valor = st.session_state.get(chave)
        if valor is None:
            continue
        operador = ">=" if chave.endswith("_de") else "<="
        sql += f" AND substr(IFNULL({coluna}, ''), 1, 10) {operador} ?"
        params.append(_data_filtro_os(valor))
    sql += _clausula_lista_os(termo, params)
    return sql


def aba_financeiro() -> None:
    rolar = st.session_state.pop("fin_rolar", None)
    termo = pesquisa_financeiro()
    tem_encargos = garantir_encargos()
    cols_encargos = (
        ", COALESCE(juros, 0) AS juros, COALESCE(multa, 0) AS multa" if tem_encargos else ""
    )
    params_texto: list = []
    filtro_texto = _clausula_lista_os(termo, params_texto)
    limite_recente = (date.today() - timedelta(days=DIAS_EDICAO_BAIXA)).isoformat()
    params_recentes = [limite_recente, *params_texto]
    recentes = query(
        f"""
        SELECT id, os, nome, quitado, vencimento, valor, valor_pago,
               ROUND(COALESCE(valor, 0) - COALESCE(valor_pago, 0), 2) AS saldo,
               dt_pagamento, obs_conta, forma_pagamento, parcela, descricao
        FROM oficina_financeiro
        WHERE tipo = 'Receita'
          AND lower(IFNULL(quitado, '')) = 'sim'
          AND substr(IFNULL(dt_pagamento, ''), 1, 10) >= ?
          {filtro_texto}
        ORDER BY dt_pagamento DESC, id DESC
        """,
        tuple(params_recentes),
    )
    mostrar_lembrete_baixa()
    params_lista: list = []
    where_lista = _where_lista_os(params_lista)
    total_lista = int(
        scalar(f"SELECT COUNT(*) FROM oficina_financeiro {where_lista}", tuple(params_lista)) or 0
    )
    abertas = query(
        f"""
        SELECT id, os, nome, quitado, vencimento, valor, valor_pago,
               ROUND(COALESCE(valor, 0) - COALESCE(valor_pago, 0), 2) AS saldo,
               dt_pagamento, obs_conta, forma_pagamento, parcela, descricao
               {cols_encargos}
        FROM oficina_financeiro
        {where_lista}
        ORDER BY CASE WHEN lower(IFNULL(quitado, '')) = 'sim' THEN 1 ELSE 0 END,
                 CASE WHEN vencimento IS NULL OR TRIM(vencimento) = '' THEN 1 ELSE 0 END,
                 vencimento ASC,
                 os ASC,
                 id ASC
        LIMIT ?
        """,
        tuple([*params_lista, 400]),
    )
    ancora_fin("abertas")
    status_lista = st.session_state.get("os_opcao") or "Em aberto"
    st.subheader("Contas em aberto" if status_lista == "Em aberto" else f"Contas · {status_lista}")
    aviso = st.session_state.pop("baixa_aviso", None)
    aviso_texto = st.session_state.pop("baixa_aviso_texto", None)
    if aviso:
        st.success(aviso_texto or f"{inteiro(aviso)} conta(s) atualizada(s).")
    elif aviso == 0:
        st.info("Nenhuma alteração para salvar.")
    pendentes = 0
    total_aberto = 0.0
    vencidas = 0
    if not abertas.empty:
        for registro in abertas.itertuples(index=False):
            if str(getattr(registro, "quitado", "") or "").strip().casefold() == "sim":
                continue
            pendentes += 1
            divida = valor_divida_exibida(
                registro.valor,
                registro.valor_pago,
                getattr(registro, "juros", 0),
                getattr(registro, "multa", 0),
            )
            total_aberto += divida
            if dias_em_atraso(registro.vencimento, registro.quitado):
                vencidas += 1
        total_aberto = round(total_aberto, 2)
    c1, c2, c3 = st.columns(3)
    c1.metric("Contas na lista", inteiro(len(abertas)))
    c2.metric("Em aberto", f"{inteiro(pendentes)} · {brl(total_aberto)}")
    c3.metric("Vencidas", inteiro(vencidas))
    if total_lista > len(abertas):
        st.caption(
            f"Mostrando {inteiro(len(abertas))} de {inteiro(total_lista)} contas. Refine a pesquisa para ver as demais."
        )
    if abertas.empty:
        if status_lista == "Em aberto" and not str(termo or "").strip():
            st.info("Nenhuma conta de receita em aberto.")
        else:
            st.info("Nenhuma conta encontrada com esses filtros.")
    else:
        listar_contas_abertas(abertas)

    ancora_fin("recentes")
    st.subheader("Baixas recentes")
    st.caption(
        f"Contas quitadas nos últimos {DIAS_EDICAO_BAIXA} dias. "
        "Reabrir baixa abre a mesma tela da conta para os ajustes."
    )
    if recentes.empty:
        st.info("Nenhuma baixa nos últimos 7 dias.")
    else:
        r1, r2 = st.columns(2)
        r1.metric("Baixas no prazo", inteiro(len(recentes)))
        r2.metric("Valor dessas baixas", brl(recentes["valor_pago"].sum()))
        listar_baixas_recentes(recentes)

    ancora_fin("todas")
    st.subheader("Todas as contas")
    st.caption(
        f"Contas recebidas nos últimos {DIAS_EDICAO_BAIXA} dias ficam no topo das recebidas, "
        "da baixa mais nova para a mais antiga. Depois desse prazo elas seguem a ordem de vencimento."
    )
    tipos = options("SELECT DISTINCT tipo FROM oficina_financeiro WHERE tipo IS NOT NULL ORDER BY 1")
    quitados = options("SELECT DISTINCT quitado FROM oficina_financeiro WHERE quitado IS NOT NULL ORDER BY 1")
    with st.form("busca_todas_contas", border=True):
        f1, f2, f3 = st.columns([2, 1, 1])
        f1.text_input(
            "Pesquisar",
            placeholder="OS, cliente, nota fiscal, descrição, documento ou observação",
            key="busca_fin",
            persist_state="session",
        )
        f2.multiselect(
            "Tipo", tipos, key="tipo_fin", on_change=soltar_filtro_aberto, persist_state="session"
        )
        f3.multiselect(
            "Quitado", quitados, key="quitado_fin", on_change=soltar_filtro_aberto, persist_state="session"
        )
        d1, d2 = st.columns(2)
        d1.date_input(
            "Vencimento de", value=None, key="fin_de", format="DD/MM/YYYY", persist_state="session"
        )
        d2.date_input(
            "Vencimento até", value=None, key="fin_ate", format="DD/MM/YYYY", persist_state="session"
        )
        st.form_submit_button("Buscar", type="primary")
    texto = str(st.session_state.get("busca_fin") or "")
    tipo = list(st.session_state.get("tipo_fin") or [])
    quitado = list(st.session_state.get("quitado_fin") or [])
    inicio = st.session_state.get("fin_de")
    fim = st.session_state.get("fin_ate")

    params: list = []
    where = " WHERE 1=1"
    where += text_clause(
        ["os", "nome", "descricao", "documento", "forma_pagamento", "departamento"],
        texto,
        params,
        [obs_os_existe(texto, "oficina_financeiro.os")],
    )
    where += clausula_pesquisa_oficina(termo, params)
    if st.session_state.get("financeiro_aberto"):
        where += " AND " + ABERTO_SQL
    else:
        where += in_clause("tipo", tipo, params)
        where += in_clause("quitado", quitado, params)
    where += date_clause("vencimento", inicio, fim, params)
    totais = query(
        f"SELECT COUNT(*) AS n, SUM(valor) AS valor, SUM(valor_pago) AS pago, SUM(valor - valor_pago) AS aberto FROM oficina_financeiro{where}",
        tuple(params),
    )
    cols = ", ".join(FIN_COLS)
    recebida_recente = (
        "tipo = 'Receita' AND lower(IFNULL(quitado, '')) = 'sim' "
        "AND substr(IFNULL(dt_pagamento, ''), 1, 10) >= ?"
    )
    sql = (
        f"SELECT {cols} FROM oficina_financeiro{where} "
        f"ORDER BY CASE WHEN {ABERTO_SQL} THEN 0 ELSE 1 END, "
        f"CASE WHEN {recebida_recente} THEN 0 ELSE 1 END, "
        f"CASE WHEN {recebida_recente} THEN dt_pagamento END DESC, "
        "CASE WHEN vencimento IS NULL OR TRIM(vencimento) = '' THEN 1 ELSE 0 END, "
        "vencimento ASC, id ASC LIMIT 401"
    )
    frame = query(sql, tuple([*params, limite_recente, limite_recente]))
    if len(frame) > 400:
        st.caption("As 400 primeiras contas deste filtro. A lista rola dentro da grade. Refine a pesquisa para ver as demais.")
        frame = frame.head(400)
    m1, m2, m3 = st.columns(3)
    m1.metric("Linhas no filtro", inteiro(totais.iat[0, 0] or 0))
    m2.metric("Valor filtrado", brl(totais.iat[0, 1]))
    m3.metric("Saldo em aberto", brl(totais.iat[0, 3]))
    tabela_contas(frame, "todas", "fin_click_todas")
    if st.session_state.get("os_baixa_lote"):
        dialogo_baixa_lote_os()
    elif mostrar_dialogo_baixa():
        pass
    elif st.session_state.get("fin_os_perguntar") and st.session_state.get("fin_origem") != "ordens":
        dialogo_os()
    elif st.session_state.get("ultimas_lista") == "oficina":
        dialogo_ultimas_baixas()
    if rolar in {"abertas", "recentes", "todas"}:
        st.html(
            "<script>"
            f"var alvo=document.getElementById('fin-{rolar}');"
            "if(alvo){alvo.scrollIntoView({block:'start'});}"
            "</script>",
            unsafe_allow_javascript=True,
        )


CONTAS_CLIENTE_SQL = """
SELECT
    f.id,
    f.os,
    f.parcela,
    f.descricao,
    f.vencimento,
    f.quitado,
    ROUND(COALESCE(f.valor, 0), 2) AS valor,
    ROUND(COALESCE(f.valor_pago, 0), 2) AS valor_pago,
    ROUND(COALESCE(f.valor, 0) - COALESCE(f.valor_pago, 0), 2) AS saldo,
    COALESCE(
        NULLIF(TRIM(f.nome), ''),
        NULLIF(TRIM(o.nome_cliente), ''),
        NULLIF(TRIM(o.placa), ''),
        'Sem identificação'
    ) AS cliente,
    COALESCE(NULLIF(TRIM(o.placa), ''), '') AS placa,
    CASE
        WHEN lower(IFNULL(f.quitado, '')) <> 'sim'
         AND TRIM(IFNULL(f.vencimento, '')) <> ''
         AND substr(f.vencimento, 1, 10) < ?
        THEN 1 ELSE 0
    END AS vencida,
    CASE
        WHEN lower(IFNULL(f.quitado, '')) <> 'sim' THEN 1 ELSE 0
    END AS aberta
FROM oficina_financeiro f
LEFT JOIN (
    SELECT id_os,
           MAX(nome_cliente) AS nome_cliente,
           COALESCE(
               NULLIF(TRIM(MAX(placa)), ''),
               NULLIF(TRIM(MAX(placa_veiculo)), '')
           ) AS placa
    FROM oficina_os
    GROUP BY id_os
) o ON o.id_os = f.os
WHERE f.tipo = 'Receita'
"""
VERMELHO = "background-color: #f8d0d0; color: #7f1d1d"
AZUL = "background-color: #d7ebf8; color: #16324f"


def contas_clientes(hoje: str) -> pd.DataFrame:
    frame = query(CONTAS_CLIENTE_SQL, (hoje,))
    if frame.empty:
        frame["chave"] = []
        return frame
    frame["cliente"] = frame["cliente"].map(lambda valor: texto_limpo(valor) or "Sem identificação")
    frame["placa"] = frame["placa"].map(texto_limpo)
    frame["chave"] = frame["cliente"].str.casefold()
    return frame


def nome_do_grupo(valores: pd.Series) -> str:
    validos = valores.map(lambda valor: texto_limpo(valor))
    validos = validos[validos != ""]
    if validos.empty:
        return "Sem identificação"
    return str(validos.mode().iloc[0])


def chaves_da_busca(base: pd.DataFrame, termo: str) -> set[str] | None:
    if not termo.strip() or base.empty:
        return None
    mask = contem_termo(base["cliente"], termo) | contem_termo(base["placa"], termo)
    return set(base.loc[mask, "chave"])


def listas_clientes(base: pd.DataFrame, busca: set[str] | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    if base.empty:
        vazio = pd.DataFrame(columns=["chave", "cliente", "contas", "ordens", "divida", "a_vencer"])
        return vazio, vazio
    vencidas = base[base["vencida"] == 1]
    if busca is not None:
        vencidas = vencidas[vencidas["chave"].isin(busca)]
    if vencidas.empty:
        inad = pd.DataFrame(columns=["chave", "cliente", "contas", "ordens", "divida"])
    else:
        inad = (
            vencidas.groupby("chave", as_index=False)
            .agg(
                cliente=("cliente", nome_do_grupo),
                contas=("id", "count"),
                ordens=("os", "nunique"),
                divida=("saldo", "sum"),
            )
            .sort_values(["divida", "cliente"], ascending=[False, True])
            .reset_index(drop=True)
        )
        inad["divida"] = inad["divida"].round(2)
    chaves_vermelhas = set(base.loc[base["vencida"] == 1, "chave"])
    azuis = base[~base["chave"].isin(chaves_vermelhas)]
    if busca is not None:
        azuis = azuis[azuis["chave"].isin(busca)]
    if azuis.empty:
        adim = pd.DataFrame(columns=["chave", "cliente", "a_vencer"])
    else:
        a_vencer = (
            base[(base["aberta"] == 1) & (base["vencida"] == 0)]
            .groupby("chave")["saldo"]
            .sum()
        )
        adim = (
            azuis.groupby("chave", as_index=False)
            .agg(cliente=("cliente", nome_do_grupo))
            .sort_values("cliente")
            .reset_index(drop=True)
        )
        adim["a_vencer"] = adim["chave"].map(a_vencer).fillna(0).round(2)
    return inad, adim


def abrir_divida() -> None:
    click = st.session_state.get("cli_click_divida")
    if click is None:
        return
    ordem = list(st.session_state.get("cli_ordem") or [])
    rotulos = list(st.session_state.get("cli_rotulos") or [])
    nomes = list(st.session_state.get("cli_nomes") or [])
    try:
        rotulo = click.label
        indice = click.row
    except AttributeError:
        rotulo = click["label"]
        indice = click["row"]
    escolhido = None
    if isinstance(rotulo, str) and rotulos.count(rotulo) == 1:
        escolhido = rotulos.index(rotulo)
    elif isinstance(indice, int) and 0 <= indice < len(ordem):
        escolhido = indice
    if escolhido is None:
        return
    st.session_state.cli_cliente = ordem[escolhido]
    st.session_state.cli_nome = nomes[escolhido] if escolhido < len(nomes) else ordem[escolhido]
    st.session_state.cli_os = None
    st.session_state.cli_os_aberta = None


def abrir_os_cliente() -> None:
    click = st.session_state.get("cli_click_os")
    if click is None:
        return
    try:
        rotulo = click.label
    except AttributeError:
        rotulo = click["label"]
    numero = numero_os(rotulo)
    if numero is None:
        return
    st.session_state.cli_os = numero
    st.session_state.cli_os_aberta = None


def fechar_cliente() -> None:
    st.session_state.cli_cliente = None
    st.session_state.cli_nome = None
    st.session_state.cli_os = None
    st.session_state.cli_os_aberta = None


def dividas_do_cliente(base: pd.DataFrame, chave: str) -> pd.DataFrame:
    linhas = base[(base["chave"] == chave) & (base["vencida"] == 1)].copy()
    if linhas.empty:
        return linhas
    linhas["dias"] = [
        dias_em_atraso(vencimento, quitado)
        for vencimento, quitado in zip(linhas["vencimento"], linhas["quitado"], strict=True)
    ]
    linhas = linhas.sort_values(["vencimento", "os", "parcela"], kind="mergesort")
    linhas["os"] = linhas["os"].map(lambda valor: "" if numero_os(valor) is None else str(numero_os(valor)))
    linhas["vencimento"] = linhas["vencimento"].map(data_br)
    return linhas.reset_index(drop=True)


@st.dialog("Dívidas do cliente", width="large", on_dismiss=fechar_cliente)
def dialogo_dividas() -> None:
    base = contas_clientes(date.today().isoformat())
    chave = st.session_state.get("cli_cliente")
    if not chave:
        return
    nome = st.session_state.get("cli_nome") or chave
    numero = numero_os(st.session_state.get("cli_os"))
    if numero is not None and st.session_state.get("cli_os_aberta") == numero:
        if st.button("Voltar às dívidas", type="primary", key="voltar_dividas"):
            st.session_state.cli_os = None
            st.session_state.cli_os_aberta = None
            st.rerun(scope="fragment")
        st.subheader(f"O.S. O. Integrada {numero}")
        render_os(numero)
        return
    if numero is not None:
        st.write(f"Deseja ver a OS {numero} completa?")
        confirmar, cancelar = st.columns(2)
        if cancelar.button("Não", width="stretch", key="nao_ver_os_cli"):
            st.session_state.cli_os = None
            st.rerun(scope="fragment")
        if confirmar.button("Ver OS completa", type="primary", width="stretch", key="ver_os_cli"):
            st.session_state.cli_os_aberta = numero
            st.rerun(scope="fragment")
        return
    linhas = dividas_do_cliente(base, chave)
    st.subheader(nome)
    if linhas.empty:
        st.success("Este cliente não tem dívida vencida. Ele está na lista de adimplentes.")
        return
    st.caption(f"Dívida vencida: {brl(linhas['saldo'].sum())}. Clique no número da O.S. para abrir a ordem completa.")
    visivel = linhas[["os", "placa", "vencimento", "dias", "parcela", "valor", "valor_pago", "saldo", "descricao"]].copy()
    config = {
        "os": st.column_config.ButtonColumn(
            "O.S.",
            type="primary",
            pinned=True,
            help="Clique para ver a OS completa",
            on_click=abrir_os_cliente,
            key="cli_click_os",
        ),
        "placa": st.column_config.TextColumn("Placa"),
        "vencimento": st.column_config.TextColumn("Vencimento"),
        "dias": st.column_config.NumberColumn("Dias vencidos"),
        "parcela": st.column_config.TextColumn("Parcela"),
        "valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
        "valor_pago": st.column_config.NumberColumn("Valor pago", format="R$ %.2f"),
        "saldo": st.column_config.NumberColumn("Saldo", format="R$ %.2f"),
        "descricao": st.column_config.TextColumn("Descrição"),
    }
    mostrar_planilha(
        visivel,
        width="stretch",
        hide_index=True,
        height=360,
        column_config=config,
        alt=f"Dívidas de {nome}",
    )


def aba_clientes() -> None:
    hoje = date.today().isoformat()
    base = contas_clientes(hoje)
    with st.form("busca_clientes_os", border=True):
        st.text_input(
            "Pesquisar cliente",
            placeholder="Nome do cliente ou placa",
            key="busca_cli",
            persist_state="session",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_cli") or "")
    busca = chaves_da_busca(base, termo)
    inad, adim = listas_clientes(base, busca)
    with st.container(horizontal=True):
        st.metric("Inadimplentes", inteiro(len(inad)), border=True)
        st.metric("Dívida vencida", brl(inad["divida"].sum() if not inad.empty else 0), border=True)
        st.metric("Adimplentes", inteiro(len(adim)), border=True)
    st.caption(
        "A lista vermelha reúne quem tem conta de receita vencida e não quitada. "
        "Ao quitar essa conta no Financeiro, o cliente sai da lista vermelha e passa para a lista azul. "
        "Quando a conta não tem nome, o cliente aparece pela placa."
    )

    st.subheader("Inadimplentes")
    if inad.empty:
        st.info("Nenhum cliente inadimplente com esses filtros.")
        st.session_state.cli_ordem = []
        st.session_state.cli_rotulos = []
        st.session_state.cli_nomes = []
    else:
        grade = inad[["cliente", "contas", "ordens", "divida"]].copy()
        rotulos = [brl(valor) for valor in inad["divida"]]
        grade["divida"] = rotulos
        config = {
            "cliente": st.column_config.TextColumn("Cliente"),
            "contas": st.column_config.NumberColumn("Contas", format="%d"),
            "ordens": st.column_config.NumberColumn("O.S.", format="%d"),
            "divida": st.column_config.ButtonColumn(
                "Dívida",
                type="primary",
                alignment="right",
                help="Clique para ver as O.S. desta dívida",
                on_click=abrir_divida,
                key="cli_click_divida",
            ),
        }
        grade_pagina = pagina_tabela(grade, "clientes_inadimplentes")
        indices_pagina = grade_pagina.index
        st.session_state.cli_ordem = inad.loc[indices_pagina, "chave"].tolist()
        st.session_state.cli_rotulos = inad.loc[indices_pagina, "divida"].map(brl).tolist()
        st.session_state.cli_nomes = inad.loc[indices_pagina, "cliente"].tolist()
        mostrar_planilha(
            pintar_faixa(grade_pagina, VERMELHO, {"divida"}),
            width="stretch",
            hide_index=True,
            height=480,
            column_config=config,
            alt="Clientes inadimplentes",
        )

    st.subheader("Adimplentes")
    st.caption("Clientes sem conta vencida em aberto. A coluna A vencer mostra saldo que ainda não venceu.")
    if adim.empty:
        st.info("Nenhum cliente adimplente com esses filtros.")
    else:
        grade = adim[["cliente", "a_vencer"]].copy()
        config = {
            "cliente": st.column_config.TextColumn("Cliente"),
            "a_vencer": st.column_config.NumberColumn("A vencer", format="R$ %.2f"),
        }
        grade = pagina_tabela(grade, "clientes_adimplentes")
        mostrar_planilha(
            pintar_faixa(grade, AZUL),
            width="stretch",
            hide_index=True,
            height=480,
            column_config=config,
            alt="Clientes adimplentes",
        )
    if mostrar_dialogo_baixa():
        pass
    elif st.session_state.get("cli_cliente"):
        dialogo_dividas()


def aba_nfse() -> None:
    st.caption("Estas notas são NFS-e de serviço. O número da NFS-e também encontra a O.S. nas outras pesquisas.")
    status = options("SELECT DISTINCT status_nf FROM oficina_nfse WHERE status_nf IS NOT NULL ORDER BY 1")
    with st.form("busca_nfse", border=True):
        f1, f2 = st.columns([2, 1])
        f1.text_input(
            "Pesquisar",
            placeholder="Número, cliente, placa, OS, motivo ou observação",
            key="busca_nf",
        )
        f2.multiselect("Status", status, key="status_nf")
        d1, d2 = st.columns(2)
        d1.date_input("Cadastro de", value=None, key="nf_de", format="DD/MM/YYYY")
        d2.date_input("Cadastro até", value=None, key="nf_ate", format="DD/MM/YYYY")
        st.form_submit_button("Buscar", type="primary")
    texto = str(st.session_state.get("busca_nf") or "")
    escolhidos = list(st.session_state.get("status_nf") or [])
    inicio = st.session_state.get("nf_de")
    fim = st.session_state.get("nf_ate")

    params: list = []
    where = " WHERE 1=1"
    where += text_clause(
        [
            "n.numero_nf",
            "n.id_nf",
            "n.nome_cliente",
            "v.nome_os",
            "v.placa",
            "n.ref_id",
            "n.ref_nf",
            "n.motivo_nf",
            "n.status_nf",
        ],
        texto,
        params,
        [obs_os_existe(texto, "n.ref_id", "lower(n.ref_nf) = 'os'")],
    )
    where += in_clause("n.status_nf", escolhidos, params)
    where += date_clause("substr(n.data_cadastro, 1, 10)", inicio, fim, params)
    cols = ", ".join(f"n.{coluna}" if coluna != "placa" else "v.placa" for coluna in NF_COLS)
    sql = f"""
        SELECT {cols}
        FROM oficina_nfse n
        LEFT JOIN (
            SELECT id_os, MAX(placa) AS placa, MAX(nome_cliente) AS nome_os
            FROM oficina_os
            GROUP BY id_os
        ) v ON lower(n.ref_nf) = 'os' AND v.id_os = n.ref_id
        {where}
        ORDER BY n.data_cadastro DESC, n.id DESC
        LIMIT 401
    """
    notas = query(sql, tuple(params))
    if len(notas) > 400:
        st.caption("Exibindo as 400 notas mais recentes. Refine a pesquisa para ver outras notas.")
        notas = notas.head(400)
    show_table(notas, "oficina_nfse")


def barra_rolagem_superior() -> None:
    st.html(
        """
<style>
.barra-superior { overflow-x: auto; overflow-y: hidden; height: 14px; margin: 0 0 4px; }
.barra-superior::-webkit-scrollbar { height: 12px; }
.barra-superior::-webkit-scrollbar-thumb { background: #0c6b4d; border-radius: 8px; }
.barra-superior::-webkit-scrollbar-track { background: #e5f0ea; }
</style>
<script>
(function () {
  if (window.__barraSuperior) window.__barraSuperior.disconnect();
  function candidato(el) {
    if (!el || el.classList.contains("barra-superior") || el.closest(".barra-superior")) return false;
    const estilo = getComputedStyle(el);
    const eixo = estilo.overflowX;
    return (eixo === "auto" || eixo === "scroll") && el.scrollWidth > el.clientWidth + 24 && el.clientWidth > 80;
  }
  function instalar() {
    const todos = [...document.querySelectorAll("div")].filter(candidato);
    todos.filter(el => !todos.some(outro => outro !== el && el.contains(outro))).forEach(el => {
      const existente = el.previousElementSibling;
      if (el.dataset.barraSuperior === "1" && existente && existente.classList.contains("barra-superior")) {
        existente.firstElementChild.style.width = el.scrollWidth + "px";
        return;
      }
      el.dataset.barraSuperior = "1";
      const barra = document.createElement("div");
      barra.className = "barra-superior";
      const interno = document.createElement("div");
      interno.style.height = "1px";
      interno.style.width = el.scrollWidth + "px";
      barra.appendChild(interno);
      el.parentElement.insertBefore(barra, el);
      let sincronizando = false;
      barra.addEventListener("scroll", () => {
        if (sincronizando) return;
        sincronizando = true;
        el.scrollLeft = barra.scrollLeft;
        sincronizando = false;
      });
      el.addEventListener("scroll", () => {
        if (sincronizando) return;
        sincronizando = true;
        barra.scrollLeft = el.scrollLeft;
        sincronizando = false;
      });
    });
  }
  instalar();
  setTimeout(instalar, 500);
  setTimeout(instalar, 1400);
  window.__barraSuperior = new MutationObserver(() => instalar());
  window.__barraSuperior.observe(document.body, {childList: true, subtree: true});
})();
</script>
        """,
        unsafe_allow_javascript=True,
    )


def _hash_senha(senha: str, salt: bytes | None = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, 120_000)
    return salt.hex(), digest.hex()


def _senha_confere(senha: str, salt_hex: str, hash_hex: str) -> bool:
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(salt_hex), 120_000)
    return secrets.compare_digest(digest.hex(), hash_hex)


def _erro_login(login: str) -> str | None:
    login = login.strip()
    if len(login) < 3:
        return "O login precisa ter pelo menos 3 caracteres."
    if any(caractere.isspace() for caractere in login):
        return "O login não pode conter espaços."
    return None


def _erro_senha(senha: str) -> str | None:
    if len(senha) < 6:
        return "A senha precisa ter pelo menos 6 caracteres."
    return None


def garantir_usuarios() -> None:
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_usuario (
                    id bigserial PRIMARY KEY,
                    nome text NOT NULL,
                    login text NOT NULL,
                    senha_salt text NOT NULL,
                    senha_hash text NOT NULL,
                    administrador boolean NOT NULL DEFAULT false,
                    ativo boolean NOT NULL DEFAULT true,
                    criado_em timestamptz NOT NULL DEFAULT now()
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS painel_usuario_login_lower
                ON painel_usuario (lower(login))
                """
            )
        )
        conn.execute(
            text(
                """
                ALTER TABLE painel_usuario
                ADD COLUMN IF NOT EXISTS trocar_senha boolean NOT NULL DEFAULT false
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_log (
                    id bigserial PRIMARY KEY,
                    quando timestamptz NOT NULL DEFAULT now(),
                    usuario_id bigint,
                    usuario_nome text,
                    usuario_login text,
                    acao text NOT NULL,
                    detalhe text NOT NULL
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE INDEX IF NOT EXISTS painel_log_quando
                ON painel_log (quando DESC)
                """
            )
        )
        conn.execute(
            text(
                """
                ALTER TABLE painel_log
                ADD COLUMN IF NOT EXISTS origem text
                """
            )
        )
        conn.execute(
            text(
                """
                ALTER TABLE painel_log
                ADD COLUMN IF NOT EXISTS modulo text
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_presenca (
                    sessao text PRIMARY KEY,
                    usuario_id bigint NOT NULL,
                    visto_em timestamptz NOT NULL DEFAULT now(),
                    conectado boolean NOT NULL DEFAULT true
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE INDEX IF NOT EXISTS painel_presenca_usuario
                ON painel_presenca (usuario_id)
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_sessao (
                    token_hash text PRIMARY KEY,
                    usuario_id bigint NOT NULL,
                    visto_em timestamptz NOT NULL DEFAULT now()
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE INDEX IF NOT EXISTS painel_sessao_usuario
                ON painel_sessao (usuario_id)
                """
            )
        )
        conn.execute(
            text(
                """
                ALTER TABLE painel_sessao
                ADD COLUMN IF NOT EXISTS criado_em timestamptz DEFAULT now()
                """
            )
        )
        conn.execute(
            text(
                """
                UPDATE painel_sessao
                SET criado_em = visto_em
                WHERE criado_em IS NULL
                """
            )
        )


def _host_local(host: str) -> bool:
    if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".local"):
        return True
    partes = host.split(".")
    if len(partes) == 4 and all(parte.isdigit() for parte in partes):
        primeiro, segundo = int(partes[0]), int(partes[1])
        if primeiro == 10 or (primeiro == 192 and segundo == 168):
            return True
        if primeiro == 172 and 16 <= segundo <= 31:
            return True
    return False


MODULO_OS = "OS - Oficina Integrada"
MODULO_PV = "PV - Next"
ROTULOS_MODULO = {"os": MODULO_OS, "pv": MODULO_PV}


def origem_acesso() -> str:
    url = st.context.url or ""
    host = (urlsplit(url).hostname or "").lower() if url else ""
    if not host:
        bruto = ""
        try:
            bruto = st.context.headers.get("host") or ""
        except Exception:
            bruto = ""
        host = bruto.split(":")[0].strip().lower()
    if _host_local(host):
        return "Local"
    if not host:
        return "Não informado"
    return "Público"


def texto_link_acesso() -> str:
    origem = origem_acesso()
    if origem == "Local":
        return "pelo link local"
    if origem == "Público":
        return "pelo link público"
    return "por um link não identificado"


def registrar_log(
    acao: str,
    detalhe: str,
    *,
    usuario: dict | None = None,
    login_informado: str | None = None,
    modulo: str | None = None,
    conn=None,
) -> None:
    if usuario is None and login_informado is None:
        usuario = st.session_state.get("usuario")
    usuario = usuario or {}
    usuario_id = usuario.get("id")
    params = {
        "usuario_id": int(usuario_id) if usuario_id is not None else None,
        "usuario_nome": (usuario.get("nome") or login_informado or "").strip() or None,
        "usuario_login": (usuario.get("login") or login_informado or "").strip() or None,
        "acao": acao,
        "detalhe": detalhe,
        "origem": origem_acesso(),
        "modulo": modulo if modulo is not None else ROTULOS_MODULO.get(st.session_state.get("modulo") or ""),
    }
    sql = text(
        """
        INSERT INTO painel_log
            (usuario_id, usuario_nome, usuario_login, acao, detalhe, origem, modulo)
        VALUES
            (:usuario_id, :usuario_nome, :usuario_login, :acao, :detalhe, :origem, :modulo)
        """
    )
    if conn is not None:
        conn.execute(sql, params)
        return
    with engine().begin() as proprio:
        proprio.execute(sql, params)


def garantir_historico() -> None:
    if st.session_state.get("historico_ok"):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_alteracao (
                    id bigserial PRIMARY KEY,
                    quando timestamptz NOT NULL DEFAULT now(),
                    usuario_nome text,
                    usuario_login text,
                    escopo text NOT NULL,
                    registro text NOT NULL,
                    campo text NOT NULL,
                    anterior text,
                    novo text
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE INDEX IF NOT EXISTS painel_alteracao_quando
                ON painel_alteracao (quando DESC)
                """
            )
        )
    st.session_state.historico_ok = True


def _igual_historico(anterior, novo) -> bool:
    antes = texto_banco(anterior)
    depois = texto_banco(novo)
    if antes == depois:
        return True
    try:
        if abs(float(antes.replace(",", ".")) - float(depois.replace(",", "."))) < 0.001:
            return True
    except ValueError:
        pass
    data_antes, data_depois = data_iso(antes), data_iso(depois)
    return bool(data_antes and data_depois and data_antes == data_depois)


def registrar_alteracoes(escopo: str, registro: str, antes: dict, depois: dict, conn=None) -> int:
    garantir_historico()
    usuario = st.session_state.get("usuario") or {}
    nome = (usuario.get("nome") or "").strip() or None
    login = (usuario.get("login") or "").strip() or None
    mudancas = [
        (campo, texto_banco(antes.get(campo)), texto_banco(depois.get(campo)))
        for campo in depois
        if not _igual_historico(antes.get(campo), depois.get(campo))
    ]
    if not mudancas:
        return 0
    sql = text(
        """
        INSERT INTO painel_alteracao
            (usuario_nome, usuario_login, escopo, registro, campo, anterior, novo)
        VALUES
            (:usuario_nome, :usuario_login, :escopo, :registro, :campo, :anterior, :novo)
        """
    )

    def gravar(destino) -> None:
        for campo, anterior, novo in mudancas:
            destino.execute(
                sql,
                {
                    "usuario_nome": nome,
                    "usuario_login": login,
                    "escopo": escopo,
                    "registro": str(registro),
                    "campo": campo,
                    "anterior": anterior or None,
                    "novo": novo or None,
                },
            )

    if conn is not None:
        gravar(conn)
    else:
        with engine().begin() as proprio:
            gravar(proprio)
    return len(mudancas)


def listar_alteracoes(escopo: str | None = None, registro: str | None = None, limite: int = 500) -> pd.DataFrame:
    garantir_historico()
    filtros = []
    params: dict = {"limite": int(limite)}
    if escopo:
        filtros.append("escopo = :escopo")
        params["escopo"] = escopo
    if registro:
        filtros.append("registro = :registro")
        params["registro"] = str(registro)
    where = f"WHERE {' AND '.join(filtros)}" if filtros else ""
    with engine().connect() as conn:
        linhas = conn.execute(
            text(
                f"""
                SELECT quando AT TIME ZONE 'America/Sao_Paulo' AS quando,
                       COALESCE(usuario_nome, '') AS usuario,
                       COALESCE(usuario_login, '') AS login,
                       escopo, registro, campo,
                       COALESCE(anterior, '') AS anterior,
                       COALESCE(novo, '') AS novo
                FROM painel_alteracao
                {where}
                ORDER BY id DESC
                LIMIT :limite
                """
            ),
            params,
        ).mappings().all()
    frame = pd.DataFrame(linhas)
    if frame.empty:
        return pd.DataFrame(columns=["quando", "usuario", "login", "escopo", "registro", "campo", "anterior", "novo"])
    frame["quando"] = pd.to_datetime(frame["quando"])
    return frame


ROTULO_ESCOPO = {
    "pedido": "Pedido",
    "os": "Ordem de serviço",
    "cadastro_cliente": "Cliente",
    "cadastro_fornecedor": "Fornecedor",
    "produto": "Produto",
    "servico": "Serviço",
    "baixa_next": "Baixa NeXT",
    "baixa_oficina": "Baixa oficina",
}
ROTULO_CAMPO_HIST = {
    "emissao": "Data de emissão",
    "entrega": "Data de entrega",
    "baixa": "Data da baixa",
    "status": "Status",
    "cliente": "Cliente",
    "vendedor": "Vendedor",
    "condicao": "Condição",
    "cond_entrega": "Condição de entrega",
    "obs": "Observação",
    "extra": "Observação",
    "funcionario": "Funcionário",
    "veiculo": "Veículo",
    "chassi": "Chassi",
    "tipo": "Tipo",
    "nome": "Nome",
    "fantasia": "Fantasia",
    "documento": "Documento",
    "telefone": "Telefone",
    "email": "E-mail",
    "endereco": "Endereço",
    "bairro": "Bairro",
    "cidade": "Cidade",
    "descricao": "Descrição",
    "marca": "Marca",
    "grupo": "Grupo",
    "unidade": "Unidade",
    "local_estoque": "Local",
    "estoque": "Estoque",
    "estoque_minimo": "Estoque mínimo",
    "preco_venda": "Preço",
    "valor": "Valor",
    "quitado": "Quitado",
    "valor_pago": "Valor pago",
    "data_pagamento": "Data do pagamento",
    "juros": "Juros",
    "multa": "Multa",
    "obs_conta": "Obs",
}


def mostrar_historico_alteracao(escopo: str | None = None, registro: str | None = None) -> None:
    if not usuario_admin():
        return
    registros = listar_alteracoes(escopo, registro)
    st.subheader("Histórico de alterações")
    st.caption("Valor anterior e valor novo de cada campo gravado pelo administrador.")
    if registros.empty:
        st.info("Nenhuma alteração gravada ainda." if not escopo else "Nenhuma alteração gravada neste registro.")
        return
    tabela = registros.copy()
    tabela["escopo"] = tabela["escopo"].map(lambda valor: ROTULO_ESCOPO.get(str(valor), str(valor)))
    tabela["campo"] = tabela["campo"].map(lambda valor: ROTULO_CAMPO_HIST.get(str(valor), str(valor)))
    tabela = tabela.rename(
        columns={
            "quando": "Quando",
            "usuario": "Usuário",
            "login": "Login",
            "escopo": "Onde",
            "registro": "Registro",
            "campo": "Campo",
            "anterior": "Antes",
            "novo": "Depois",
        }
    )
    mostrar_planilha(
        tabela,
        hide_index=True,
        width="stretch",
        height=min(420, max(160, 48 + len(tabela) * 35)),
        column_config={
            "Quando": st.column_config.DatetimeColumn("Quando", format="DD/MM/YYYY HH:mm"),
            "Antes": st.column_config.TextColumn("Antes", width="medium"),
            "Depois": st.column_config.TextColumn("Depois", width="medium"),
        },
        alt="Histórico de alterações",
    )


def listar_log(limite: int = 400) -> pd.DataFrame:
    colunas = ["quando", "usuario", "login", "acao", "modulo", "origem", "detalhe"]
    with engine().connect() as conn:
        linhas = conn.execute(
            text(
                """
                SELECT quando AT TIME ZONE 'America/Sao_Paulo' AS quando,
                       COALESCE(usuario_nome, '') AS usuario,
                       COALESCE(usuario_login, '') AS login,
                       acao,
                       COALESCE(NULLIF(modulo, ''), '—') AS modulo,
                       COALESCE(NULLIF(origem, ''), 'Não informado') AS origem,
                       detalhe
                FROM painel_log
                ORDER BY id DESC
                LIMIT :limite
                """
            ),
            {"limite": int(limite)},
        ).mappings().all()
    frame = pd.DataFrame(linhas, columns=colunas)
    if not frame.empty:
        frame["quando"] = pd.to_datetime(frame["quando"])
    return frame


SEGUNDOS_ONLINE = 120


HORAS_INATIVIDADE = 2
COOKIE_SESSAO = "painel_sessao"


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _definir_cookie_sessao(token: str | None) -> None:
    seguro = "; Secure" if str(st.context.url or "").startswith("https://") else ""
    if token:
        valor = f"{COOKIE_SESSAO}={token}; Path=/; Max-Age={HORAS_INATIVIDADE * 3600}; SameSite=Lax{seguro}"
    else:
        valor = f"{COOKIE_SESSAO}=; Path=/; Max-Age=0; SameSite=Lax{seguro}"
    st.html(
        f"<script>document.cookie = {json.dumps(valor)};</script>",
        unsafe_allow_javascript=True,
    )


def _token_do_cookie() -> str:
    try:
        return str(st.context.cookies[COOKIE_SESSAO] or "").strip()
    except Exception:
        return ""


def _token_da_url() -> str:
    valor = st.query_params.get("sessao", "")
    if isinstance(valor, (list, tuple)):
        valor = valor[0] if valor else ""
    return str(valor or "").strip()


def _publicar_token_na_url(token: str) -> None:
    if _token_da_url() == token:
        return
    st.query_params["sessao"] = token


def _limpar_token_da_url() -> None:
    if "sessao" in st.query_params:
        del st.query_params["sessao"]


_PAGINA_URL = ("mod", "tela", "menu", "rotulo", "produto", "doc", "docid", "aba", "osnum")


def _param_url(nome: str) -> str:
    valor = st.query_params.get(nome, "")
    if isinstance(valor, (list, tuple)):
        valor = valor[0] if valor else ""
    return str(valor or "").strip()


def restaurar_pagina() -> None:
    if st.session_state.get("pagina_restaurada"):
        return
    st.session_state.pagina_restaurada = True
    modulo = _param_url("mod")
    if modulo in {"pv", "os"}:
        st.session_state.modulo = modulo
    tela = _param_url("tela")
    if tela:
        st.session_state.tela_next = tela
    menu = _param_url("menu")
    if menu:
        st.session_state.menu_next_aberto = menu
    rotulo = _param_url("rotulo")
    if rotulo:
        st.session_state.tela_next_rotulo = rotulo
    produto = _param_url("produto")
    if produto:
        st.session_state.nx_produto_aberto = produto
    documento = _param_url("doc")
    docid = _param_url("docid")
    if documento and docid:
        st.session_state.cruz_doc_tipo = documento
        st.session_state.cruz_doc_id = docid
        st.session_state.cruz_lista = documento
    aba = _param_url("aba")
    if aba:
        st.session_state.aba = aba
    osnum = numero_os(_param_url("osnum"))
    if osnum is not None:
        st.session_state.fin_os_perguntar = osnum
        st.session_state.fin_os_aberta = osnum


def publicar_pagina() -> None:
    if "painel" in st.query_params:
        del st.query_params["painel"]
    os_aberta = st.session_state.get("fin_os_aberta")
    if os_aberta is None:
        os_aberta = st.session_state.get("fin_os_perguntar")
    tela_atual = str(st.session_state.get("tela_next") or "")
    desejado = {
        "mod": str(st.session_state.get("modulo") or ""),
        "tela": tela_atual,
        "menu": str(st.session_state.get("menu_next_aberto") or ""),
        "rotulo": str(st.session_state.get("tela_next_rotulo") or ""),
        "produto": str(st.session_state.get("nx_produto_aberto") or "") if tela_atual == "produtos" else "",
        "doc": str(st.session_state.get("cruz_doc_tipo") or "") if st.session_state.get("cruz_doc_id") else "",
        "docid": str(st.session_state.get("cruz_doc_id") or ""),
        "aba": str(st.session_state.get("aba") or ""),
        "osnum": "" if os_aberta is None else str(os_aberta),
    }
    for chave, valor in desejado.items():
        if valor:
            if _param_url(chave) != valor:
                st.query_params[chave] = valor
        elif chave in st.query_params:
            del st.query_params[chave]


def _limpar_pagina_da_url() -> None:
    for chave in _PAGINA_URL:
        if chave in st.query_params:
            del st.query_params[chave]


def abrir_sessao_duravel(usuario: dict) -> None:
    token = secrets.token_urlsafe(32)
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO painel_sessao (token_hash, usuario_id, visto_em, criado_em)
                VALUES (:token_hash, :usuario_id, now(), now())
                """
            ),
            {"token_hash": _hash_token(token), "usuario_id": int(usuario["id"])},
        )
    st.session_state.token_sessao = token
    st.session_state.cookie_gravado_em = 0
    _publicar_token_na_url(token)


def _apagar_sessao_duravel() -> None:
    token = st.session_state.get("token_sessao")
    if not token:
        return
    with engine().begin() as conn:
        conn.execute(
            text("DELETE FROM painel_sessao WHERE token_hash = :token_hash"),
            {"token_hash": _hash_token(str(token))},
        )


def restaurar_sessao_duravel() -> None:
    token = _token_do_cookie() or _token_da_url()
    if len(token) < 20:
        return
    try:
        with engine().begin() as conn:
            conn.execute(
                text(
                    """
                    DELETE FROM painel_sessao
                    WHERE visto_em < now() - (:horas * interval '1 hour')
                    """
                ),
                {"horas": HORAS_INATIVIDADE},
            )
            linha = conn.execute(
                text(
                    """
                    UPDATE painel_sessao
                    SET visto_em = now()
                    WHERE token_hash = :token_hash
                      AND visto_em >= now() - (:horas * interval '1 hour')
                    RETURNING usuario_id
                    """
                ),
                {"token_hash": _hash_token(token), "horas": HORAS_INATIVIDADE},
            ).first()
    except Exception:
        return
    if linha is None:
        st.session_state.encerrar_cookie = True
        _limpar_token_da_url()
        return
    usuario = usuario_sessao(int(linha[0]))
    if usuario is None:
        st.session_state.encerrar_cookie = True
        _limpar_token_da_url()
        return
    st.session_state.usuario = usuario
    st.session_state.token_sessao = token
    st.session_state.cookie_gravado_em = 0
    _publicar_token_na_url(token)


def renovar_atividade() -> bool:
    token = st.session_state.get("token_sessao")
    if not token:
        return False
    try:
        with engine().begin() as conn:
            linha = conn.execute(
                text(
                    """
                    UPDATE painel_sessao
                    SET visto_em = now()
                    WHERE token_hash = :token_hash
                      AND visto_em >= now() - (:horas * interval '1 hour')
                    RETURNING usuario_id
                    """
                ),
                {"token_hash": _hash_token(str(token)), "horas": HORAS_INATIVIDADE},
            ).first()
    except Exception:
        return True
    return linha is not None


def manter_cookie_sessao() -> None:
    token = st.session_state.get("token_sessao")
    if not token:
        return
    _publicar_token_na_url(str(token))
    _definir_cookie_sessao(str(token))
    st.session_state.cookie_gravado_em = datetime.now().timestamp()


def id_sessao() -> str:
    sessao = st.session_state.get("sessao_id")
    if not sessao:
        sessao = uuid.uuid4().hex
        st.session_state.sessao_id = sessao
    return str(sessao)


def marcar_presenca(usuario_id: int) -> None:
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO painel_presenca (sessao, usuario_id, visto_em, conectado)
                VALUES (:sessao, :usuario_id, now(), true)
                ON CONFLICT (sessao) DO UPDATE
                SET usuario_id = EXCLUDED.usuario_id,
                    visto_em = now(),
                    conectado = true
                """
            ),
            {"sessao": id_sessao(), "usuario_id": int(usuario_id)},
        )


def desconectar_sessao() -> None:
    sessao = st.session_state.get("sessao_id")
    if not sessao:
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                UPDATE painel_presenca
                SET conectado = false,
                    visto_em = now()
                WHERE sessao = :sessao
                """
            ),
            {"sessao": sessao},
        )


def listar_presenca() -> pd.DataFrame:
    colunas = ["usuario", "login", "situacao", "ultimo_acesso"]
    with engine().connect() as conn:
        linhas = conn.execute(
            text(
                """
                SELECT u.nome AS usuario,
                       u.login,
                       CASE
                           WHEN NOT u.ativo THEN 'Inativo'
                           WHEN COALESCE(p.online, false) THEN 'Conectado'
                           ELSE 'Desconectado'
                       END AS situacao,
                       p.ultimo_acesso
                FROM painel_usuario u
                LEFT JOIN LATERAL (
                    SELECT bool_or(
                               conectado
                               AND visto_em > now() - make_interval(secs => :segundos)
                           ) AS online,
                           MAX(visto_em) AT TIME ZONE 'America/Sao_Paulo' AS ultimo_acesso
                    FROM painel_presenca
                    WHERE usuario_id = u.id
                ) p ON true
                ORDER BY
                    CASE
                        WHEN NOT u.ativo THEN 2
                        WHEN COALESCE(p.online, false) THEN 0
                        ELSE 1
                    END,
                    u.nome,
                    u.login
                """
            ),
            {"segundos": SEGUNDOS_ONLINE},
        ).mappings().all()
    frame = pd.DataFrame(linhas, columns=colunas)
    if not frame.empty:
        frame["ultimo_acesso"] = pd.to_datetime(frame["ultimo_acesso"])
    return frame


@st.fragment(run_every="45s")
def pulso_presenca() -> None:
    usuario = st.session_state.get("usuario")
    if not usuario or not usuario.get("id"):
        return
    agora = datetime.now().timestamp()
    if st.session_state.get("pulso_em", 0) + 25 > agora:
        return
    try:
        marcar_presenca(int(usuario["id"]))
    except Exception:
        return
    st.session_state.pulso_em = agora


@st.fragment(run_every="30s")
def mostrar_presenca() -> None:
    quadro = listar_presenca()
    st.subheader("Conexões")
    if quadro.empty:
        st.info("Nenhum usuário cadastrado.")
        return
    conectados = int((quadro["situacao"] == "Conectado").sum())
    st.caption(
        f"{inteiro(conectados)} conectado(s). "
        "A pessoa fica conectada com o painel aberto e desconectada ao sair, "
        "ou cerca de 2 minutos depois de fechar a tela."
    )
    tabela = quadro.rename(
        columns={
            "usuario": "Usuário",
            "login": "Login",
            "situacao": "Situação",
            "ultimo_acesso": "Último acesso",
        }
    )
    mostrar_planilha(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "Último acesso": st.column_config.DatetimeColumn(
                "Último acesso",
                format="DD/MM/YYYY HH:mm",
            ),
        },
        alt="Usuários conectados e último acesso",
    )


def encerrar_sessao() -> None:
    usuario = st.session_state.get("usuario")
    if usuario:
        registrar_log("Saída", f"Saiu do painel {texto_link_acesso()}.", usuario=usuario)
    desconectar_sessao()
    _apagar_sessao_duravel()
    st.session_state.encerrar_cookie = True
    st.session_state.pop("usuario", None)
    st.session_state.pop("token_sessao", None)
    st.session_state.pop("modulo", None)
    _limpar_pagina_da_url()
    _limpar_token_da_url()
    st.rerun()


def contar_usuarios() -> int:
    with engine().connect() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM painel_usuario")).scalar()
    return int(total or 0)


def autenticar(login: str, senha: str) -> tuple[dict | None, str | None]:
    with engine().connect() as conn:
        linha = conn.execute(
            text(
                """
                SELECT id, nome, login, senha_salt, senha_hash, administrador, ativo, trocar_senha
                FROM painel_usuario
                WHERE lower(login) = lower(:login)
                """
            ),
            {"login": login.strip()},
        ).mappings().first()
    if linha is None or not _senha_confere(senha, linha["senha_salt"], linha["senha_hash"]):
        return None, "Login ou senha incorretos."
    if not linha["ativo"]:
        return None, "Este usuário está desativado."
    return {
        "id": int(linha["id"]),
        "nome": linha["nome"],
        "login": linha["login"],
        "administrador": bool(linha["administrador"]),
        "trocar_senha": bool(linha["trocar_senha"]),
    }, None


def usuario_sessao(usuario_id: int) -> dict | None:
    with engine().connect() as conn:
        linha = conn.execute(
            text(
                """
                SELECT id, nome, login, administrador, ativo, trocar_senha
                FROM painel_usuario
                WHERE id = :id
                """
            ),
            {"id": usuario_id},
        ).mappings().first()
    if linha is None or not linha["ativo"]:
        return None
    return {
        "id": int(linha["id"]),
        "nome": linha["nome"],
        "login": linha["login"],
        "administrador": bool(linha["administrador"]),
        "trocar_senha": bool(linha["trocar_senha"]),
    }


def criar_usuario(
    nome: str,
    login: str,
    senha: str,
    administrador: bool,
    exigir_troca: bool = True,
) -> str | None:
    nome = nome.strip()
    login = login.strip()
    if not nome:
        return "Informe o nome."
    erro = _erro_login(login) or _erro_senha(senha)
    if erro:
        return erro
    salt, digest = _hash_senha(senha)
    try:
        with engine().begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO painel_usuario
                        (nome, login, senha_salt, senha_hash, administrador, trocar_senha)
                    VALUES
                        (:nome, :login, :salt, :digest, :administrador, :trocar_senha)
                    """
                ),
                {
                    "nome": nome,
                    "login": login,
                    "salt": salt,
                    "digest": digest,
                    "administrador": administrador,
                    "trocar_senha": exigir_troca,
                },
            )
    except IntegrityError:
        return "Já existe um usuário com esse login."
    return None


def listar_usuarios() -> pd.DataFrame:
    with engine().connect() as conn:
        linhas = conn.execute(
            text(
                """
                SELECT id, nome, login, administrador, ativo, trocar_senha
                FROM painel_usuario
                ORDER BY nome, login
                """
            )
        ).mappings().all()
    return pd.DataFrame(
        linhas,
        columns=["id", "nome", "login", "administrador", "ativo", "trocar_senha"],
    )


def admins_ativos(exceto_id: int | None = None) -> int:
    sql = "SELECT COUNT(*) FROM painel_usuario WHERE administrador AND ativo"
    params: dict = {}
    if exceto_id is not None:
        sql += " AND id <> :id"
        params["id"] = exceto_id
    with engine().connect() as conn:
        total = conn.execute(text(sql), params).scalar()
    return int(total or 0)


def definir_ativo(usuario_id: int, ativo: bool) -> str | None:
    if not ativo and admins_ativos(exceto_id=usuario_id) == 0:
        return "É preciso manter pelo menos um administrador ativo."
    with engine().begin() as conn:
        conn.execute(
            text("UPDATE painel_usuario SET ativo = :ativo WHERE id = :id"),
            {"ativo": ativo, "id": usuario_id},
        )
    return None


def definir_senha(usuario_id: int, senha: str, exigir_troca: bool) -> str | None:
    erro = _erro_senha(senha)
    if erro:
        return erro
    salt, digest = _hash_senha(senha)
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                UPDATE painel_usuario
                SET senha_salt = :salt, senha_hash = :digest, trocar_senha = :trocar_senha
                WHERE id = :id
                """
            ),
            {"salt": salt, "digest": digest, "trocar_senha": exigir_troca, "id": usuario_id},
        )
    return None


def senha_confere_id(usuario_id: int, senha: str) -> bool:
    with engine().connect() as conn:
        linha = conn.execute(
            text("SELECT senha_salt, senha_hash FROM painel_usuario WHERE id = :id"),
            {"id": usuario_id},
        ).mappings().first()
    if linha is None:
        return False
    return _senha_confere(senha, linha["senha_salt"], linha["senha_hash"])


def _parametro(nome: str) -> str:
    valor = st.query_params.get(nome, "")
    if isinstance(valor, (list, tuple)):
        valor = valor[0] if valor else ""
    return str(valor or "").strip()


def url_painel_reposicao() -> str:
    atual = (st.context.url or "").split("?")[0].rstrip("/")
    if not atual:
        atual = "https://planilhasoficinaintegrada-3qrhgcdbmxmiz2meiududc.streamlit.app"
    return f"{atual}/?painel=reposicao"


def pedido_reposicao_aberto() -> bool:
    return _parametro("painel") == "reposicao"


def botao_copiar_link(url: str, chave: str, cor: str = "#16324f") -> None:
    endereco = json.dumps(url)
    st.html(
        f"""
        <div class="copiar-link" data-copiar="{html.escape(chave, quote=True)}">
          <button type="button" id="btn-{html.escape(chave)}"
            style="background:#0c6b4d;color:#f4fbf7;border:1px solid #084a36;border-radius:8px;
                   padding:0.55rem 1rem;font-weight:700;cursor:pointer;width:100%;">
            Copiar link
          </button>
          <p id="aviso-{html.escape(chave)}" style="margin:0.35rem 0 0;font-size:0.9rem;color:{html.escape(cor)};"></p>
        </div>
        <script>
        (function () {{
          const botao = document.getElementById("btn-{chave}");
          const aviso = document.getElementById("aviso-{chave}");
          if (!botao || botao.dataset.ligado) return;
          botao.dataset.ligado = "1";
          botao.addEventListener("click", async function () {{
            const texto = {endereco};
            try {{
              await navigator.clipboard.writeText(texto);
              aviso.textContent = "Link copiado.";
            }} catch (erro) {{
              aviso.textContent = texto;
            }}
          }});
        }})();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def atalho_reposicao_login() -> None:
    st.divider()
    st.subheader("Reposição de peças")
    st.caption("Sem senha. Abre a lista para anotar a peça que está acabando.")
    abrir, copiar = st.columns(2, vertical_alignment="center")
    if abrir.button(
        "Reposição de peças",
        type="primary",
        width="stretch",
        key="abrir_reposicao_login",
    ):
        st.query_params["painel"] = "reposicao"
        st.rerun()
    with copiar:
        botao_copiar_link(url_painel_reposicao(), "login", "#d5e4ee")


LIMITE_PEDIDOS_REPOSICAO = 500


def aparar_pedidos_reposicao(conn) -> None:
    conn.execute(
        text(
            """
            DELETE FROM painel_pedido_reposicao
            WHERE linha < (
                SELECT MIN(recentes.linha) FROM (
                    SELECT linha
                    FROM painel_pedido_reposicao
                    ORDER BY linha DESC
                    LIMIT :limite
                ) recentes
            )
            """
        ),
        {"limite": LIMITE_PEDIDOS_REPOSICAO},
    )


def apagar_ultimo_pedido(conn) -> None:
    conn.execute(
        text(
            """
            DELETE FROM painel_pedido_reposicao
            WHERE linha = (
                SELECT linha
                FROM painel_pedido_reposicao
                ORDER BY linha ASC
                LIMIT 1
            )
            AND (SELECT COUNT(*) FROM painel_pedido_reposicao) > 1
            """
        )
    )


def garantir_pedido_reposicao() -> None:
    if (
        st.session_state.get("pedido_reposicao_ok")
        and st.session_state.get("pedido_reposicao_observacao_ok")
        and st.session_state.get("pedido_reposicao_limite_ok")
    ):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_pedido_reposicao (
                    linha integer PRIMARY KEY,
                    quantidade double precision,
                    marcacao text,
                    situacao text,
                    loja text,
                    codigo text,
                    descricao text,
                    preco double precision,
                    marca text,
                    preco_2 double precision,
                    marca_2 text,
                    preco_3 double precision,
                    marca_3 text,
                    preco_4 double precision,
                    marca_4 text
                )
                """
            )
        )
        conn.execute(
            text("ALTER TABLE painel_pedido_reposicao ADD COLUMN IF NOT EXISTS observacao text")
        )
        aparar_pedidos_reposicao(conn)
    st.session_state.pedido_reposicao_ok = True
    st.session_state.pedido_reposicao_observacao_ok = True
    st.session_state.pedido_reposicao_limite_ok = True
    ler_pedidos_reposicao.clear()


@st.cache_data(ttl=300, show_spinner=False)
def ler_pedidos_reposicao() -> pd.DataFrame:
    return query(
        """
        SELECT linha, quantidade, marcacao, situacao, loja, codigo, descricao, observacao,
               preco, marca, preco_2, marca_2, preco_3, marca_3, preco_4, marca_4
        FROM painel_pedido_reposicao
        ORDER BY linha DESC
        LIMIT 500
        """
    )


def abrir_painel_pedidos() -> None:
    st.session_state.ver_pedidos = True
    st.rerun()


def _texto_planilha(valor) -> str | None:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return None
    texto = str(valor).strip()
    return texto or None


def descricao_com_observacao(descricao, observacao) -> str:
    base = _texto_planilha(descricao) or ""
    nota = _texto_planilha(observacao) or ""
    if nota:
        return f"{base} ({nota})".strip()
    return base


def rotulo_marcacao(valor) -> str:
    texto = (_texto_planilha(valor) or "").casefold()
    if texto == "ve":
        return "Vendido"
    if texto == "re":
        return "Reposição"
    return _texto_planilha(valor) or ""


def pintar_vendido(frame: pd.DataFrame):
    limite = int(pd.options.styler.render.max_elements)
    if frame.size > limite:
        pd.set_option("styler.render.max_elements", int(frame.size))

    def cor(linha):
        vendido = str(linha.get("RE/VE") or "").casefold() == "vendido"
        tinta = "background-color: #0c6b4d; color: #f4fbf7; font-weight: 700" if vendido else ""
        return [tinta if coluna == "RE/VE" else "" for coluna in linha.index]

    return frame.style.apply(cor, axis=1)


def _atualizar_grade_pedidos() -> None:
    st.session_state.repo_grade_versao = int(st.session_state.get("repo_grade_versao") or 0) + 1


def lancar_item_pedido(
    marcacao: str,
    codigo: str,
    descricao: str,
    observacao: str,
    quantidade: float | None = None,
) -> None:
    codigo = str(codigo or "").strip()
    descricao = str(descricao or "").strip()
    observacao = str(observacao or "").strip()
    if not codigo and not descricao:
        st.session_state.repo_ok = ""
        st.session_state.repo_aviso = "Digite a peça ou o código."
        return
    try:
        garantir_pedido_reposicao()
        with engine().begin() as conn:
            atual = conn.execute(text("SELECT COALESCE(MAX(linha), 0) FROM painel_pedido_reposicao")).scalar()
            conn.execute(
                text(
                    """
                    INSERT INTO painel_pedido_reposicao
                        (linha, marcacao, codigo, descricao, observacao, quantidade)
                    VALUES (:linha, :marcacao, :codigo, :descricao, :observacao, :quantidade)
                    """
                ),
                {
                    "linha": int(atual or 0) + 1,
                    "marcacao": marcacao,
                    "codigo": codigo or None,
                    "descricao": descricao or None,
                    "observacao": observacao or None,
                    "quantidade": _quantidade_planilha(quantidade),
                },
            )
            aparar_pedidos_reposicao(conn)
    except Exception as erro:
        st.session_state.repo_ok = ""
        aviso = re.sub(r"postgres(?:ql)?(?:\+psycopg)?://\S+", "", str(erro))
        st.session_state.repo_aviso = (
            "Não foi possível anotar esta peça. "
            + (aviso[:160] or "Clique em Anotar de novo.")
        )
        return
    ler_pedidos_reposicao.clear()
    _atualizar_grade_pedidos()
    st.session_state.repo_aviso = ""
    st.session_state.repo_ok = f"Anotado: {descricao_com_observacao(descricao, observacao)}"


def _quantidade_planilha(valor) -> float | None:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return None
    if isinstance(valor, str):
        texto = valor.strip().replace(",", ".")
        if not texto:
            return None
        try:
            return float(texto)
        except ValueError:
            return None
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    if pd.isna(numero):
        return None
    return numero


def gravar_anotacoes_reposicao(editado: pd.DataFrame, original: pd.DataFrame) -> int:
    if len(editado) != len(original):
        return 0
    alterados = []
    for indice in range(len(original)):
        base = original.iloc[indice]
        item = editado.iloc[indice]
        novo = {
            "linha": int(base["linha"]),
            "descricao": _texto_planilha(item.get("Peça")),
            "codigo": _texto_planilha(item.get("Código")),
            "quantidade": _quantidade_planilha(item.get("Qtde")),
            "observacao": _texto_planilha(item.get("Nota")),
            "loja": _texto_planilha(item.get("Onde pedir")),
            "situacao": _texto_planilha(item.get("Pedido")),
        }
        anterior = {
            "descricao": _texto_planilha(base["descricao"]),
            "codigo": _texto_planilha(base["codigo"]),
            "quantidade": _quantidade_planilha(base["quantidade"]),
            "observacao": _texto_planilha(base["observacao"]),
            "loja": _texto_planilha(base["loja"]),
            "situacao": _texto_planilha(base["situacao"]),
        }
        if all(novo[campo] == anterior[campo] for campo in anterior):
            continue
        if (
            novo["quantidade"] is not None
            and anterior["quantidade"] is not None
            and round(novo["quantidade"], 2) == round(anterior["quantidade"], 2)
        ):
            resto = [campo for campo in anterior if campo != "quantidade"]
            if all(novo[campo] == anterior[campo] for campo in resto):
                continue
        alterados.append(novo)
    if not alterados:
        return 0
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                UPDATE painel_pedido_reposicao
                SET descricao = :descricao, codigo = :codigo, quantidade = :quantidade,
                    observacao = :observacao, loja = :loja, situacao = :situacao
                WHERE linha = :linha
                """
            ),
            alterados,
        )
    ler_pedidos_reposicao.clear()
    _atualizar_grade_pedidos()
    return len(alterados)


def excluir_item_pedido() -> None:
    click = st.session_state.get("repo_click_excluir")
    linhas = list(st.session_state.get("repo_linhas_excluir") or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if not isinstance(indice, int) or not 0 <= indice < len(linhas):
        return
    with engine().begin() as conn:
        conn.execute(
            text("DELETE FROM painel_pedido_reposicao WHERE linha = :linha"),
            {"linha": int(linhas[indice])},
        )
    ler_pedidos_reposicao.clear()
    _atualizar_grade_pedidos()


def tela_reposicao_estoque(interno: bool = False) -> None:
    st.title("Reposição de peças")
    st.caption("Anote a peça que está acabando. A mais recente fica no topo. Em Pedido, escreva quando já tiver pedido.")
    with st.container(horizontal=True, vertical_alignment="center"):
        if interno:
            if st.button("Voltar", key="voltar_reposicao"):
                st.session_state.ver_pedidos = False
                st.rerun()
        elif st.button("Voltar ao login", key="voltar_reposicao"):
            st.query_params.clear()
            st.rerun()
    with st.expander("Compartilhar o link"):
        botao_copiar_link(url_painel_reposicao(), "painel")
    excluir_item_pedido()
    with st.form("anotar_reposicao", clear_on_submit=True, border=True):
        peca, codigo, qtde = st.columns([3.2, 1.3, 0.7], vertical_alignment="bottom")
        descricao = peca.text_input("Peça", placeholder="Filtro, pastilha, vela...")
        codigo_peca = codigo.text_input("Código", placeholder="Se tiver")
        quantidade = qtde.number_input("Qtde", min_value=1, max_value=999, value=1, step=1)
        nota = st.text_input("Nota", placeholder="Marca, carro ou urgente. Pode deixar em branco.")
        anotar = st.form_submit_button("Anotar", type="primary", width="stretch")
    if anotar:
        lancar_item_pedido("RE", str(codigo_peca or ""), str(descricao or ""), str(nota or ""), float(quantidade))
    aviso = st.session_state.pop("repo_aviso", "")
    if aviso:
        st.warning(aviso)
    lançado = st.session_state.pop("repo_ok", "")
    if lançado:
        st.success(lançado)
    try:
        garantir_pedido_reposicao()
        frame = ler_pedidos_reposicao()
    except Exception:
        st.info("A lista de reposição ainda não está disponível neste painel.", title="Reposição")
        return
    if frame.empty:
        st.info("Nenhuma peça anotada ainda. Digite a peça em cima e clique em Anotar.", title="Lista vazia")
        return
    pedido_feito = frame["situacao"].fillna("").map(lambda valor: bool(str(valor).strip()))
    falta = int((~pedido_feito).sum())
    st.subheader(f"Para pedir ({inteiro(falta)})")
    with st.form("busca_reposicao", border=True):
        busca, mostrar = st.columns([2.2, 1.6], vertical_alignment="bottom")
        busca.text_input(
            "Pesquisar",
            placeholder="Peça, código, nota ou onde pedir",
            key="busca_pedido_reposicao",
        )
        filtro = mostrar.segmented_control(
            "Mostrar",
            ["Ainda pedir", "Todas", "Já pedidas"],
            default="Ainda pedir",
            key="repo_filtro",
            width="stretch",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_pedido_reposicao") or "").strip()
    if filtro not in {"Ainda pedir", "Todas", "Já pedidas"}:
        filtro = "Ainda pedir"
    visivel = frame
    if termo:
        alvo = termo.casefold()
        mascara = False
        for coluna in ("codigo", "descricao", "observacao", "loja", "situacao"):
            mascara = mascara | visivel[coluna].fillna("").map(lambda valor: alvo in str(valor).casefold())
        visivel = visivel[mascara]
    if filtro == "Ainda pedir":
        visivel = visivel[visivel["situacao"].fillna("").map(lambda valor: not str(valor).strip())]
    elif filtro == "Já pedidas":
        visivel = visivel[visivel["situacao"].fillna("").map(lambda valor: bool(str(valor).strip()))]
    if visivel.empty:
        st.info("Nada nesta lista.")
        return
    st.caption(f"{inteiro(len(visivel))} nesta lista. A alteração de quantidade, nota, onde pedir ou pedido é gravada ao sair do campo.")
    st.session_state.repo_linhas_excluir = [int(valor) for valor in visivel["linha"].tolist()]
    base = visivel.reset_index(drop=True)
    grade = pd.DataFrame(
        {
            "Excluir": "Excluir",
            "Peça": base["descricao"].map(lambda valor: _texto_planilha(valor) or ""),
            "Código": base["codigo"].map(lambda valor: _texto_planilha(valor) or ""),
            "Qtde": base["quantidade"],
            "Nota": base["observacao"].map(lambda valor: _texto_planilha(valor) or ""),
            "Onde pedir": base["loja"].map(lambda valor: _texto_planilha(valor) or ""),
            "Pedido": base["situacao"].map(lambda valor: _texto_planilha(valor) or ""),
        }
    )
    editado = st.data_editor(
        grade,
        width="stretch",
        hide_index=True,
        height=480,
        num_rows="fixed",
        column_config={
            "Excluir": st.column_config.ButtonColumn(
                "Excluir",
                width=72,
                pinned=True,
                help="Tira esta peça da lista",
                on_click=excluir_item_pedido,
                key="repo_click_excluir",
            ),
            "Peça": st.column_config.TextColumn("Peça", width="large"),
            "Código": st.column_config.TextColumn("Código", width="small"),
            "Qtde": st.column_config.NumberColumn("Qtde", format="%.0f", min_value=0, width="small"),
            "Nota": st.column_config.TextColumn("Nota", width="medium"),
            "Onde pedir": st.column_config.TextColumn("Onde pedir", width="medium", help="Fornecedor ou loja, se já souber"),
            "Pedido": st.column_config.TextColumn("Pedido", width="small", help="Em branco enquanto ainda precisa pedir"),
        },
        key=(
            "editor_pedido_reposicao_"
            f"{int(st.session_state.get('repo_grade_versao') or 0)}_{filtro}_"
            f"{hashlib.md5(','.join(str(int(valor)) for valor in base['linha']).encode()).hexdigest()[:12]}"
        ),
        alt="Peças anotadas para reposição",
    )
    if gravar_anotacoes_reposicao(editado, base):
        st.rerun()


def tela_acesso() -> None:
    if st.session_state.pop("encerrar_cookie", False):
        _definir_cookie_sessao(None)
    estilo_login()
    _, centro, _ = st.columns([1, 1.2, 1])
    with centro:
        with st.container(horizontal_alignment="center", key="logo_acesso"):
            mostrar_logo(220)
        st.title(TITULO)
        if contar_usuarios() == 0:
            st.subheader("Criar o administrador")
            st.caption("Esta conta cadastra as outras pessoas do painel.")
            with st.form("primeiro_admin"):
                nome = st.text_input("Nome")
                login = st.text_input("Login")
                senha = st.text_input("Senha", type="password")
                confirma = st.text_input("Confirmar senha", type="password")
                criar = st.form_submit_button("Criar administrador", type="primary", width="stretch")
            if criar:
                if senha != confirma:
                    st.error("As senhas não são iguais.")
                    return
                erro = criar_usuario(nome, login, senha, True, exigir_troca=False)
                if erro:
                    st.error(erro)
                    return
                usuario, erro_login = autenticar(login, senha)
                if usuario is None:
                    st.error(erro_login or "Não foi possível entrar com a conta criada.")
                    return
                registrar_log(
                    "Cadastro de usuário",
                    "Criou a primeira conta de administrador.",
                    usuario=usuario,
                )
                registrar_log("Acesso", f"Entrou no painel {texto_link_acesso()}.", usuario=usuario)
                st.session_state.usuario = usuario
                abrir_sessao_duravel(usuario)
                st.rerun()
            return
        st.subheader("Entrar")
        with st.form("login"):
            login = st.text_input("Login")
            senha = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar", type="primary", width="stretch")
        if entrar:
            usuario, erro = autenticar(login, senha)
            if erro or usuario is None:
                motivo = erro or "Login ou senha incorretos."
                registrar_log(
                    "Acesso",
                    f"Tentativa de acesso recusada {texto_link_acesso()}: {motivo}",
                    login_informado=login.strip(),
                )
                st.error(motivo)
                return
            registrar_log("Acesso", f"Entrou no painel {texto_link_acesso()}.", usuario=usuario)
            st.session_state.usuario = usuario
            abrir_sessao_duravel(usuario)
            st.rerun()


def tela_trocar_senha() -> None:
    estilo_login()
    usuario = st.session_state.usuario
    _, centro, _ = st.columns([1, 1.2, 1])
    with centro:
        with st.container(horizontal_alignment="center", key="logo_troca"):
            mostrar_logo(220)
        st.title(TITULO)
        st.subheader("Troque sua senha")
        st.caption("A senha recebida serve só para entrar a primeira vez.")
        with st.form("troca_obrigatoria"):
            atual = st.text_input("Senha atual", type="password")
            nova = st.text_input("Nova senha", type="password")
            confirma = st.text_input("Confirmar nova senha", type="password")
            salvar = st.form_submit_button("Salvar nova senha", type="primary", width="stretch")
        if st.button("Sair", key="sair_troca", width="stretch"):
            encerrar_sessao()
        if not salvar:
            return
        if not senha_confere_id(int(usuario["id"]), atual):
            st.error("A senha atual está incorreta.")
            return
        if nova != confirma:
            st.error("As senhas novas não são iguais.")
            return
        if nova == atual:
            st.error("Escolha uma senha diferente da que você recebeu.")
            return
        erro = definir_senha(int(usuario["id"]), nova, exigir_troca=False)
        if erro:
            st.error(erro)
            return
        registrar_log(
            "Senha",
            "Trocou a senha temporária do primeiro acesso.",
            usuario=usuario,
        )
        st.session_state.usuario = usuario_sessao(int(usuario["id"]))
        st.rerun()


def aba_usuarios() -> None:
    if not st.session_state.usuario["administrador"]:
        st.session_state.aba = ABA_GERAL
        st.rerun()
    st.subheader("Usuários")
    with st.container(border=True):
        st.markdown("Novo usuário")
        st.caption("A senha cadastrada vale só para o primeiro acesso. A pessoa terá que trocá-la ao entrar.")
        with st.form("novo_usuario", clear_on_submit=True):
            nome = st.text_input("Nome", key="novo_nome")
            login = st.text_input("Login", key="novo_login")
            senha = st.text_input("Senha", type="password", key="novo_senha")
            administrador = st.checkbox("Administrador", key="novo_admin")
            cadastrar = st.form_submit_button("Cadastrar", type="primary")
        if cadastrar:
            erro = criar_usuario(nome, login, senha, administrador)
            if erro:
                st.error(erro)
            else:
                papel = "administrador" if administrador else "usuário"
                registrar_log(
                    "Cadastro de usuário",
                    f"Cadastrou {nome.strip()} (login {login.strip()}) como {papel}.",
                )
                st.success(f"{nome.strip()} foi cadastrado.")
    lista = listar_usuarios()
    visivel = lista.drop(columns=["id"]).rename(
        columns={
            "nome": "Nome",
            "login": "Login",
            "administrador": "Administrador",
            "ativo": "Ativo",
            "trocar_senha": "Troca pendente",
        }
    )
    mostrar_planilha(visivel, hide_index=True, width="stretch", alt="Usuários cadastrados no painel")
    escolhido = st.selectbox(
        "Alterar usuário",
        lista["id"].tolist(),
        format_func=lambda usuario_id: lista.loc[lista["id"] == usuario_id, "nome"].iloc[0]
        + " ("
        + lista.loc[lista["id"] == usuario_id, "login"].iloc[0]
        + ")",
    )
    linha = lista.loc[lista["id"] == escolhido].iloc[0]
    eu = int(st.session_state.usuario["id"])
    if int(linha["id"]) == eu:
        st.caption("Esta é a sua conta.")
    else:
        rotulo = "Desativar" if bool(linha["ativo"]) else "Reativar"
        if st.button(rotulo, key="alternar_usuario"):
            erro = definir_ativo(int(linha["id"]), not bool(linha["ativo"]))
            if erro:
                st.error(erro)
            else:
                verbo = "Reativou" if not bool(linha["ativo"]) else "Desativou"
                registrar_log(
                    "Usuário",
                    f"{verbo} {linha['nome']} (login {linha['login']}).",
                )
                st.rerun()
    with st.form(f"trocar_senha_{int(linha['id'])}"):
        st.caption("Se a pessoa esqueceu a senha, defina outra. No próximo acesso ela terá que trocá-la.")
        nova = st.text_input("Nova senha", type="password")
        salvar = st.form_submit_button("Redefinir senha")
    if salvar:
        propria = int(linha["id"]) == eu
        erro = definir_senha(int(linha["id"]), nova, exigir_troca=not propria)
        if erro:
            st.error(erro)
        elif propria:
            registrar_log("Senha", "Trocou a própria senha.")
            st.session_state.usuario = usuario_sessao(eu)
            st.success("Senha atualizada.")
        else:
            registrar_log(
                "Senha",
                f"Redefiniu a senha de {linha['nome']} (login {linha['login']}). "
                "A troca ficou pendente para o próximo acesso.",
            )
            st.success("Senha redefinida. No próximo acesso a pessoa precisará trocá-la.")


def aba_log() -> None:
    if not st.session_state.usuario["administrador"]:
        st.session_state.aba = ABA_GERAL
        st.rerun()
    st.subheader("Log")
    mostrar_presenca()
    st.caption(
        "Acessos e alterações do painel, do mais recente para o mais antigo. "
        "O registro começa a partir de agora."
    )
    registros = listar_log()
    if registros.empty:
        st.info("Nenhum acesso ou alteração registrado ainda.")
        return
    acoes = sorted(registros["acao"].dropna().unique().tolist())
    with st.form("busca_log_form", border=True):
        busca, filtro = st.columns([2, 1])
        busca.text_input(
            "Pesquisar",
            placeholder="Usuário, login ou alteração",
            key="busca_log",
        )
        filtro.multiselect("Ação", acoes, key="acao_log")
        st.form_submit_button("Buscar", type="primary")
    texto = str(st.session_state.get("busca_log") or "")
    escolhidas = list(st.session_state.get("acao_log") or [])
    visivel = registros
    if escolhidas:
        visivel = visivel[visivel["acao"].isin(escolhidas)]
    termo = texto.strip()
    if termo:
        mascara = pd.Series(False, index=visivel.index)
        for coluna in ("usuario", "login", "acao", "modulo", "origem", "detalhe"):
            mascara = mascara | contem_termo(visivel[coluna], termo)
        visivel = visivel[mascara]
    if visivel.empty:
        st.info("Nenhum registro com esse filtro.")
        return
    st.caption(f"{inteiro(len(visivel))} registro(s).")
    tabela = visivel.rename(
        columns={
            "quando": "Quando",
            "usuario": "Usuário",
            "login": "Login",
            "acao": "Ação",
            "modulo": "Módulo",
            "origem": "Origem",
            "detalhe": "Detalhe",
        }
    )
    mostrar_planilha(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "Quando": st.column_config.DatetimeColumn("Quando", format="DD/MM/YYYY HH:mm"),
            "Detalhe": st.column_config.TextColumn("Detalhe", width=220),
        },
        alt="Acessos e alterações do painel",
    )
    st.divider()
    alteracoes = listar_alteracoes()
    st.subheader("Histórico de alterações")
    st.caption("Antes e depois de cada campo gravado, para conferir um erro. O registro começa a partir de agora.")
    if alteracoes.empty:
        st.info("Nenhuma alteração de campo gravada ainda.")
    else:
        with st.form("busca_alteracao_form", border=True):
            st.text_input(
                "Pesquisar alteração",
                placeholder="Usuário, registro, campo ou valor",
                key="busca_alteracao",
            )
            st.form_submit_button("Buscar", type="primary")
        termo_alt = str(st.session_state.get("busca_alteracao") or "")
        grade = alteracoes.copy()
        if termo_alt.strip():
            mascara = pd.Series(False, index=grade.index)
            for coluna in ("usuario", "login", "escopo", "registro", "campo", "anterior", "novo"):
                mascara = mascara | contem_termo(grade[coluna].astype(str), termo_alt)
            grade = grade.loc[mascara]
        if grade.empty:
            st.info("Nenhuma alteração com esse filtro.")
        else:
            grade["escopo"] = grade["escopo"].map(lambda valor: ROTULO_ESCOPO.get(str(valor), str(valor)))
            grade["campo"] = grade["campo"].map(lambda valor: ROTULO_CAMPO_HIST.get(str(valor), str(valor)))
            grade = grade.rename(
                columns={
                    "quando": "Quando",
                    "usuario": "Usuário",
                    "login": "Login",
                    "escopo": "Onde",
                    "registro": "Registro",
                    "campo": "Campo",
                    "anterior": "Antes",
                    "novo": "Depois",
                }
            )
            st.caption(f"{inteiro(len(grade))} alteração(ões).")
            mostrar_planilha(
                grade,
                hide_index=True,
                width="stretch",
                height=480,
                column_config={
                    "Quando": st.column_config.DatetimeColumn("Quando", format="DD/MM/YYYY HH:mm"),
                    "Antes": st.column_config.TextColumn("Antes", width="medium"),
                    "Depois": st.column_config.TextColumn("Depois", width="medium"),
                },
                alt="Histórico de alterações do administrador",
            )


def esconder_gerenciar() -> None:
    st.html(
        """
        <style>
        [data-testid="stToolbar"],
        [data-testid="stAppDeployButton"],
        [data-testid="stMainMenu"] { display: none !important; }
        </style>
        <script>
        (function () {
          if (window.__esconderGerenciar) window.__esconderGerenciar.disconnect();
          const texto = /^\\s*[<‹]?\\s*(gerenciar aplicativo|manage app)\\s*$/i;
          function documentos() {
            const lista = [document];
            try {
              if (window.parent && window.parent.document && window.parent.document !== document) {
                lista.push(window.parent.document);
              }
            } catch (erro) {}
            return lista;
          }
          function esconder() {
            documentos().forEach((doc) => {
              doc.querySelectorAll("button, a, div, span").forEach((el) => {
                const conteudo = (el.innerText || "").trim();
                if (!texto.test(conteudo)) return;
                const alvo = el.closest("button, a") || el;
                alvo.style.setProperty("display", "none", "important");
                if (alvo.parentElement && (alvo.parentElement.innerText || "").trim().length < 40) {
                  alvo.parentElement.style.setProperty("display", "none", "important");
                }
              });
            });
          }
          esconder();
          setTimeout(esconder, 400);
          setTimeout(esconder, 1500);
          window.__esconderGerenciar = new MutationObserver(esconder);
          window.__esconderGerenciar.observe(document.body, {childList: true, subtree: true, characterData: true});
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


def tela_modulos() -> None:
    st.html(
        """
        <style>
        .st-key-capa_loja h1 {
          text-align: center;
          color: #0c6b4d;
          font-weight: 700;
        }
        .st-key-menu_modulos,
        .st-key-menu_modulos [data-testid="stHorizontalBlock"] {
          width: 100%;
          justify-content: center !important;
        }
        .st-key-menu_modulos button {
          background-color: #0c6b4d !important;
          color: #f4fbf7 !important;
          border: 1px solid #084a36 !important;
          border-radius: 999px !important;
          box-shadow: 0 8px 18px rgba(12, 107, 77, 0.34) !important;
          font-weight: 700 !important;
          min-width: 16rem;
          height: auto !important;
          line-height: 1.25;
          text-align: center !important;
          padding: 0.75rem 1.4rem !important;
        }
        .st-key-menu_modulos button p {
          width: 100%;
          margin: 0;
          text-align: center !important;
        }
        .st-key-menu_modulos button:hover {
          background-color: #14845f !important;
        }
        </style>
        <script>
        (function () {
          const raiz = document.documentElement;
          raiz.lang = "pt-BR";
          raiz.setAttribute("translate", "no");
          const travar = () => {
            document.querySelectorAll("button, h1, p, label").forEach((el) => {
              el.setAttribute("translate", "no");
            });
          };
          travar();
          if (window.__travarTexto) window.__travarTexto.disconnect();
          window.__travarTexto = new MutationObserver(travar);
          window.__travarTexto.observe(document.body, {childList: true, subtree: true});
        })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )
    with st.container(key="capa_loja", horizontal_alignment="center"):
        mostrar_logo(200)
        st.title(TITULO)
    with st.container(
        key="menu_modulos",
        horizontal=True,
        horizontal_alignment="center",
        gap="medium",
    ):
        if st.button(f"{MODULO_OS}  \nSERVIÇOS", key="mod_os", type="primary", wrap=True):
            st.session_state.modulo = "os"
            registrar_log("Acesso", f"Acessou o módulo {MODULO_OS}.")
            st.rerun()
        if st.button(f"{MODULO_PV}  \nPEÇAS", key="mod_pv", type="primary", wrap=True):
            st.session_state.modulo = "pv"
            registrar_log("Acesso", f"Acessou o módulo {MODULO_PV}.", modulo=MODULO_PV)
            st.rerun()
        if st.button("Sair", key="sair_modulos"):
            encerrar_sessao()
    publicar_pagina()


PASTA_PLANILHAS_NEXT = Path(
    r"C:\Users\apema\OneDrive\Aliança\Documentos\OFICINA INTEGRADA\NEXT - planilhas"
)
_XML_PLANILHA = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _celula_planilha(referencia: str) -> tuple[int, int]:
    coluna = ""
    linha = ""
    for caractere in referencia:
        if caractere.isalpha():
            coluna += caractere
        else:
            linha += caractere
    numero = 0
    for caractere in coluna:
        numero = numero * 26 + ord(caractere.upper()) - 64
    return numero, int(linha or 0)


def ler_primeira_aba(conteudo: bytes) -> list[list[str]]:
    import xml.etree.ElementTree as ET
    from io import BytesIO
    from zipfile import ZipFile

    with ZipFile(BytesIO(conteudo)) as arquivo:
        compartilhadas: list[str] = []
        if "xl/sharedStrings.xml" in arquivo.namelist():
            raiz = ET.fromstring(arquivo.read("xl/sharedStrings.xml"))
            for item in raiz.findall(f"{_XML_PLANILHA}si"):
                compartilhadas.append(
                    "".join(texto.text or "" for texto in item.iter(f"{_XML_PLANILHA}t"))
                )
        relacoes = ET.fromstring(arquivo.read("xl/_rels/workbook.xml.rels"))
        destino = {
            relacao.attrib["Id"]: relacao.attrib["Target"]
            for relacao in relacoes
        }
        livro = ET.fromstring(arquivo.read("xl/workbook.xml"))
        folha = livro.find(f"{_XML_PLANILHA}sheets/{_XML_PLANILHA}sheet")
        if folha is None:
            return []
        alvo = destino[folha.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]]
        if not alvo.startswith("xl/"):
            alvo = "xl/" + alvo.lstrip("/")
        raiz = ET.fromstring(arquivo.read(alvo))
    grade: dict[int, dict[int, str]] = {}
    for celula in raiz.iter(f"{_XML_PLANILHA}c"):
        coluna, linha = _celula_planilha(celula.attrib.get("r", ""))
        if linha <= 0:
            continue
        tipo = celula.attrib.get("t")
        valor = celula.find(f"{_XML_PLANILHA}v")
        if tipo == "s" and valor is not None and valor.text:
            texto = compartilhadas[int(valor.text)]
        elif tipo == "inlineStr":
            texto = "".join(item.text or "" for item in celula.iter(f"{_XML_PLANILHA}t"))
        else:
            texto = valor.text if valor is not None and valor.text else ""
        grade.setdefault(linha, {})[coluna] = texto
    linhas: list[list[str]] = []
    for indice in range(1, max(grade, default=0) + 1):
        colunas = grade.get(indice, {})
        if not colunas:
            linhas.append([])
            continue
        ultima = max(colunas)
        linhas.append([colunas.get(numero, "") for numero in range(1, ultima + 1)])
    return linhas


def _numero_planilha(valor: str) -> float:
    texto = (valor or "").strip()
    if not texto:
        return 0.0
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return round(float(texto), 2)


def _data_planilha(valor: str) -> date | None:
    texto = (valor or "").strip()
    if not texto:
        return None
    try:
        serial = float(texto)
    except ValueError:
        return data_iso(texto)
    if serial < 20000 or serial > 80000:
        return None
    return date(1899, 12, 30) + timedelta(days=int(serial))


def tipo_planilha_next(linhas: list[list[str]], nome_arquivo: str = "") -> str | None:
    texto = " ".join(" ".join(linha) for linha in linhas[:8]).casefold()
    arquivo = nome_arquivo.casefold()
    if "contas a pagar" in texto or "pagar" in arquivo:
        return "pagar"
    if "contas a receber" in texto or "receber" in arquivo:
        return "receber"
    return None


def lancamentos_da_planilha(linhas: list[list[str]]) -> list[dict]:
    cabecalho = -1
    for indice, linha in enumerate(linhas):
        if linha and linha[0].strip().casefold() == "código":
            cabecalho = indice
            break
    if cabecalho < 0:
        return []
    registros: list[dict] = []
    for linha in linhas[cabecalho + 1 :]:
        if not linha or not linha[0].strip():
            continue
        while len(linha) < 8:
            linha.append("")
        codigo = linha[0].strip()
        if not codigo.isdigit():
            continue
        registros.append(
            {
                "codigo": codigo,
                "duplicata": linha[1].strip() or None,
                "vencimento": _data_planilha(linha[2]),
                "nome": linha[3].strip() or None,
                "historico": linha[4].strip() or None,
                "data_pagamento": _data_planilha(linha[5]),
                "valor_baixa": _numero_planilha(linha[6]),
                "valor_liquido": _numero_planilha(linha[7]),
            }
        )
    return registros


def garantir_next() -> None:
    if st.session_state.get("next_schema_ok"):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_lancamento (
                    id bigserial PRIMARY KEY,
                    tipo text NOT NULL,
                    codigo text,
                    duplicata text,
                    vencimento date,
                    nome text,
                    historico text,
                    data_pagamento date,
                    valor_baixa double precision,
                    valor_liquido double precision,
                    origem_arquivo text,
                    importado_em timestamptz NOT NULL DEFAULT now(),
                    quitado text NOT NULL DEFAULT 'Nao',
                    valor_pago double precision NOT NULL DEFAULT 0,
                    obs_conta text,
                    juros double precision,
                    multa double precision
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE INDEX IF NOT EXISTS next_lancamento_tipo_vencimento
                ON next_lancamento (tipo, vencimento)
                """
            )
        )
        for coluna, tipo_coluna in (
            ("quitado", "text NOT NULL DEFAULT 'Nao'"),
            ("valor_pago", "double precision NOT NULL DEFAULT 0"),
            ("obs_conta", "text"),
            ("juros", "double precision"),
            ("multa", "double precision"),
            ("baixa_painel", "boolean NOT NULL DEFAULT false"),
        ):
            conn.execute(
                text(f"ALTER TABLE next_lancamento ADD COLUMN IF NOT EXISTS {coluna} {tipo_coluna}")
            )
    st.session_state.next_schema_ok = True


def gravar_lancamentos_next(tipo: str, registros: list[dict], origem: str) -> int:
    raise RuntimeError(
        "A importação antiga apaga e regrava as contas. O cruzamento do Next preserva as baixas do painel."
    )
    garantir_next()
    with engine().begin() as conn:
        anteriores = conn.execute(
            text(
                """
                SELECT codigo, duplicata, vencimento, quitado, valor_pago,
                       data_pagamento, obs_conta, juros, multa
                FROM next_lancamento
                WHERE tipo = :tipo
                """
            ),
            {"tipo": tipo},
        ).mappings().all()
        guardados = []
        for antigo in anteriores:
            pago = float(antigo["valor_pago"] or 0)
            quitado = str(antigo["quitado"] or "").strip().casefold()
            observacao = str(antigo["obs_conta"] or "").strip()
            if quitado == "sim" or pago > 0 or observacao or antigo["juros"] or antigo["multa"]:
                guardados.append(dict(antigo))
        conn.execute(text("DELETE FROM next_lancamento WHERE tipo = :tipo"), {"tipo": tipo})
        if registros:
            conn.execute(
                text(
                    """
                    INSERT INTO next_lancamento (
                        tipo, codigo, duplicata, vencimento, nome, historico,
                        data_pagamento, valor_baixa, valor_liquido, origem_arquivo
                    ) VALUES (
                        :tipo, :codigo, :duplicata, :vencimento, :nome, :historico,
                        :data_pagamento, :valor_baixa, :valor_liquido, :origem
                    )
                    """
                ),
                [{**registro, "tipo": tipo, "origem": origem} for registro in registros],
            )
        for antigo in guardados:
            conn.execute(
                text(
                    """
                    UPDATE next_lancamento
                    SET quitado = :quitado,
                        valor_pago = :valor_pago,
                        data_pagamento = :data_pagamento,
                        obs_conta = :obs_conta,
                        juros = :juros,
                        multa = :multa
                    WHERE tipo = :tipo
                      AND codigo = :codigo
                      AND COALESCE(duplicata, '') = COALESCE(:duplicata, '')
                      AND vencimento IS NOT DISTINCT FROM :vencimento
                    """
                ),
                {**antigo, "tipo": tipo},
            )
        registrar_log(
            "Importação",
            f"Subiu {len(registros)} lançamentos de contas a {tipo} a partir de {origem}.",
            modulo=MODULO_PV,
            conn=conn,
        )
    st.cache_data.clear()
    return len(registros)


def importar_arquivo_next(conteudo: bytes, nome: str) -> tuple[str, int]:
    linhas = ler_primeira_aba(conteudo)
    tipo = tipo_planilha_next(linhas, nome)
    if tipo is None:
        raise ValueError("A planilha precisa ser de contas a pagar ou de contas a receber.")
    registros = lancamentos_da_planilha(linhas)
    if not registros:
        raise ValueError("Nenhum lançamento encontrado nessa planilha.")
    return tipo, gravar_lancamentos_next(tipo, registros, nome)


def arquivos_pasta_next() -> list[tuple[str, Path]]:
    if not PASTA_PLANILHAS_NEXT.is_dir():
        return []
    encontrados: list[tuple[str, Path]] = []
    for arquivo in sorted(PASTA_PLANILHAS_NEXT.glob("*.xlsx")):
        tipo = tipo_planilha_next([], arquivo.name)
        if tipo:
            encontrados.append((tipo, arquivo))
    return encontrados


def subir_pasta_next() -> list[str]:
    avisos: list[str] = []
    for tipo, arquivo in arquivos_pasta_next():
        quantidade = importar_arquivo_next(arquivo.read_bytes(), arquivo.name)[1]
        nome = "Contas a pagar" if tipo == "pagar" else "Contas a receber"
        avisos.append(f"{nome}: {inteiro(quantidade)} lançamentos de {arquivo.name}.")
    return avisos


def lancamentos_next(tipo: str) -> pd.DataFrame:
    garantir_next()
    return query(
        """
        SELECT codigo, duplicata, vencimento, nome, historico,
               data_pagamento, valor_baixa, valor_liquido, importado_em
        FROM next_lancamento
        WHERE tipo = ?
        ORDER BY CASE WHEN vencimento IS NULL THEN 1 ELSE 0 END, vencimento, codigo
        """,
        (tipo,),
    )


def destacar_obs() -> None:
    st.html(
        """
        <style>
        [class*="st-key-"][class*="_obs"] textarea,
        [class*="st-key-obs_"] textarea,
        [class*="st-key-leitura_"] textarea {
          font-weight: 700 !important;
          font-size: 17px !important;
          line-height: 1.45 !important;
          color: #083526 !important;
          -webkit-text-fill-color: #083526 !important;
          opacity: 1 !important;
        }
        [class*="st-key-cruzbtn_"][class*="_aberto"] button,
        [class*="st-key-cruzbtn_"][class*="_aberto"] button p,
        [class*="st-key-cruzbtn_"][class*="_aberto"] button span {
          background-color: #9f1239 !important;
          border-color: #9f1239 !important;
          color: #ffffff !important;
        }
        [class*="st-key-cruzbtn_"][class*="_aberto"] button:hover,
        [class*="st-key-cruzbtn_"][class*="_aberto"] button:hover p,
        [class*="st-key-cruzbtn_"][class*="_aberto"] button:hover span {
          background-color: #881337 !important;
          border-color: #881337 !important;
          color: #ffffff !important;
        }
        </style>
        """
    )


def cabecalho_modulo() -> None:
    destacar_obs()
    logo, titulo, sair = st.columns([1, 4, 1], vertical_alignment="center")
    with logo:
        mostrar_logo(92)
    with titulo:
        st.title(TITULO)
    with sair:
        if st.button("Menu", width="stretch", key="voltar_menu"):
            st.session_state.modulo = None
            st.rerun()
        if st.button("Sair", width="stretch", key="sair_topo"):
            encerrar_sessao()


def lateral_modulo(usuario: dict, texto: str, legenda: str | None = None) -> None:
    with st.sidebar:
        mostrar_logo(150)
        st.header(TITULO)
        st.write(usuario["nome"])
        if usuario["administrador"]:
            st.caption("Administrador")
        st.write(texto)
        if st.button("Sair", width="stretch", key="sair_menu"):
            encerrar_sessao()
        if st.button("Atualizar dados", width="stretch", key="atualizar_dados"):
            st.cache_data.clear()
            st.rerun()
        if legenda:
            st.caption(legenda)


_PEDIDO_NO_HISTORICO = (
    "ltrim(substring(COALESCE(next_lancamento.historico, '') "
    "from '[Pp][Ee][Dd][Ii][Dd][Oo][^0-9]*([0-9]+)'), '0')"
)


def _acumular_pedidos(destino: list[str], frame: pd.DataFrame) -> None:
    if frame is None or frame.empty:
        return
    for valor in frame.iloc[:, 0].tolist():
        texto = str(valor or "").strip()
        if texto and texto not in destino and len(destino) < 400:
            destino.append(texto)


def pedidos_do_termo(termo: str) -> list[str]:
    pedidos: list[str] = []
    for item in termos_busca(termo):
        if item.isdigit():
            numero = str(int(item))
            _acumular_pedidos(
                pedidos,
                query(
                    """
                    SELECT DISTINCT ltrim(trim(codvenda), '0')
                    FROM next_pedido_detalhe
                    WHERE ltrim(trim(codvenda), '0') = ?
                       OR ltrim(trim(COALESCE(codorcamento, '')), '0') = ?
                       OR ltrim(trim(COALESCE(codos, '')), '0') = ?
                       OR ltrim(trim(COALESCE(os_oficina, '')), '0') = ?
                    """,
                    (numero, numero, numero, numero),
                ),
            )
        if item.isdigit() and len(item) < 4:
            continue
        marca = like(item)
        params_obs = [marca, marca]
        filtro_obs = comparar_busca("observacoes") + " OR " + comparar_busca("nota_fiscal")
        compacto = _compacto_busca(item)
        if len(compacto) >= 3:
            filtro_obs += " OR " + comparar_compacto("observacoes")
            params_obs.append(like(compacto))
        _acumular_pedidos(
            pedidos,
            query(
                "SELECT DISTINCT ltrim(trim(codvenda), '0') FROM next_pedido_detalhe WHERE " + filtro_obs,
                tuple(params_obs),
            ),
        )
        campos_os = (
            "o.veiculo",
            "o.chassi",
            "o.observacoes",
            "o.problema",
            "o.entrada",
            "o.funcionario",
            "o.cliente",
        )
        condicoes_os = [comparar_busca(campo) for campo in campos_os]
        marcas_os = [marca] * len(campos_os)
        if _parece_placa(item):
            condicoes_os.append(comparar_compacto("o.veiculo"))
            marcas_os.append(like(_compacto_busca(item)))
        _acumular_pedidos(
            pedidos,
            query(
                """
                SELECT DISTINCT ltrim(trim(d.codvenda), '0')
                FROM next_pedido_detalhe d
                JOIN next_os o ON ltrim(trim(o.codigo), '0') = ltrim(trim(d.codos), '0')
                WHERE """
                + " OR ".join(condicoes_os),
                tuple(marcas_os),
            ),
        )
        campos_oficina = (
            "f.placa",
            "f.placa_veiculo",
            "f.obs",
            "f.nome_cliente",
            "f.mecanico",
            "f.descricao",
        )
        condicoes_oficina = [comparar_busca(campo) for campo in campos_oficina]
        marcas_oficina = [marca] * len(campos_oficina)
        if _parece_placa(item):
            condicoes_oficina.append(comparar_compacto("f.placa"))
            condicoes_oficina.append(comparar_compacto("f.placa_veiculo"))
            marcas_oficina.extend((like(_compacto_busca(item)), like(_compacto_busca(item))))
        _acumular_pedidos(
            pedidos,
            query(
                """
                SELECT DISTINCT ltrim(trim(d.codvenda), '0')
                FROM next_pedido_detalhe d
                JOIN oficina_os f ON ltrim(CAST(f.id_os AS TEXT), '0') = ltrim(trim(d.os_oficina), '0')
                WHERE """
                + " OR ".join(condicoes_oficina),
                tuple(marcas_oficina),
            ),
        )
    return pedidos


def clausula_documento_financeiro(termo: str, params: list) -> str:
    if re.search(r"\d[,.]\d", sem_acento(termo)):
        valor_decimal = _valor_busca(termo)
        if valor_decimal is not None:
            partes = [comparar_busca(campo) for campo in ("codigo", "duplicata", "nome", "historico", "obs_conta")]
            params.extend(like(termo.strip()) for _ in partes)
            partes.append("ABS(COALESCE(valor_liquido, 0) - ?) < 0.005")
            params.append(valor_decimal)
            return "(" + " OR ".join(partes) + ")"
    termos = termos_busca(termo)
    if not termos:
        return ""
    pedidos = pedidos_do_termo(termo)
    partes = []
    for item in termos:
        for campo in ("codigo", "duplicata", "nome", "historico", "obs_conta"):
            partes.append(comparar_busca(campo))
            params.append(like(item))
        if _parece_placa(item):
            for campo in ("nome", "historico", "obs_conta"):
                partes.append(comparar_compacto(campo))
                params.append(like(_compacto_busca(item)))
        numero_item = item
        parcela = re.fullmatch(r"(\d+)/(\d{1,2})", item)
        if parcela:
            numero_item = parcela.group(1)
        if numero_item.isdigit():
            numero = str(int(numero_item))
            partes.append(f"{_PEDIDO_NO_HISTORICO} = ?")
            params.append(numero)
            partes.append("ltrim(COALESCE(codigo, ''), '0') = ?")
            params.append(numero)
            partes.append("ltrim(split_part(COALESCE(duplicata, ''), '/', 1), '0') = ?")
            params.append(numero)
            anexar_busca_nota(partes, params, numero, _sql_notas_lancamento())
        valor = _valor_busca(item)
        if valor is not None and item.isdigit():
            partes.append("COALESCE(valor_liquido, 0) >= ? AND COALESCE(valor_liquido, 0) < ?")
            params.extend((valor, valor + 1))
        elif valor is not None:
            partes.append("ABS(COALESCE(valor_liquido, 0) - ?) < 0.005")
            params.append(valor)
    if pedidos:
        partes.append(f"{_PEDIDO_NO_HISTORICO} IN ({', '.join('?' for _ in pedidos)})")
        params.extend(pedidos)
    return "(" + " OR ".join(partes) + ")"


def clausula_pesquisa_next(termo: str, params: list) -> str:
    bloco = clausula_documento_financeiro(termo, params)
    if not bloco:
        return ""
    return " AND " + bloco


def limpar_pesquisa_next(tipo: str) -> None:
    st.session_state[f"next_termo_{tipo}"] = ""
    st.session_state[f"next_termo_campo_{tipo}"] = ""


def pesquisa_next(tipo: str) -> str:
    with st.form(f"pesquisa_next_{tipo}", border=True):
        campo, acao = st.columns([4, 1], vertical_alignment="bottom")
        termo_digitado = campo.text_input(
            "Pesquisar por pedido, O.S., orçamento, nota fiscal, placa, observação, cliente ou histórico",
            key=f"next_termo_campo_{tipo}",
            placeholder="Pedido, O.S., orçamento, nota fiscal, placa ou cliente",
            persist_state="session",
        )
        pesquisou = acao.form_submit_button("Buscar", type="primary", width="stretch")
    if pesquisou:
        st.session_state[f"next_termo_{tipo}"] = str(termo_digitado or "").strip()
    termo = str(st.session_state.get(f"next_termo_{tipo}", "")).strip()
    if termo:
        st.caption(f"Pesquisa ativa: {termo}")
        st.button(
            "Limpar pesquisa",
            key=f"limpar_pesquisa_next_{tipo}",
            on_click=limpar_pesquisa_next,
            args=(tipo,),
        )
    return termo


def mostrar_lembrete_next(tipo: str | None = None) -> None:
    origem = f"next:{tipo}" if tipo in {"pagar", "receber"} else "next"
    _botao_ultimas_baixas(origem, origem.replace(":", "_"))


def ultimas_baixas_next(tipo: str | None = None) -> pd.DataFrame:
    filtro = ""
    params: list = []
    if tipo in {"pagar", "receber"}:
        filtro = "AND tipo = ?"
        params.append(tipo)
    return query(
        f"""
        SELECT id, tipo, codigo,
               COALESCE(NULLIF(TRIM(historico), ''), NULLIF(TRIM(nome), '')) AS descricao,
               quitado, COALESCE(valor_pago, 0) AS valor_pago,
               data_pagamento AS dt_pagamento
        FROM next_lancamento
        WHERE (
            lower(trim(COALESCE(quitado, ''))) = 'sim'
            OR data_pagamento IS NOT NULL
            OR COALESCE(valor_pago, 0) > 0.004
        )
        {filtro}
        ORDER BY data_pagamento DESC NULLS LAST, id DESC
        LIMIT 20
        """,
        tuple(params),
    )


def _serie_estorno(valor_pago, quitado) -> pd.Series:
    return pd.Series({"valor_pago": valor_pago, "quitado": quitado})


def _linhas_ultimas_oficina(frame: pd.DataFrame) -> None:
    if frame.empty:
        st.info("Nenhuma baixa encontrada.")
        return
    for registro in frame.itertuples(index=False):
        conta_id = int(registro.id)
        numero = numero_os(registro.os)
        with st.container(border=True):
            st.markdown(
                f"**O.S. {numero if numero is not None else '—'}** · "
                f"{texto_limpo(registro.nome) or 'Sem cliente'} · "
                f"{texto_limpo(registro.descricao) or 'Sem descrição'}"
            )
            st.caption(
                f"{data_br(registro.dt_pagamento) or 'sem data'} · {brl(registro.valor_pago)} · "
                f"{'Quitada' if str(registro.quitado or '').strip().casefold() == 'sim' else 'Parcial'}"
            )
            editar, estornar = st.columns(2)
            if editar.button("Editar", type="primary", width="stretch", key=f"ult_edit_of_{conta_id}"):
                st.session_state.ultimas_lista = None
                abrir_baixa(conta_id, True)
                st.rerun()
            with estornar:
                botoes_estorno("oficina", conta_id, _serie_estorno(registro.valor_pago, registro.quitado))


def _linhas_ultimas_next(frame: pd.DataFrame) -> None:
    if frame.empty:
        st.info("Nenhuma baixa encontrada.")
        return
    for registro in frame.itertuples(index=False):
        conta_id = int(registro.id)
        tipo = "A pagar" if str(registro.tipo or "").strip().casefold() == "pagar" else "A receber"
        with st.container(border=True):
            st.markdown(
                f"**{tipo} {texto_limpo(registro.codigo) or '—'}** · "
                f"{texto_limpo(registro.descricao) or 'Sem descrição'}"
            )
            st.caption(
                f"{data_br(registro.dt_pagamento) or 'sem data'} · {brl(registro.valor_pago)} · "
                f"{'Quitada' if str(registro.quitado or '').strip().casefold() == 'sim' else 'Parcial'}"
            )
            editar, estornar = st.columns(2)
            if editar.button("Editar", type="primary", width="stretch", key=f"ult_edit_nx_{conta_id}"):
                st.session_state.ultimas_lista = None
                abrir_baixa_next(conta_id, True)
                st.rerun()
            with estornar:
                botoes_estorno("next", conta_id, _serie_estorno(registro.valor_pago, registro.quitado))


def fechar_ultimas_baixas() -> None:
    st.session_state.ultimas_lista = None


@st.dialog("Últimas baixas", width="large", on_dismiss=fechar_ultimas_baixas)
def dialogo_ultimas_baixas() -> None:
    origem = str(st.session_state.get("ultimas_lista") or "")
    st.caption("As 20 baixas mais recentes. Editar abre a conta. Estornar devolve o valor pago e deixa a conta em aberto.")
    if origem == "oficina":
        _linhas_ultimas_oficina(ultimas_baixas_oficina())
        return
    tipo = origem.split(":", 1)[1] if origem.startswith("next:") else None
    _linhas_ultimas_next(ultimas_baixas_next(tipo))


def dialogos_da_visao_oficina() -> None:
    if mostrar_dialogo_baixa():
        return
    if st.session_state.get("ultimas_lista") == "oficina":
        dialogo_ultimas_baixas()


def _baixa_pela_linha(
    chave_ids: str,
    chave_click: str,
    reabrir: bool,
    ver: bool = False,
    origem: str = "painel",
    grade: str = "",
    coluna: str = "",
) -> None:
    click = st.session_state.get(chave_click)
    ids = list(st.session_state.get(chave_ids) or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int) and 0 <= indice < len(ids):
        if grade:
            st.session_state.nx_celula_vista = (grade, indice, coluna)
        abrir_baixa_next(int(ids[indice]), reabrir, ver, origem)


def click_baixar_vencidas() -> None:
    _baixa_pela_linha(
        "nx_ids_vencidas", "nx_click_baixar_vencidas", False, False, "painel", "nx_ids_vencidas_grade", "Baixar"
    )


def click_baixar_avencer() -> None:
    _baixa_pela_linha(
        "nx_ids_avencer", "nx_click_baixar_avencer", False, False, "painel", "nx_ids_avencer_grade", "Baixar"
    )


def _clique_baixa_next(chave_ids: str, chave_click: str):
    def acao() -> None:
        _baixa_pela_linha(chave_ids, chave_click, False)

    return acao


def click_baixar_notas() -> None:
    _baixa_pela_linha("nx_ids_notas", "nx_click_baixar_notas", False, False, "painel", "nx_grade_notas", "Baixar")
    fechar_notas_cliente()


def click_ver_documento_next() -> None:
    _baixa_pela_linha(
        "nx_ids_recentes", "nx_click_ver", False, True, "recentes", "nx_grade_recentes", "Ver documento"
    )


def click_reabrir_next() -> None:
    _baixa_pela_linha(
        "nx_ids_recentes", "nx_click_reabrir", True, False, "recentes", "nx_grade_recentes", "Reabrir baixa"
    )


def _pedir_exclusao_pagar(chave_ids: str, chave_click: str, origem: str = "painel") -> None:
    if not usuario_admin():
        return
    click = st.session_state.get(chave_click)
    ids = list(st.session_state.get(chave_ids) or [])
    if click is None:
        return
    try:
        indice = click.row
        rotulo = click.label
    except AttributeError:
        indice = click["row"]
        rotulo = click.get("label")
    if str(rotulo or "").strip() != "Excluir":
        return
    if not isinstance(indice, int) or not 0 <= indice < len(ids):
        return
    _armar_exclusao(int(ids[indice]), origem)


def _clique_excluir_pagar(chave_ids: str, chave_click: str, origem: str = "painel"):
    def acao() -> None:
        _pedir_exclusao_pagar(chave_ids, chave_click, origem)

    return acao


def click_abrir_busca_conta() -> None:
    _baixa_pela_linha("nx_ids_busca", "nx_click_busca", False)


def numero_pedido_texto(texto: str) -> str:
    bruto = texto_limpo(texto)
    if not bruto:
        return ""
    baixo = sem_acento(bruto).casefold()
    pos = baixo.find("pedido")
    if pos < 0:
        return ""
    resto = bruto[pos + len("pedido") :].lstrip(" :-")
    digitos: list[str] = []
    for caractere in resto:
        if caractere.isdigit():
            digitos.append(caractere)
        elif digitos:
            break
        elif caractere.isspace():
            continue
        else:
            break
    if not digitos:
        return ""
    return str(int("".join(digitos)))


def codigo_venda_gravado(numero: str) -> str:
    texto = str(numero or "").strip()
    if not texto.isdigit():
        return texto
    achado = query(
        """
        SELECT codvenda
        FROM next_venda_item
        WHERE ltrim(codvenda, '0') = ?
        ORDER BY codvenda
        LIMIT 1
        """,
        (str(int(texto)),),
    )
    if achado.empty:
        return str(int(texto))
    return texto_limpo(achado.iat[0, 0]) or str(int(texto))


def abrir_pedido_painel(numero: str) -> None:
    codigo = codigo_venda_gravado(numero)
    if not codigo:
        return
    st.session_state.next_baixa_id = None
    st.session_state.nx_cli_cliente = None
    st.session_state.nx_cli_nome = None
    st.session_state.nx_os_da_conta = False
    st.session_state.cruz_lista = "pedido"
    st.session_state.cruz_doc_tipo = "pedido"
    st.session_state.cruz_doc_id = codigo
    st.session_state.nx_pedido_da_conta = True
    st.session_state.otop_numero = None


def codigo_registrado(tabela: str, coluna: str, numero: str) -> str:
    texto = str(numero or "").strip()
    if not texto.isdigit():
        return texto
    if tabela not in {"next_os", "next_orcamento"} or coluna not in {"codigo", "numero"}:
        return str(int(texto))
    achado = query(
        f"""
        SELECT {coluna}
        FROM {tabela}
        WHERE ltrim({coluna}, '0') = ?
        ORDER BY {coluna}
        LIMIT 1
        """,
        (str(int(texto)),),
    )
    if achado.empty:
        return str(int(texto))
    return texto_limpo(achado.iat[0, 0]) or str(int(texto))


def garantir_pedido_detalhe() -> None:
    if st.session_state.get("pedido_detalhe_ok"):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_pedido_detalhe (
                    codvenda text PRIMARY KEY,
                    codorcamento text,
                    codos text,
                    os_oficina text,
                    data date,
                    data_saida date,
                    hora text,
                    valor_total double precision,
                    quantidade double precision,
                    marca text,
                    numero text,
                    observacoes text,
                    valor_desconto double precision,
                    nota_fiscal text,
                    valor_desconto_total double precision,
                    cpf text
                )
                """
            )
        )
        conn.execute(text("ALTER TABLE next_pedido_detalhe ADD COLUMN IF NOT EXISTS os_oficina text"))
    preencher_descricoes_venda()
    st.session_state.pedido_detalhe_ok = True


def preencher_descricoes_venda() -> None:
    if st.session_state.get("descricoes_venda_ok"):
        return
    alterados = 0
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TEMP TABLE next_prod_fab_norm ON COMMIT DROP AS
                SELECT DISTINCT ON (norm) descricao, norm
                FROM (
                    SELECT descricao, ltrim(NULLIF(TRIM(cod_fabricante), ''), '0') AS norm
                    FROM next_produto
                    WHERE TRIM(COALESCE(descricao, '')) <> ''
                      AND TRIM(COALESCE(cod_fabricante, '')) <> ''
                ) t
                WHERE TRIM(COALESCE(norm, '')) <> ''
                ORDER BY norm, descricao
                """
            )
        )
        conn.execute(text("CREATE INDEX next_prod_fab_norm_idx ON next_prod_fab_norm (norm)"))
        for sql in (
            """
            UPDATE next_venda_item v
            SET produto = p.descricao
            FROM next_produto p
            WHERE TRIM(COALESCE(v.produto, '')) = ''
              AND TRIM(COALESCE(p.descricao, '')) <> ''
              AND TRIM(COALESCE(v.cod_fabricante, '')) <> ''
              AND p.cod_fabricante = v.cod_fabricante
            """,
            """
            UPDATE next_venda_item v
            SET produto = p.descricao
            FROM next_prod_fab_norm p
            WHERE TRIM(COALESCE(v.produto, '')) = ''
              AND TRIM(COALESCE(v.cod_fabricante, '')) <> ''
              AND ltrim(NULLIF(TRIM(v.cod_fabricante), ''), '0') = p.norm
            """,
            """
            UPDATE next_venda_item v
            SET produto = p.descricao
            FROM next_produto p
            WHERE TRIM(COALESCE(v.produto, '')) = ''
              AND TRIM(COALESCE(p.descricao, '')) <> ''
              AND TRIM(COALESCE(v.cod_fabricante, '')) <> ''
              AND p.codigo = v.cod_fabricante
            """,
            """
            UPDATE next_venda_item v
            SET produto = p.descricao
            FROM next_produto p
            WHERE TRIM(COALESCE(v.produto, '')) = ''
              AND TRIM(COALESCE(p.descricao, '')) <> ''
              AND TRIM(COALESCE(v.cod_original, '')) <> ''
              AND (
                p.cod_original = v.cod_original
                OR p.cod_fabricante = v.cod_original
                OR p.codigo = v.cod_original
                OR (
                    TRIM(COALESCE(p.cod_fabricante, '')) <> ''
                    AND ltrim(p.cod_fabricante, '0') = ltrim(v.cod_original, '0')
                )
              )
            """,
        ):
            alterados += int(conn.execute(text(sql)).rowcount or 0)
    st.session_state.descricoes_venda_ok = True
    if alterados:
        st.cache_data.clear()


def garantir_os_detalhe() -> None:
    if st.session_state.get("os_detalhe_ok"):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_os_item (
                    id bigserial PRIMARY KEY,
                    codos text NOT NULL,
                    codproduto text NOT NULL,
                    quantidade double precision,
                    preco double precision,
                    tipo_desconto text,
                    desconto double precision
                )
                """
            )
        )
        conn.execute(text("CREATE INDEX IF NOT EXISTS next_os_item_os ON next_os_item (codos)"))
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_os_servico (
                    id bigserial PRIMARY KEY,
                    codos text NOT NULL,
                    codservico text NOT NULL,
                    quantidade double precision,
                    preco double precision,
                    tipo_desconto text,
                    desconto double precision
                )
                """
            )
        )
        conn.execute(text("CREATE INDEX IF NOT EXISTS next_os_servico_os ON next_os_servico (codos)"))
        for coluna, tipo in (
            ("codcli", "text"),
            ("hora_emissao", "text"),
            ("hora_baixa", "text"),
            ("problema", "text"),
            ("entrada", "text"),
            ("aprovacao", "date"),
            ("observacoes", "text"),
            ("diagnostico", "text"),
        ):
            conn.execute(text(f"ALTER TABLE next_os ADD COLUMN IF NOT EXISTS {coluna} {tipo}"))
    st.session_state.os_detalhe_ok = True


def garantir_orcamento_item() -> None:
    if st.session_state.get("orcamento_item_ok"):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_orcamento_item (
                    id bigserial PRIMARY KEY,
                    codorcamento text NOT NULL,
                    codproduto text NOT NULL,
                    quantidade double precision,
                    preco double precision,
                    desconto double precision
                )
                """
            )
        )
        conn.execute(text("CREATE INDEX IF NOT EXISTS next_orcamento_item_orc ON next_orcamento_item (codorcamento)"))
    st.session_state.orcamento_item_ok = True


def garantir_nf_fiscal() -> None:
    if st.session_state.get("nf_fiscal_ok"):
        return
    with engine().begin() as conn:
        conn.execute(text("ALTER TABLE next_nf_saida ADD COLUMN IF NOT EXISTS chave text"))
        conn.execute(text("ALTER TABLE next_nf_saida ADD COLUMN IF NOT EXISTS protocolo text"))
    st.session_state.nf_fiscal_ok = True


def _texto_detalhe(valor) -> str:
    if valor is None:
        return ""
    try:
        if pd.isna(valor):
            return ""
    except TypeError:
        pass
    return texto_limpo(valor)


def _chave_numero(valor) -> str:
    texto = _texto_detalhe(valor)
    if texto.isdigit():
        return str(int(texto))
    return texto


def detalhe_do_pedido(codigo: str) -> dict:
    garantir_pedido_detalhe()
    chave = _chave_numero(codigo)
    if not chave:
        return {}
    frame = query(
        """
        SELECT codvenda, codorcamento, codos, os_oficina, data, data_saida, hora,
               valor_total, quantidade, marca, numero, observacoes,
               valor_desconto, nota_fiscal, valor_desconto_total, cpf
        FROM next_pedido_detalhe
        WHERE codvenda = ?
        """,
        (chave,),
    )
    if frame.empty:
        return {}
    linha = frame.iloc[0]
    return {coluna: linha[coluna] for coluna in frame.columns}


_OS_TOP = re.compile(r"(?i)(?<![A-Za-z0-9])OS\s*#\s*(\d+)")


def texto_os_top(texto: str) -> str:
    vistos = []
    for achado in _OS_TOP.finditer(str(texto or "")):
        numero = str(int(achado.group(1)))
        if numero not in vistos:
            vistos.append(numero)
    return ", ".join(vistos)


def juntar_numeros(*grupos) -> str:
    vistos = []
    for grupo in grupos:
        texto = str(grupo or "")
        extraido = texto_os_top(texto)
        candidatos = extraido.split(",") if extraido else texto.split(",")
        for parte in candidatos:
            numero = _chave_numero(parte)
            if numero.isdigit() and numero not in vistos:
                vistos.append(numero)
    return ", ".join(vistos)


URL_OFICINA_TOP = "https://sistema.oficinatop.com.br/dashboard"


def mensagem_os_top(numero: str) -> str:
    texto = str(numero or "").strip() or "informada"
    return (
        f"A O.S. {texto} pertence ao sistema Oficina Top. "
        f"Abra o painel e procure pela O.S. {texto}."
    )


def href_os_top(numero: str) -> str:
    texto = str(numero or "").strip()
    if not texto or texto == "—":
        return ""
    return f"{URL_OFICINA_TOP}#{texto.replace(' ', '')}"


def links_os_top(numeros: list[str]) -> list[str]:
    return [href_os_top(numero) for numero in numeros]


def coluna_os_top(largura="small"):
    return st.column_config.LinkColumn(
        "O. TOP",
        width=largura,
        help="Abre o painel da Oficina Top para procurar esta O.S.",
        display_text=r"dashboard#(.+)",
    )


def botao_oficina_top(chave: str, rotulo: str = "Abrir Oficina Top") -> None:
    st.link_button(
        rotulo,
        URL_OFICINA_TOP,
        type="primary",
        icon=":material/open_in_new:",
        help="Abre o painel da Oficina Top",
        key=chave,
    )


_RE_PLACA = re.compile(
    r"(?<![a-z0-9])([a-z]{3}\s*-?\s*[0-9][a-z0-9][0-9]{2})(?![a-z0-9])"
)


def placas_no_texto(texto: str) -> list[str]:
    vistos = []
    for achado in _RE_PLACA.finditer(sem_acento(texto or "")):
        placa = _compacto_busca(achado.group(1)).upper()
        if len(placa) == 7 and placa not in vistos:
            vistos.append(placa)
    return vistos


def placa_na_oficina(placa: str) -> bool:
    compacto = _compacto_busca(placa)
    if len(compacto) != 7:
        return False
    try:
        marca = like(compacto)
        total = scalar(
            f"""
            SELECT COUNT(*) FROM oficina_os
            WHERE {comparar_compacto("placa")}
               OR {comparar_compacto("placa_veiculo")}
            """,
            (marca, marca),
        )
    except Exception:
        return False
    return int(total or 0) > 0


def _pedidos_da_placa(placa: str) -> list[dict]:
    compacto = _compacto_busca(placa)
    if len(compacto) != 7:
        return []
    try:
        garantir_pedido_detalhe()
        marca = like(compacto)
        frame = query(
            f"""
            SELECT ltrim(trim(d.codvenda), '0') AS pedido,
                   ltrim(trim(COALESCE(d.codorcamento, '')), '0') AS orcamento,
                   MAX(d.observacoes) AS observacoes,
                   MAX(d.data) AS data,
                   MAX(COALESCE(NULLIF(TRIM(v.cliente), ''), NULLIF(TRIM(orc.cliente), ''))) AS cliente
            FROM next_pedido_detalhe d
            LEFT JOIN next_venda_item v
              ON ltrim(trim(COALESCE(v.codvenda, '')), '0') = ltrim(trim(COALESCE(d.codvenda, '')), '0')
            LEFT JOIN next_orcamento orc
              ON trim(COALESCE(d.codorcamento, '')) <> ''
             AND ltrim(trim(COALESCE(orc.numero, '')), '0') = ltrim(trim(d.codorcamento), '0')
            WHERE {comparar_compacto("d.observacoes")}
              AND COALESCE(d.observacoes, '') ~* 'OS[[:space:]]*#[[:space:]]*[0-9]'
            GROUP BY ltrim(trim(d.codvenda), '0'), ltrim(trim(COALESCE(d.codorcamento, '')), '0')
            ORDER BY MAX(d.data) DESC NULLS LAST
            LIMIT 8
            """,
            (marca,),
        )
    except Exception:
        return []
    itens = []
    for linha in frame.itertuples(index=False):
        pedido = _chave_numero(linha.pedido)
        orcamento = _chave_numero(linha.orcamento)
        os_top = texto_os_top(_texto_detalhe(linha.observacoes))
        if not os_top or (not pedido and not orcamento):
            continue
        chave = (pedido, orcamento)
        if chave in {(item["pedido"], item["orcamento"]) for item in itens}:
            continue
        itens.append(
            {
                "pedido": pedido,
                "orcamento": orcamento,
                "cliente": texto_limpo(linha.cliente),
                "data": data_br(linha.data),
                "os_top": os_top,
            }
        )
    return itens


def _aviso_vinculo_top(item: dict) -> tuple[str, str]:
    numeros = [parte.strip() for parte in str(item.get("os_top") or "").split(",") if parte.strip()]
    if len(numeros) > 1:
        titulo = ", ".join(f"O.S. #{numero}" for numero in numeros)
        achado = "Encontradas e vinculadas"
        sistema = "Estas O.S. pertencem ao sistema novo."
    else:
        titulo = f"O.S. #{numeros[0]}" if numeros else "O.S."
        achado = "Encontrada e vinculada"
        sistema = "Esta O.S. pertence ao sistema novo."
    vinculos = []
    if item.get("pedido"):
        vinculos.append(f"ao pedido {item['pedido']}")
    if item.get("orcamento"):
        vinculos.append(f"ao orçamento {item['orcamento']}")
    if len(vinculos) == 2:
        ligacao = f"{vinculos[0]} e {vinculos[1]}"
    elif vinculos:
        ligacao = vinculos[0]
    else:
        ligacao = "aos documentos abaixo"
    return titulo, f"{achado} {ligacao}. {sistema} Acesse abaixo."


def _linha_pedido_placa(item: dict, indice: int) -> None:
    chave = f"{item.get('pedido') or '0'}_{item.get('orcamento') or '0'}_{indice}"
    titulo, aviso = _aviso_vinculo_top(item)
    st.info(aviso, title=titulo)
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        if item.get("pedido"):
            st.markdown("Pedido")
            if st.button(
                item["pedido"],
                key=f"placa_ped_{chave}",
                type="tertiary",
                help=f"Abre o pedido {item['pedido']}",
            ):
                abrir_codigo_vinculado("pedido", item["pedido"])
        if item.get("orcamento"):
            st.markdown("Orçamento")
            if st.button(
                item["orcamento"],
                key=f"placa_orc_{chave}",
                type="tertiary",
                help=f"Abre o orçamento {item['orcamento']}",
            ):
                abrir_codigo_vinculado("orcamento", item["orcamento"])
    detalhe = [parte for parte in (item.get("cliente"), item.get("data")) if parte]
    if detalhe:
        st.caption(" · ".join(detalhe))


def card_placa_oficina_top(texto: str) -> bool:
    placas = [placa for placa in placas_no_texto(texto) if not placa_na_oficina(placa)]
    if not placas:
        return False
    achados = []
    vistos = set()
    for placa in placas:
        itens = _pedidos_da_placa(placa)
        if not itens:
            continue
        for item in itens:
            chave = (item["pedido"], item["orcamento"])
            if chave in vistos:
                continue
            vistos.add(chave)
            achados.append(item)
    if not achados:
        return False
    with st.container(border=True):
        for indice, item in enumerate(achados):
            _linha_pedido_placa(item, indice)
        st.link_button(
            "Acessar o sistema",
            URL_OFICINA_TOP,
            type="primary",
            icon=":material/login:",
            help="Abre o Oficina Top para consultar esta O.S.",
            width="stretch",
            key="login_placa_otop",
        )
    return True


def mostrar_aviso_os_top(chave: str = "aviso") -> None:
    numero = str(st.session_state.get("otop_numero") or "").strip()
    if not numero:
        return
    st.info(mensagem_os_top(numero), title=f"O. TOP {numero}")
    botao_oficina_top(f"link_otop_{chave}")


def abrir_os_top(numero: str) -> None:
    texto = juntar_numeros(numero)
    if texto:
        st.session_state.otop_numero = texto


def fechar_os_top() -> None:
    st.session_state.otop_numero = None


def pedidos_ligados(coluna: str, numero: str) -> list[dict]:
    if coluna not in {"codos", "os_oficina", "codorcamento"}:
        return []
    chave = _chave_numero(numero)
    if not chave:
        return []
    garantir_pedido_detalhe()
    frame = query(
        f"""
        SELECT codvenda, codorcamento, codos, os_oficina, observacoes
        FROM next_pedido_detalhe
        WHERE {coluna} = ?
        ORDER BY codvenda
        """,
        (chave,),
    )
    itens = []
    for linha in frame.itertuples(index=False):
        itens.append(
            {
                "pedido": _texto_detalhe(linha.codvenda),
                "orcamento": _texto_detalhe(linha.codorcamento),
                "os_next": _texto_detalhe(linha.codos),
                "os_oficina": _texto_detalhe(linha.os_oficina),
                "os_top": texto_os_top(_texto_detalhe(linha.observacoes)),
            }
        )
    return itens


def mapa_os_dos_pedidos() -> dict[str, tuple[str, str, str]]:
    garantir_pedido_detalhe()
    return _mapa_os_dos_pedidos_cache()


@st.cache_data(ttl=120, show_spinner=False)
def _mapa_os_dos_pedidos_cache() -> dict[str, tuple[str, str, str]]:
    frame = query(
        """
        SELECT codvenda, codos, os_oficina,
               substring(lower(COALESCE(observacoes, '')) from 'os[[:space:]]*#[[:space:]]*([0-9]+)') AS os_top
        FROM next_pedido_detalhe
        WHERE COALESCE(codos, '') <> ''
           OR COALESCE(os_oficina, '') <> ''
           OR COALESCE(observacoes, '') ~* 'OS[[:space:]]*#[[:space:]]*[0-9]'
        """
    )
    mapa: dict[str, tuple[str, str, str]] = {}
    if frame.empty:
        return mapa
    for pedido, os_next, os_oficina, os_top in zip(
        frame["codvenda"], frame["codos"], frame["os_oficina"], frame["os_top"], strict=True
    ):
        chave = _chave_numero(pedido)
        if chave:
            mapa[chave] = (_texto_detalhe(os_next), _texto_detalhe(os_oficina), _chave_numero(os_top))
    return mapa


def rotulos_os_pedido(pedidos: list[str]) -> tuple[list[str], list[str], list[str]]:
    mapa = mapa_os_dos_pedidos()
    os_next = []
    os_oficina = []
    os_top = []
    for pedido in pedidos:
        par = mapa.get(_chave_numero(pedido), ("", "", ""))
        os_next.append(par[0])
        os_oficina.append(par[1])
        os_top.append(par[2])
    return os_next, os_oficina, os_top


def _chaves_unicas(numeros: list[str]) -> list[str]:
    chaves = []
    for numero in numeros:
        for parte in _numeros_vinculo(str(numero or "")):
            if parte not in chaves:
                chaves.append(parte)
    return chaves


def _grupos_aberto(frame: pd.DataFrame, coluna: str) -> dict[str, list[dict]]:
    grupos: dict[str, list[dict]] = {}
    if frame is None or frame.empty:
        return grupos
    for row in frame.itertuples(index=False):
        chave = _chave_numero(getattr(row, coluna))
        if not chave:
            continue
        valor = round(valor_banco(row.valor), 2)
        pago = round(valor_banco(row.valor_pago), 2)
        grupos.setdefault(chave, []).append(
            {
                "origem": "next",
                "id": int(row.id),
                "valor": valor,
                "pago": pago,
                "saldo": round(max(0.0, valor - pago), 2),
                "quitado": str(row.quitado or "").strip().casefold() == "sim",
            }
        )
    return grupos


@st.cache_data(ttl=120, show_spinner=False)
def _indice_total_pedidos() -> dict[str, float]:
    totais = query(
        """
        SELECT codvenda, valor_total
        FROM next_pedido_detalhe
        WHERE COALESCE(valor_total, 0) <> 0
        """
    )
    total_por: dict[str, float] = {}
    if totais.empty:
        return total_por
    for codigo, valor in zip(totais["codvenda"], totais["valor_total"], strict=True):
        chave = _chave_numero(codigo)
        numero = _numero_documento(valor)
        if chave and numero:
            total_por[chave] = numero
    return total_por


def mapa_total_pedidos(numeros: list[str]) -> dict[str, float]:
    chaves = _chaves_unicas(numeros)
    if not chaves:
        return {}
    garantir_pedido_detalhe()
    completo = _indice_total_pedidos()
    return {chave: completo[chave] for chave in chaves if chave in completo}


@st.cache_data(ttl=120, show_spinner=False)
def _indice_aberto_os() -> dict[str, float]:
    frame = query(
        """
        SELECT id,
               ltrim(CAST(os AS text), '0') AS os,
               COALESCE(valor, 0) AS valor,
               COALESCE(valor_pago, 0) AS valor_pago,
               quitado
        FROM oficina_financeiro
        WHERE lower(COALESCE(tipo, '')) = 'receita'
          AND os IS NOT NULL
        """
    )
    saida = {}
    for chave, titulos in _grupos_aberto(frame, "os").items():
        _, aberto = _pago_aberto_titulos(titulos, None)
        saida[chave] = aberto
    return saida


def mapa_aberto_os_oficina(numeros: list[str]) -> dict[str, float]:
    chaves = _chaves_unicas(numeros)
    if not chaves:
        return {}
    completo = _indice_aberto_os()
    return {chave: completo[chave] for chave in chaves if chave in completo}


@st.cache_data(ttl=120, show_spinner=False)
def _codigos_receber_abertos() -> set[str]:
    frame = query(
        """
        SELECT ltrim(COALESCE(codigo, ''), '0') AS codigo
        FROM next_lancamento
        WHERE tipo = 'receber'
          AND lower(trim(coalesce(quitado, ''))) <> 'sim'
        """
    )
    if frame.empty:
        return set()
    return {str(valor) for valor in frame["codigo"].tolist() if str(valor or "").strip()}


_PASSO_ROTULO = 13
_FONTE_ROTULO = 11
_FOLGA_ROTULO = 2
_LARGURA_PEDIDO = 108
_LARGURA_OS = 96


def _linhas_numero(texto: str, mapa: dict[str, float], prefixo: str = "") -> list[str]:
    partes = []
    for parte in str(texto or "").split(","):
        numero = _chave_numero(parte)
        if not numero:
            continue
        nome = f"{prefixo} {numero}".strip()
        partes.append(nome)
        if numero in mapa:
            partes.append(brl(mapa[numero]))
    return partes


def _altura_caixa(qtd: int) -> int:
    if qtd <= 0:
        return 0
    return _FOLGA_ROTULO * 2 + _PASSO_ROTULO * qtd


def _altura_comum(*grupos: list[list[str]]) -> int:
    maior = 1
    for lista in grupos:
        for grupo in lista:
            if grupo:
                maior = max(maior, len(grupo))
    return max(_altura_caixa(maior), ALTURA_LINHA_ROTULO)


def preparar_cartoes(
    grupos_pedido: list[list[str]], grupos_os: list[list[str]] | None = None
) -> tuple[list[str], list[str], int]:
    """Desenha Pedido e O.S. na mesma altura da linha, sem esticar o texto."""
    grupos_os = grupos_os or []
    altura = _altura_comum(grupos_pedido, grupos_os)
    pedidos = _cartoes(grupos_pedido, _LARGURA_PEDIDO, altura)
    ordens = _cartoes(grupos_os, _LARGURA_OS, altura) if grupos_os else []
    return pedidos, ordens, altura


def rotulo_numero_aberto(texto: str, mapa: dict[str, float], prefixo: str = "") -> str:
    return _svg_rotulo("\n".join(_linhas_numero(texto, mapa, prefixo)))


@lru_cache(maxsize=4096)
def _svg_rotulo(texto: str, largura: int = _LARGURA_PEDIDO, altura_tela: int = 0) -> str:
    linhas = [parte.strip() for parte in str(texto or "").split("\n") if parte.strip()]
    if not linhas:
        return ""
    fonte = _FONTE_ROTULO
    caixa = _altura_caixa(len(linhas))
    altura = caixa if altura_tela < caixa else altura_tela
    topo = (altura - caixa) / 2
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        (
            f'<rect x="0.5" y="{topo + 0.5}" width="{largura - 1}" height="{caixa - 1}" '
            f'rx="4" fill="#ffffff" stroke="#9dc7b4"/>'
        ),
    ]
    inicio = topo + _FOLGA_ROTULO + fonte * 0.82
    for indice, linha in enumerate(linhas):
        seguro = html.escape(linha, quote=False)
        cor = "#145c45" if indice == 0 or linha.startswith("Os ") else "#1a2e28"
        y = inicio + indice * _PASSO_ROTULO
        partes.append(
            f'<text x="{largura / 2}" y="{y}" text-anchor="middle" '
            f'font-family="Poppins, Segoe UI, sans-serif" font-size="{fonte}" font-weight="600" fill="{cor}">'
            f"{seguro}</text>"
        )
    partes.append("</svg>")
    return "data:image/svg+xml;utf8," + quote("".join(partes), safe="")


def _cartoes(grupos: list[list[str]], largura: int, altura: int) -> list[str]:
    return [_svg_rotulo("\n".join(grupo), largura, altura) if grupo else "" for grupo in grupos]


@lru_cache(maxsize=64)
def _marcador(marcado: bool, altura: int) -> str:
    largura = 36
    lado = 18
    x = (largura - lado) / 2
    y = max(0, (altura - lado) / 2)
    fundo = "#0c6b4d" if marcado else "#ffffff"
    sinal = ""
    if marcado:
        sinal = (
            f'<path d="M{x + 4:.1f} {y + 9:.1f} l3.2 3.4 l7-7.4" fill="none" '
            f'stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    desenho = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{lado}" height="{lado}" rx="3" '
        f'fill="{fundo}" stroke="#0c6b4d" stroke-width="1.6"/>'
        f"{sinal}</svg>"
    )
    return "data:image/svg+xml;utf8," + quote(desenho, safe="")


def _chaves_os_abertas(
    oficina: str,
    os_next: str,
    mapa_oficina: dict[str, float],
    abertos_next: set[str],
) -> list[str]:
    chaves = []
    for numero in _numeros_vinculo(oficina):
        if float(mapa_oficina.get(numero, 0) or 0) > 0.004:
            chaves.append(f"oficina:{numero}")
    for numero in _numeros_vinculo(os_next):
        if numero in abertos_next:
            chaves.append(f"next:{numero}")
    return chaves


def com_aberto(numeros: list[str], mapa: dict[str, float], prefixo: str = "") -> list[str]:
    return [rotulo_numero_aberto(numero, mapa, prefixo) for numero in numeros]


def rotulo_uma_linha(texto: str, mapa: dict[str, float], prefixo: str = "") -> str:
    partes = []
    for parte in str(texto or "").split(","):
        numero = _chave_numero(parte)
        if not numero:
            continue
        nome = f"{prefixo} {numero}".strip()
        if numero in mapa:
            partes.append(f"{nome} · {brl(mapa[numero])}")
        else:
            partes.append(nome)
    return " · ".join(partes)


def com_uma_linha(numeros: list[str], mapa: dict[str, float], prefixo: str = "") -> list[str]:
    return [rotulo_uma_linha(numero, mapa, prefixo) for numero in numeros]


def _rotulos_os_tipo(texto: str, prefixo: str, mapa: dict[str, float] | None) -> list[str]:
    itens = []
    for numero in _numeros_vinculo(texto):
        nome = f"{prefixo} {numero}"
        if mapa and numero in mapa and float(mapa[numero]) > 0.004:
            nome = f"{nome} · {brl(mapa[numero])}"
        itens.append(nome)
    return itens


def celula_os(os_next: str, os_oficina: str, os_top: str, mapa_os: dict[str, float] | None) -> list[str] | None:
    itens = []
    itens.extend(_rotulos_os_tipo(os_top, "Os Top", None))
    itens.extend(_rotulos_os_tipo(os_oficina, "Os Int.", mapa_os))
    itens.extend(_rotulos_os_tipo(os_next, "Os Nex", None))
    return itens or None


def celulas_os(
    os_next: list[str],
    os_oficina: list[str],
    os_top: list[str],
    mapa_os: dict[str, float] | None,
) -> list:
    return [
        celula_os(proximo, oficina, topo, mapa_os)
        for proximo, oficina, topo in zip(os_next, os_oficina, os_top, strict=True)
    ]


def _linhas_card_os(texto: str, nome: str, mapa: dict[str, float] | None) -> list[str]:
    linhas = []
    for numero in _numeros_vinculo(texto):
        linhas.append(nome)
        linhas.append(numero)
        if mapa and numero in mapa and float(mapa[numero]) > 0.004:
            linhas.append(brl(mapa[numero]))
    return linhas


def _linhas_os(os_next: str, os_oficina: str, os_top: str, mapa_os: dict[str, float] | None) -> list[str]:
    linhas = []
    linhas.extend(_linhas_card_os(os_top, "Os Top", None))
    linhas.extend(_linhas_card_os(os_oficina, "Os Int.", mapa_os))
    linhas.extend(_linhas_card_os(os_next, "Os Nex", None))
    return linhas


def card_os(os_next: str, os_oficina: str, os_top: str, mapa_os: dict[str, float] | None) -> str:
    linhas = _linhas_os(os_next, os_oficina, os_top, mapa_os)
    if not linhas:
        return ""
    return _svg_rotulo("\n".join(linhas), _LARGURA_OS)


def cards_os(
    os_next: list[str],
    os_oficina: list[str],
    os_top: list[str],
    mapa_os: dict[str, float] | None,
) -> list[str]:
    return [
        card_os(proximo, oficina, topo, mapa_os)
        for proximo, oficina, topo in zip(os_next, os_oficina, os_top, strict=True)
    ]


def _abrir_os_pelo_rotulo(rotulo: str) -> None:
    texto = str(rotulo or "").strip()
    if texto.startswith("Os Nex"):
        numero = texto[len("Os Nex") :].split("·", 1)[0].strip()
        if numero:
            abrir_os_next_painel(numero)
    elif texto.startswith("Os Int."):
        numero = texto[len("Os Int.") :].split("·", 1)[0].strip()
        if numero:
            abrir_os_oficina(numero)
    elif texto.startswith("Os Top"):
        numero = texto[len("Os Top") :].split("·", 1)[0].strip()
        if numero:
            abrir_os_top(numero)


def _clique_os_coluna(chave_click: str):
    def acao() -> None:
        click = st.session_state.get(chave_click)
        if click is None:
            return
        try:
            rotulo = click.label
        except AttributeError:
            rotulo = click.get("label")
        _abrir_os_pelo_rotulo(str(rotulo or ""))

    return acao


def coluna_os_botao(chave: str):
    return st.column_config.ButtonColumn(
        "O.S.",
        width=220,
        help="Os Top abre a Oficina Top. Os Int. abre a O.S. da Oficina Integrada. Os Nex abre a O.S. do NeXT.",
        on_click=_clique_os_coluna(chave),
        key=chave,
    )


def coluna_rotulo(titulo: str, largura, ajuda: str):
    return st.column_config.ImageColumn(titulo, width=largura, help=ajuda)


def _sem_vazio(rotulos: list[str]) -> list:
    return [valor or None for valor in rotulos]


def coluna_numero(leve: bool, titulo: str, largura, ajuda: str, ao_clicar, chave: str):
    if not leve:
        return coluna_rotulo(titulo, largura, ajuda)
    return st.column_config.ButtonColumn(
        titulo,
        width=largura,
        help=ajuda,
        on_click=ao_clicar,
        key=chave,
    )


_COLUNAS_ROTULO = {"Pedido", "O.S."}
_COLUNAS_GRADE = _COLUNAS_ROTULO | {
    "Documento",
    "Ver documento",
    "Baixar",
    "Reabrir baixa",
    "Excluir",
    "Marcar",
    "Marcar O.S.",
}
_CHAVES_GRADE = (
    "nx_grade_recentes",
    "nx_grade_notas",
    "nx_grade_lancamento_receber",
    "nx_grade_lancamento_pagar",
    "nx_ids_vencidas_grade",
    "nx_ids_avencer_grade",
    "os_grade_fin",
)


def _limpar_selecao_grades() -> None:
    vazio = {"selection": {"rows": [], "columns": [], "cells": []}}
    for chave in _CHAVES_GRADE:
        if chave in st.session_state:
            st.session_state[chave] = vazio


def _pausar_listas_financeiras() -> bool:
    return bool(
        st.session_state.get("next_baixa_id")
        or st.session_state.get("nx_excluir_id")
        or st.session_state.get("nx_baixa_docs")
        or st.session_state.get("nx_baixa_lote") is not None
        or st.session_state.get("nx_baixa_lote_os")
        or st.session_state.get("fin_baixa_id")
        or st.session_state.get("nx_os_da_conta")
        or st.session_state.get("nx_pedido_da_conta")
        or (st.session_state.get("otop_numero") and not st.session_state.get("nx_cli_cliente"))
        or str(st.session_state.get("ultimas_lista") or "").startswith("next")
    )


def _celula_da_grade(chave: str) -> tuple[int, str] | None:
    estado = st.session_state.get(chave)
    if estado is None:
        return None
    try:
        celulas = list(estado["selection"]["cells"])
    except (KeyError, TypeError, AttributeError):
        return None
    if not celulas:
        st.session_state.pop("nx_celula_vista", None)
        return None
    try:
        linha = int(celulas[0][0])
        coluna = str(celulas[0][1])
    except (TypeError, ValueError, IndexError):
        return None
    st.session_state[chave] = {"selection": {"rows": [], "columns": [], "cells": []}}
    if coluna not in _COLUNAS_GRADE:
        return None
    marca = (chave, linha, coluna)
    if st.session_state.get("nx_celula_vista") == marca:
        return None
    st.session_state.nx_celula_vista = marca
    return linha, coluna


def _abrir_os_da_linha(linha: int, os_next: list[str], os_oficina: list[str], os_top: list[str]) -> None:
    if linha < 0:
        return
    oficina = _numeros_vinculo(os_oficina[linha]) if linha < len(os_oficina) else []
    nex = _numeros_vinculo(os_next[linha]) if linha < len(os_next) else []
    topo = _numeros_vinculo(os_top[linha]) if linha < len(os_top) else []
    if oficina:
        abrir_os_oficina(oficina[0])
    elif nex:
        abrir_os_next_painel(nex[0])
    elif topo:
        abrir_os_top(topo[0])


def _abrir_rotulo_clicado(
    linha: int,
    coluna: str,
    pedidos: list[str],
    os_next: list[str],
    os_oficina: list[str],
    os_top: list[str] | None = None,
) -> None:
    if coluna == "O.S.":
        _abrir_os_da_linha(linha, os_next, os_oficina, os_top or [])
        return
    if coluna == "Pedido":
        numeros = pedidos
        abrir = abrir_pedido_painel
    elif coluna == "O.S. NeXT":
        numeros = os_next
        abrir = abrir_os_next_painel
    else:
        numeros = os_oficina
        abrir = abrir_os_oficina
    if not 0 <= linha < len(numeros):
        return
    numero = str(numeros[linha] or "").strip()
    if numero:
        abrir(numero)


def _armar_exclusao(conta_id: int, origem: str) -> None:
    st.session_state.nx_baixa_origem = origem
    st.session_state.nx_excluir_id = int(conta_id)
    st.session_state.nx_excluir_doc = None
    st.session_state.next_baixa_id = None
    st.session_state.next_baixa_ver = False
    st.session_state.next_baixa_reabrir = False
    st.session_state.fin_baixa_id = None
    st.session_state.nx_baixa_docs = None
    _limpar_selecao_grades()


def _despachar_clique_grade(
    linha: int,
    coluna: str,
    *,
    ids: list[int],
    pedidos: list[str],
    os_next: list[str],
    os_oficina: list[str],
    os_top: list[str] | None = None,
    origem: str = "painel",
    fechar_notas: bool = False,
) -> None:
    if coluna in _COLUNAS_ROTULO:
        _abrir_rotulo_clicado(linha, coluna, pedidos, os_next, os_oficina, os_top)
        return
    if coluna == "Documento":
        _abrir_lancamento_por_indice(linha)
        return
    if coluna == "Excluir":
        if usuario_admin() and isinstance(linha, int) and 0 <= linha < len(ids):
            _armar_exclusao(int(ids[linha]), origem)
        return
    if not isinstance(linha, int) or not 0 <= linha < len(ids):
        return
    if coluna == "Ver documento":
        abrir_baixa_next(int(ids[linha]), False, True, origem)
    elif coluna == "Reabrir baixa":
        abrir_baixa_next(int(ids[linha]), True, False, origem)
    elif coluna == "Baixar":
        abrir_baixa_next(int(ids[linha]), False, False, origem)
        if fechar_notas:
            fechar_notas_cliente()


def rotulo_os(numeros: list[str]) -> list[str]:
    return [rotulo_numero_aberto(numero, {}, "O.S.") for numero in numeros]


def abrir_os_next_painel(numero: str) -> None:
    codigo = codigo_registrado("next_os", "codigo", numero)
    if not codigo:
        return
    st.session_state.next_baixa_id = None
    st.session_state.nx_cli_cliente = None
    st.session_state.nx_cli_nome = None
    st.session_state.nx_pedido_da_conta = False
    st.session_state.cruz_lista = "os"
    st.session_state.cruz_doc_tipo = "os"
    st.session_state.cruz_doc_id = codigo
    st.session_state.nx_os_da_conta = True
    st.session_state.otop_numero = None


def abrir_os_oficina(numero: str) -> None:
    os_numero = numero_os(numero)
    if os_numero is None:
        return
    st.session_state.modulo = "os"
    st.session_state.aba = ABA_OS
    st.session_state.fin_os_perguntar = os_numero
    st.session_state.fin_os_aberta = os_numero
    st.session_state.fin_origem = "ordens"
    st.session_state.next_baixa_id = None
    st.session_state.nx_pedido_da_conta = False
    st.session_state.nx_os_da_conta = False
    st.session_state.otop_numero = None
    st.rerun(scope="app")


def abrir_documento_next(tipo: str, numero: str) -> None:
    if tipo == "orcamento":
        codigo = codigo_registrado("next_orcamento", "numero", numero)
        tela = "orcamento"
        rotulo = "Vendas/Faturamento · Orçamento"
    else:
        codigo = codigo_venda_gravado(numero)
        tipo = "pedido"
        tela = "pedido"
        rotulo = "Vendas/Faturamento · Pedido de venda"
    if not codigo:
        return
    st.session_state.fin_os_perguntar = None
    st.session_state.fin_os_aberta = None
    st.session_state.modulo = "pv"
    st.session_state.tela_next = tela
    st.session_state.menu_next_aberto = "Vendas/Faturamento"
    st.session_state.tela_next_rotulo = rotulo
    st.session_state.next_baixa_id = None
    st.session_state.nx_pedido_da_conta = False
    st.session_state.nx_os_da_conta = False
    st.session_state.cruz_lista = tipo
    st.session_state.cruz_doc_tipo = tipo
    st.session_state.cruz_doc_id = codigo
    st.session_state.otop_numero = None
    st.rerun()


def _clique_os(chave_numeros: str, chave_click: str, oficina: bool):
    def acao() -> None:
        click = st.session_state.get(chave_click)
        numeros = list(st.session_state.get(chave_numeros) or [])
        if click is None:
            return
        try:
            indice = click.row
        except AttributeError:
            indice = click["row"]
        if not isinstance(indice, int) or not 0 <= indice < len(numeros):
            return
        numero = str(numeros[indice] or "").strip()
        if not numero:
            return
        if oficina:
            abrir_os_oficina(numero)
        else:
            abrir_os_next_painel(numero)

    return acao


def _clique_os_top(chave_numeros: str, chave_click: str):
    def acao() -> None:
        click = st.session_state.get(chave_click)
        numeros = list(st.session_state.get(chave_numeros) or [])
        if click is None:
            return
        try:
            indice = click.row
        except AttributeError:
            indice = click["row"]
        if not isinstance(indice, int) or not 0 <= indice < len(numeros):
            return
        abrir_os_top(str(numeros[indice] or ""))

    return acao


def _juntar_codigos(valores) -> str:
    vistos = []
    for valor in valores:
        texto = _texto_detalhe(valor)
        if texto.isdigit():
            texto = str(int(texto))
        if texto and texto not in vistos:
            vistos.append(texto)
    return ", ".join(vistos)


def codigos_do_vinculo(itens: list[dict]) -> dict[str, str]:
    return {
        "pedido": _juntar_codigos(item.get("pedido") for item in itens),
        "orcamento": _juntar_codigos(item.get("orcamento") for item in itens),
        "os_next": _juntar_codigos(item.get("os_next") for item in itens),
        "os_oficina": _juntar_codigos(item.get("os_oficina") for item in itens),
        "os_top": juntar_numeros(*(item.get("os_top") or "" for item in itens)),
    }


def abrir_codigo_vinculado(tipo: str, numero: str) -> None:
    numero = _chave_numero(numero)
    if not numero:
        return
    na_oficina = st.session_state.get("modulo") == "os"
    if tipo == "os_top":
        abrir_os_top(numero)
        st.rerun()
        return
    if tipo == "os_oficina":
        abrir_os_oficina(numero)
        return
    if na_oficina and tipo == "os_next":
        st.session_state.fin_os_perguntar = None
        st.session_state.fin_os_aberta = None
        st.session_state.modulo = "pv"
        st.session_state.tela_next = "os"
        st.session_state.menu_next_aberto = "Ordem de Serviço"
        st.session_state.tela_next_rotulo = "Ordem de Serviço · Ordens de serviço"
        st.session_state.next_baixa_id = None
        st.session_state.nx_pedido_da_conta = False
        st.session_state.nx_os_da_conta = False
        st.session_state.cruz_lista = "os"
        st.session_state.cruz_doc_tipo = "os"
        st.session_state.cruz_doc_id = codigo_registrado("next_os", "codigo", numero)
        st.rerun()
        return
    if na_oficina:
        abrir_documento_next("orcamento" if tipo == "orcamento" else "pedido", numero)
        return
    if tipo == "os_next":
        ir_documento_cruz("os", codigo_registrado("next_os", "codigo", numero))
        return
    if tipo == "orcamento":
        ir_documento_cruz("orcamento", codigo_registrado("next_orcamento", "numero", numero))
        return
    ir_documento_cruz("pedido", codigo_venda_gravado(numero))


def _botoes_vinculo(rotulo: str, numeros: str, tipo: str, chave: str) -> None:
    st.markdown(f"**{rotulo}**")
    partes = [parte.strip() for parte in (numeros or "").split(",") if parte.strip() and parte.strip() != "—"]
    if not partes:
        st.caption("—")
        return
    with st.container(horizontal=True, gap="small"):
        for numero in partes:
            if tipo == "os_top":
                st.link_button(
                    numero,
                    URL_OFICINA_TOP,
                    icon=":material/open_in_new:",
                    help=f"Abre o painel da Oficina Top para procurar a O.S. {numero}",
                    key=f"{chave}_{tipo}_{numero}",
                )
            elif st.button(numero, key=f"{chave}_{tipo}_{numero}", help=f"Abre {rotulo} {numero}"):
                abrir_codigo_vinculado(tipo, numero)


def mostrar_codigos_vinculados(
    chave: str, pedido: str, orcamento: str, os_next: str, os_oficina: str, os_top: str = ""
) -> None:
    mostrar_aviso_os_top(chave)
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        _botoes_vinculo("Pedido de venda", pedido, "pedido", chave)
    with c2:
        _botoes_vinculo("Orçamento", orcamento, "orcamento", chave)
    with c3:
        _botoes_vinculo("O.S. NeXT", os_next, "os_next", chave)
    with c4:
        _botoes_vinculo("O.S. O. Integrada", os_oficina, "os_oficina", chave)
    with c5:
        _botoes_vinculo("O. TOP", os_top, "os_top", chave)


def _frase_pedidos(itens: list[dict]) -> str:
    partes = []
    for item in itens:
        texto = f"pedido {item['pedido']}"
        if item.get("orcamento"):
            texto += f" e orçamento {item['orcamento']}"
        partes.append(texto)
    if not partes:
        return ""
    if len(partes) == 1:
        return partes[0]
    return ", ".join(partes[:-1]) + " e " + partes[-1]


def mostrar_pedidos_da_os(origem: str, numero: str) -> None:
    coluna = "os_oficina" if origem == "oficina" else "codos"
    itens = pedidos_ligados(coluna, numero)
    if not itens:
        return
    if origem == "oficina":
        destino = f"O.S. { _chave_numero(numero) } da Oficina Integrada"
    else:
        destino = f"O.S. NeXT { _chave_numero(numero) }"
    ligacao = "vinculados" if len(itens) > 1 or any(item.get("orcamento") for item in itens) else "vinculado"
    st.caption(f"{_frase_pedidos(itens).capitalize()} {ligacao} à {destino}.")
    for item in itens:
        with st.container(horizontal=True, gap="small"):
            if st.button(
                f"Ver pedido {item['pedido']}",
                key=f"vinc_ped_{origem}_{_chave_numero(numero)}_{item['pedido']}",
            ):
                if origem == "oficina":
                    abrir_documento_next("pedido", item["pedido"])
                else:
                    ir_documento_cruz("pedido", codigo_venda_gravado(item["pedido"]))
            if item.get("orcamento") and st.button(
                f"Ver orçamento {item['orcamento']}",
                key=f"vinc_orc_{origem}_{_chave_numero(numero)}_{item['pedido']}",
            ):
                if origem == "oficina":
                    abrir_documento_next("orcamento", item["orcamento"])
                else:
                    ir_documento_cruz(
                        "orcamento",
                        codigo_registrado("next_orcamento", "numero", item["orcamento"]),
                    )


def mostrar_vinculo_pedido(codigo: str, detalhe: dict) -> None:
    os_next = _texto_detalhe(detalhe.get("codos"))
    os_oficina = _texto_detalhe(detalhe.get("os_oficina"))
    os_top = texto_os_top(_texto_detalhe(detalhe.get("observacoes")))
    orcamento = _texto_detalhe(detalhe.get("codorcamento"))
    if not os_next and not os_oficina and not os_top and not orcamento:
        return
    pedido = _chave_numero(codigo)
    frases = []
    if os_next:
        complemento = f"ao pedido {pedido}"
        if orcamento:
            complemento += f" e ao orçamento {orcamento}"
        frases.append(f"O.S. NeXT {os_next} vinculada {complemento}.")
    if os_oficina:
        complemento = f"ao pedido {pedido}"
        if orcamento:
            complemento += f" e ao orçamento {orcamento}"
        frases.append(f"O.S. {os_oficina} da Oficina Integrada vinculada {complemento}.")
    if os_top:
        frases.append(f"O. TOP {os_top} vinculada ao pedido {pedido}.")
    if frases:
        st.caption(" ".join(frases))
    elif orcamento:
        st.caption(f"Orçamento {orcamento} vinculado ao pedido {pedido}.")
    with st.container(horizontal=True, gap="small"):
        if os_next and st.button(f"Ver O.S. NeXT {os_next}", key=f"vinc_os_next_{pedido}"):
            ir_documento_cruz("os", codigo_registrado("next_os", "codigo", os_next))
        if os_oficina and st.button(
            f"Ver O.S. Oficina Integrada {os_oficina}",
            key=f"vinc_os_oficina_{pedido}",
        ):
            abrir_os_oficina(os_oficina)
            st.rerun()
        if os_top:
            st.link_button(
                f"Ver O.S. O. TOP {os_top}",
                URL_OFICINA_TOP,
                icon=":material/open_in_new:",
                help="Abre o painel da Oficina Top",
                key=f"vinc_os_top_{pedido}",
            )
        if orcamento and st.button(f"Ver orçamento {orcamento}", key=f"vinc_orc_ped_{pedido}"):
            ir_documento_cruz("orcamento", codigo_registrado("next_orcamento", "numero", orcamento))


def click_pedido_da_lista(chave_numeros: str, chave_click: str) -> None:
    click = st.session_state.get(chave_click)
    numeros = list(st.session_state.get(chave_numeros) or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int) and 0 <= indice < len(numeros):
        numero = str(numeros[indice] or "").strip()
        if numero:
            abrir_pedido_painel(numero)


def _clique_pedido(chave_numeros: str, chave_click: str):
    def acao() -> None:
        click_pedido_da_lista(chave_numeros, chave_click)

    return acao


def click_pedido_notas() -> None:
    click_pedido_da_lista("nx_pedidos_notas", "nx_click_pedido_notas")


def click_pedido_recentes() -> None:
    click_pedido_da_lista("nx_pedidos_recentes", "nx_click_pedido_recentes")


def click_pedido_lancamento() -> None:
    click_pedido_da_lista("nx_pedidos_lancamento", "nx_click_pedido_grade")


def _clique_os(chave_numeros: str, chave_click: str, oficina: bool):
    def acao() -> None:
        click = st.session_state.get(chave_click)
        numeros = list(st.session_state.get(chave_numeros) or [])
        if click is None:
            return
        try:
            indice = click.row
        except AttributeError:
            indice = click["row"]
        if isinstance(indice, int) and 0 <= indice < len(numeros):
            numero = str(numeros[indice] or "").strip()
            if numero:
                if oficina:
                    abrir_os_oficina(numero)
                else:
                    abrir_os_next_painel(numero)

    return acao


def _numeros_vinculo(texto: str) -> list[str]:
    vistos = []
    for parte in str(texto or "").split(","):
        numero = _chave_numero(parte)
        if numero and numero not in vistos:
            vistos.append(numero)
    return vistos


def _numero_documento_titulo(valor, reserva: str) -> str:
    texto = texto_limpo(valor)
    if texto.endswith(".0") and texto[:-2].replace("-", "").isdigit():
        texto = texto[:-2]
    return texto or reserva


def _titulo_next(row) -> dict:
    valor = round(valor_banco(row.valor), 2)
    pago = round(valor_banco(row.valor_pago), 2)
    return {
        "origem": "next",
        "id": int(row.id),
        "numero": _numero_documento_titulo(row.codigo, str(int(row.id))),
        "valor": valor,
        "pago": pago,
        "saldo": round(max(0.0, valor - pago), 2),
        "quitado": str(row.quitado or "").strip().casefold() == "sim",
        "data": data_iso(row.dt_pagamento),
        "vencimento": row.vencimento,
    }


def _titulo_oficina(row) -> dict:
    valor = round(valor_banco(row.valor), 2)
    pago = round(valor_banco(row.valor_pago), 2)
    os_num = texto_limpo(row.os)
    if os_num.endswith(".0") and os_num[:-2].isdigit():
        os_num = os_num[:-2]
    numero = texto_limpo(row.documento) or (f"O.S. {os_num}" if os_num else str(int(row.id)))
    return {
        "origem": "oficina",
        "id": int(row.id),
        "numero": numero,
        "valor": valor,
        "pago": pago,
        "saldo": round(max(0.0, valor - pago), 2),
        "quitado": str(row.quitado or "").strip().casefold() == "sim",
        "data": data_iso(row.dt_pagamento),
        "vencimento": row.vencimento,
    }


def titulos_do_pedido(pedido: str) -> list[dict]:
    chave = _chave_numero(pedido)
    if not chave:
        return []
    frame = query(
        f"""
        SELECT id, codigo,
               COALESCE(valor_liquido, 0) AS valor,
               COALESCE(valor_pago, 0) AS valor_pago,
               quitado,
               vencimento,
               data_pagamento AS dt_pagamento
        FROM next_lancamento
        WHERE tipo = 'receber'
          AND {_PEDIDO_NO_HISTORICO} = ?
        ORDER BY id
        """,
        (chave,),
    )
    return [_titulo_next(row) for row in frame.itertuples(index=False)]


def titulos_da_os_oficina(numero: str) -> list[dict]:
    chave = _chave_numero(numero)
    if not chave:
        return []
    frame = query(
        """
        SELECT id, os, documento,
               COALESCE(valor, 0) AS valor,
               COALESCE(valor_pago, 0) AS valor_pago,
               quitado,
               vencimento,
               dt_pagamento
        FROM oficina_financeiro
        WHERE lower(COALESCE(tipo, '')) = 'receita'
          AND ltrim(CAST(os AS text), '0') = ?
        ORDER BY id
        """,
        (chave,),
    )
    return [_titulo_oficina(row) for row in frame.itertuples(index=False)]


def reunir_titulos(pedido: str = "", os_oficina: str = "", os_next: str = "") -> list[dict]:
    vistos: dict[tuple[str, int], dict] = {}

    def incluir(itens: list[dict]) -> None:
        for item in itens:
            vistos[(item["origem"], item["id"])] = item

    for numero in _numeros_vinculo(pedido):
        incluir(titulos_do_pedido(numero))
        detalhe = detalhe_do_pedido(numero)
        incluir(titulos_da_os_oficina(_texto_detalhe(detalhe.get("os_oficina"))))
    for numero in _numeros_vinculo(os_oficina):
        incluir(titulos_da_os_oficina(numero))
        for ligado in pedidos_ligados("os_oficina", numero):
            incluir(titulos_do_pedido(str(ligado.get("pedido") or "")))
    for numero in _numeros_vinculo(os_next):
        for ligado in pedidos_ligados("codos", numero):
            incluir(titulos_do_pedido(str(ligado.get("pedido") or "")))
            incluir(titulos_da_os_oficina(str(ligado.get("os_oficina") or "")))
    return list(vistos.values())


def _pedidos_do_contexto(pedido: str = "", os_oficina: str = "", os_next: str = "") -> list[str]:
    numeros: list[str] = []

    def add(valor) -> None:
        chave = _chave_numero(valor)
        if chave and chave not in numeros:
            numeros.append(chave)

    for numero in _numeros_vinculo(pedido):
        add(numero)
    for numero in _numeros_vinculo(os_oficina):
        for ligado in pedidos_ligados("os_oficina", numero):
            add(ligado.get("pedido"))
    for numero in _numeros_vinculo(os_next):
        for ligado in pedidos_ligados("codos", numero):
            add(ligado.get("pedido"))
    return numeros


def _total_pedidos(pedido: str = "", os_oficina: str = "", os_next: str = "") -> float | None:
    total = 0.0
    achou = False
    for numero in _pedidos_do_contexto(pedido, os_oficina, os_next):
        detalhe = detalhe_do_pedido(numero)
        valor = valor_banco(detalhe.get("valor_total")) if detalhe else 0.0
        if valor > 0.004:
            total = round(total + valor, 2)
            achou = True
    return total if achou else None


def _saldo_exibido(item: dict, titulos: list[dict], total: float | None) -> float:
    if item["quitado"] or item["saldo"] <= 0.004:
        return 0.0
    if total is None or total <= 0.004:
        return item["saldo"]
    soma_pago = round(sum(titulo["pago"] for titulo in titulos), 2)
    gap = round(max(0.0, total - soma_pago), 2)
    abertos = [titulo for titulo in titulos if not titulo["quitado"] and titulo["saldo"] > 0.004]
    if (
        len(abertos) == 1
        and abertos[0]["origem"] == item["origem"]
        and abertos[0]["id"] == item["id"]
        and gap > 0.004
        and item["saldo"] > gap + 0.004
        and item["pago"] <= 0.004
    ):
        return gap
    return item["saldo"]


def _quando_pago(item: dict) -> str:
    return data_br(item.get("data")) or "sem data"


def _linhas_cruzamento(titulos: list[dict], total: float | None, atual: dict | None) -> tuple[list[str], list[dict]]:
    linhas: list[str] = []
    refs: list[dict] = []
    vistos: set[tuple[str, int]] = set()

    def apontar(item: dict) -> None:
        chave = (item["origem"], item["id"])
        if chave not in vistos:
            vistos.add(chave)
            refs.append(
                {
                    "origem": item["origem"],
                    "id": item["id"],
                    "numero": item["numero"],
                    "quitado": item["quitado"],
                    "dias": dias_em_atraso(item.get("vencimento"), "Sim" if item["quitado"] else "Nao"),
                }
            )

    if atual and atual["pago"] > 0.004:
        linhas.append(f"Pago {brl(atual['pago'])} neste documento em {_quando_pago(atual)}.")
    for item in titulos:
        if atual and item["origem"] == atual["origem"] and item["id"] == atual["id"]:
            continue
        if item["pago"] > 0.004:
            linhas.append(
                f"Pago {brl(item['pago'])} no documento {item['numero']} em {_quando_pago(item)}."
            )
            apontar(item)
        saldo = _saldo_exibido(item, titulos, total)
        if saldo > 0.004:
            linhas.append(f"Restante {brl(saldo)} no documento {item['numero']}.")
            apontar(item)
    return linhas, refs


def _pago_aberto_titulos(titulos: list[dict], total: float | None) -> tuple[float, float]:
    pago = round(sum(item["pago"] for item in titulos), 2)
    aberto = round(sum(_saldo_exibido(item, titulos, total) for item in titulos), 2)
    return pago, aberto


def mostrar_pago_em_aberto(
    documento: str,
    *,
    pedido: str = "",
    os_oficina: str = "",
    os_next: str = "",
    os_top: str = "",
) -> None:
    try:
        cartoes: list[tuple[str, float | None, float | None, str]] = []
        vistos: set[str] = set()

        def registrar(rotulo: str, titulos: list[dict], total: float | None, nota: str = "") -> None:
            if not rotulo or rotulo in vistos:
                return
            vistos.add(rotulo)
            if not titulos:
                cartoes.append((rotulo, None, None, nota))
                return
            pago, aberto = _pago_aberto_titulos(titulos, total)
            cartoes.append((rotulo, pago, aberto, nota))

        pedidos = _numeros_vinculo(pedido)
        titulos_pedidos: list[dict] = []
        vistos_titulo: set[tuple[str, int]] = set()
        for numero in pedidos:
            for item in titulos_do_pedido(numero):
                chave = (item["origem"], item["id"])
                if chave not in vistos_titulo:
                    vistos_titulo.add(chave)
                    titulos_pedidos.append(item)
        total_pedidos = _total_pedidos(pedido)
        for numero in pedidos:
            registrar(f"Pedido {numero}", titulos_do_pedido(numero), _total_pedidos(numero))
        for numero in _numeros_vinculo(os_oficina):
            registrar(f"O.S. O. Integrada {numero}", titulos_da_os_oficina(numero), None)
        for numero in _numeros_vinculo(os_next):
            registrar(
                f"O.S. NeXT {numero}",
                titulos_pedidos,
                total_pedidos,
                "A baixa desta O.S. está nos documentos do pedido." if titulos_pedidos else "",
            )
        for numero in _numeros_vinculo(os_top):
            registrar(f"O.S. O. TOP {numero}", [], None, "Sem conta de baixa neste painel.")
    except Exception as exc:
        aviso = re.sub(r"postgres(?:ql)?://\S+", "", str(exc))
        st.caption(f"Não foi possível ler o pago e o em aberto. {aviso[:180]}")
        return
    if not cartoes:
        return
    doc = documento.strip()
    cartoes.sort(key=lambda item: (0 if item[0] == doc else 1, item[0]))
    st.markdown("**Pago e em aberto**")
    for inicio in range(0, len(cartoes), 3):
        fatia = cartoes[inicio : inicio + 3]
        colunas = st.columns(len(fatia), vertical_alignment="top")
        for coluna, (rotulo, pago, aberto, nota) in zip(colunas, fatia, strict=True):
            with coluna:
                pago_txt = "—" if pago is None else brl(pago)
                aberto_txt = "—" if aberto is None else brl(aberto)
                coluna_pago, coluna_aberto = st.columns(2)
                coluna_pago.metric(f"Pago · {rotulo}", pago_txt)
                coluna_aberto.metric(f"Em aberto · {rotulo}", aberto_txt)
                if pago is None:
                    st.caption(nota or "Sem conta de baixa neste painel.")
                elif nota:
                    st.caption(nota)


def _texto_cruzamento(linhas: list[str], refs: list[dict]) -> tuple[str, list[dict]]:
    if not linhas or not refs:
        return "", []
    return MARCA_CRUZAMENTO + "\n" + "\n".join(linhas), refs


def _contexto_titulo(linha: pd.Series, origem: str) -> tuple[str, str, str]:
    if origem == "next":
        pedido = numero_pedido_texto(texto_banco(linha.get("descricao")))
        detalhe = detalhe_do_pedido(pedido) if pedido else {}
        return pedido, _texto_detalhe(detalhe.get("os_oficina")), _texto_detalhe(detalhe.get("codos"))
    return "", _chave_numero(linha.get("os")), ""


def cruzamento_titulo(linha: pd.Series, origem: str) -> tuple[str, list[dict]]:
    try:
        if origem == "next" and _conta_a_pagar(linha):
            return "", []
        if origem == "oficina":
            tipo = str(linha.get("tipo") or "").strip().casefold()
            if tipo and tipo != "receita":
                return "", []
        pedido, os_oficina, os_next = _contexto_titulo(linha, origem)
        titulos = reunir_titulos(pedido, os_oficina, os_next)
        if len(titulos) < 2:
            return "", []
        atual = next(
            (item for item in titulos if item["origem"] == origem and item["id"] == int(linha["id"])),
            None,
        )
        if atual is None:
            return "", []
        total = _total_pedidos(pedido, os_oficina, os_next)
        linhas, refs = _linhas_cruzamento(titulos, total, atual)
        return _texto_cruzamento(linhas, refs)
    except Exception as exc:
        aviso = re.sub(r"postgres(?:ql)?://\S+", "", str(exc))
        st.caption(f"Não foi possível cruzar os documentos. {aviso[:180]}")
        return "", []


def cruzamento_grupo(pedido: str = "", os_oficina: str = "", os_next: str = "") -> tuple[str, list[dict]]:
    try:
        titulos = reunir_titulos(pedido, os_oficina, os_next)
        if len(titulos) < 2:
            return "", []
        total = _total_pedidos(pedido, os_oficina, os_next)
        linhas, refs = _linhas_cruzamento(titulos, total, None)
        return _texto_cruzamento(linhas, refs)
    except Exception as exc:
        aviso = re.sub(r"postgres(?:ql)?://\S+", "", str(exc))
        st.caption(f"Não foi possível cruzar os documentos. {aviso[:180]}")
        return "", []


def abrir_titulo_cruzado(origem: str, conta_id: int, quitado: bool) -> None:
    ver = bool(quitado)
    if origem == "oficina":
        st.session_state.next_baixa_id = None
        st.session_state.next_baixa_reabrir = False
        st.session_state.next_baixa_ver = False
        st.session_state.fin_baixa_id = int(conta_id)
        st.session_state.fin_baixa_reabrir = False
        st.session_state.fin_baixa_ver = ver
        st.session_state.fin_baixa_init = None
    else:
        st.session_state.fin_baixa_id = None
        st.session_state.fin_baixa_reabrir = False
        st.session_state.fin_baixa_ver = False
        st.session_state.next_baixa_id = int(conta_id)
        st.session_state.next_baixa_reabrir = False
        st.session_state.next_baixa_ver = ver
        st.session_state.next_baixa_init = None
    st.rerun()


def rotulo_botao_documento(item: dict) -> str:
    numero = item.get("numero") or item.get("id")
    if item.get("quitado"):
        return f"Documento {numero} (quitado)"
    dias = item.get("dias")
    if isinstance(dias, int) and dias > 0:
        prazo = "1 dia vencido" if dias == 1 else f"{dias} dias vencidos"
        return f"Documento {numero} (aberto - {prazo})"
    return f"Documento {numero} (aberto)"


def mostrar_botoes_cruzamento(refs: list[dict], chave: str) -> None:
    for item in refs:
        aberto = not bool(item.get("quitado"))
        if st.button(
            rotulo_botao_documento(item),
            key=f"cruzbtn_{chave}_{item['origem']}_{item['id']}_{'aberto' if aberto else 'quitado'}",
            width="stretch",
        ):
            abrir_titulo_cruzado(item["origem"], int(item["id"]), bool(item["quitado"]))


def mostrar_obs_documentos(
    chave_obs: str,
    refs: list[dict],
    chave_btn: str,
    *,
    liberado: bool,
    altura: int,
    somente_leitura: bool,
) -> None:
    if refs:
        esquerda, direita = st.columns([3, 1.4], vertical_alignment="top")
        with esquerda:
            _widget_obs(chave_obs, liberado, altura, somente_leitura)
        with direita:
            st.markdown("**Documentos**")
            mostrar_botoes_cruzamento(refs, chave_btn)
        return
    _widget_obs(chave_obs, liberado, altura, somente_leitura)


def _widget_obs(chave_obs: str, liberado: bool, altura: int, somente_leitura: bool) -> None:
    if somente_leitura:
        st.text_area(
            "Obs",
            value=texto_banco(st.session_state.get(chave_obs)),
            height=altura,
            disabled=True,
            key=f"leitura_{chave_obs}",
        )
        return
    st.text_area("Obs", key=chave_obs, height=altura, disabled=not liberado)


def mostrar_dialogo_baixa() -> bool:
    if st.session_state.get("fin_baixa_id"):
        dialogo_baixa()
        return True
    if st.session_state.get("next_baixa_id"):
        dialogo_baixa_next()
        return True
    return False


def conta_baixa_os_next(numero: str) -> dict | None:
    chave = _chave_numero(numero)
    if not chave:
        return None
    frame = query(
        """
        SELECT id, quitado, valor_liquido, vencimento
        FROM next_lancamento
        WHERE tipo = 'receber'
          AND ltrim(trim(COALESCE(codigo, '')), '0') = ?
        ORDER BY id
        """,
        (chave,),
    )
    return _conta_do_documento(frame, "valor_liquido", None)


def valor_os_next(numero: str) -> float | None:
    chave = _chave_numero(numero)
    if not chave:
        return None
    total = scalar(
        "SELECT total FROM next_os WHERE ltrim(trim(COALESCE(codigo, '')), '0') = ?",
        (chave,),
    )
    return _numero_documento(total)


def _abrir_lancamento_por_indice(indice: int) -> None:
    ids = list(st.session_state.get("nx_ids_lancamento") or [])
    modos = list(st.session_state.get("nx_modo_lancamento") or [])
    pedidos = list(st.session_state.get("nx_pedidos_lancamento") or [])
    oficinas = list(st.session_state.get("nx_os_oficina_lancamento") or [])
    proximas = list(st.session_state.get("nx_os_next_lancamento") or [])
    if not isinstance(indice, int) or not 0 <= indice < len(ids):
        return
    tipo_grade = "pagar" if st.session_state.get("nx_visualizar") == "Contas a pagar" else "receber"
    st.session_state.nx_celula_vista = (f"nx_grade_lancamento_{tipo_grade}", indice, "Documento")
    st.session_state.nx_baixa_origem = "painel"
    pedido = pedidos[indice] if indice < len(pedidos) else ""
    oficina = oficinas[indice] if indice < len(oficinas) else ""
    proxima = proximas[indice] if indice < len(proximas) else ""
    ver = indice < len(modos) and modos[indice] == "ver"
    if not ver and _numeros_vinculo(pedido) and (_numeros_vinculo(oficina) or _numeros_vinculo(proxima)):
        st.session_state.nx_baixa_docs = {
            "pedido": pedido,
            "os_oficina": oficina,
            "os_next": proxima,
        }
        st.session_state.next_baixa_id = None
        st.session_state.fin_baixa_id = None
        _limpar_selecao_grades()
        return
    st.session_state.nx_baixa_docs = None
    abrir_baixa_next(int(ids[indice]), False, ver, "painel")


def click_lancamento_grade() -> None:
    click = st.session_state.get("nx_click_lancamento")
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    _abrir_lancamento_por_indice(indice)


def fechar_baixa_documentos() -> None:
    st.session_state.nx_baixa_docs = None


def _alternar_marca(chave_lista: str, valor) -> None:
    atual = list(st.session_state.get(chave_lista) or [])
    if valor in atual:
        atual = [item for item in atual if item != valor]
    else:
        atual.append(valor)
    st.session_state[chave_lista] = atual


def _alternar_marca_linha(indice: int, coluna: str) -> None:
    if coluna == "Marcar":
        ids = list(st.session_state.get("nx_ids_lancamento") or [])
        modos = list(st.session_state.get("nx_modo_lancamento") or [])
        if not isinstance(indice, int) or not 0 <= indice < len(ids):
            return
        if indice < len(modos) and modos[indice] == "ver":
            return
        _alternar_marca("nx_lote_marcados", int(ids[indice]))
        return
    if coluna != "Marcar O.S.":
        return
    grupos = list(st.session_state.get("nx_os_aberta_lancamento") or [])
    if not isinstance(indice, int) or not 0 <= indice < len(grupos):
        return
    chaves = list(grupos[indice] or [])
    if not chaves:
        return
    atuais = {str(valor) for valor in (st.session_state.get("nx_lote_os") or [])}
    if all(chave in atuais for chave in chaves):
        st.session_state.nx_lote_os = [valor for valor in atuais if valor not in chaves]
    else:
        st.session_state.nx_lote_os = list(atuais | set(chaves))


def _abrir_lote_receber() -> None:
    ids = list(st.session_state.get("nx_ids_lancamento") or [])
    modos = list(st.session_state.get("nx_modo_lancamento") or [])
    abertos = {
        int(ids[indice])
        for indice, modo in enumerate(modos)
        if modo != "ver" and indice < len(ids)
    }
    escolhidos: list[int] = []
    for valor in st.session_state.get("nx_lote_marcados") or []:
        conta_id = int(valor)
        if conta_id in abertos and conta_id not in escolhidos:
            escolhidos.append(conta_id)
    visiveis = {
        chave
        for grupo in (st.session_state.get("nx_os_aberta_lancamento") or [])
        for chave in (grupo or [])
    }
    ordens: list[str] = []
    for valor in st.session_state.get("nx_lote_os") or []:
        chave = str(valor)
        if chave in visiveis and chave not in ordens:
            ordens.append(chave)
    if not escolhidos and not ordens:
        st.session_state.nx_lote_aviso = "Marque o documento ou a O.S. em aberto. Conta quitada não entra na baixa em lote."
        return
    st.session_state.nx_lote_aviso = None
    st.session_state.nx_lote_ignorados = 0
    st.session_state.nx_baixa_lote = escolhidos
    st.session_state.nx_baixa_lote_os = ordens
    st.session_state.nx_lote_quando = date.today()
    st.session_state.nx_lote_encargos = False
    st.session_state.nx_baixa_docs = None
    st.session_state.next_baixa_id = None
    _limpar_selecao_grades()


def fechar_baixa_lote() -> None:
    st.session_state.nx_baixa_lote = None
    st.session_state.nx_baixa_lote_os = None
    st.session_state.nx_lote_ignorados = 0
    st.session_state.pop("nx_lote_quando", None)
    st.session_state.pop("nx_lote_encargos", None)


def _contas_do_lote(ids: list[int]) -> pd.DataFrame:
    if not ids:
        return pd.DataFrame()
    marcas = ", ".join("?" for _ in ids)
    return query(
        f"""
        SELECT id, codigo, nome, vencimento, quitado,
               COALESCE(valor_liquido, 0) AS valor,
               COALESCE(valor_pago, 0) AS valor_pago,
               data_pagamento AS dt_pagamento,
               obs_conta, tipo
        FROM next_lancamento
        WHERE tipo = 'receber' AND id IN ({marcas})
        ORDER BY vencimento NULLS LAST, codigo
        """,
        tuple(int(valor) for valor in ids),
    )


def _encargos_do_saldo(saldo: float, vencimento, quando: date, encargos: bool) -> tuple[float, float]:
    if not encargos:
        return 0.0, 0.0
    return encargos_legais(saldo, dias_em_atraso(vencimento, "Nao", quando))


def _linha_os_lote(chave: str) -> dict | None:
    origem, _, numero = str(chave).partition(":")
    if origem == "oficina":
        codigo = numero_os(numero)
        if codigo is None:
            return None
        conta = conta_baixa_os(codigo, None)
        if not conta or str(conta.get("quitado") or "").strip().casefold() == "sim":
            return None
        frame = query(
            """
            SELECT id, nome, os, vencimento,
                   COALESCE(valor, 0) AS valor,
                   COALESCE(valor_pago, 0) AS valor_pago,
                   quitado, obs_conta, dt_pagamento
            FROM oficina_financeiro
            WHERE id = ?
            """,
            (int(conta["id"]),),
        )
        if frame.empty:
            return None
        linha = frame.iloc[0]
        return {
            "origem": "oficina",
            "id": int(linha["id"]),
            "codigo": f"O.S. {numero}",
            "cliente": texto_limpo(linha["nome"]) or "—",
            "vencimento": linha["vencimento"],
            "valor": linha["valor"],
            "valor_pago": linha["valor_pago"],
            "obs_conta": linha["obs_conta"],
            "dt_pagamento": linha["dt_pagamento"],
        }
    if origem != "next":
        return None
    conta = conta_baixa_os_next(numero)
    if not conta or str(conta.get("quitado") or "").strip().casefold() == "sim":
        return None
    linha = buscar_next(int(conta["id"]))
    if linha is None:
        return None
    return {
        "origem": "next",
        "id": int(linha["id"]),
        "codigo": f"O.S. NeXT {numero}",
        "cliente": texto_limpo(linha["nome"]) or "—",
        "vencimento": linha["vencimento"],
        "valor": linha["valor"],
        "valor_pago": linha["valor_pago"],
        "obs_conta": linha["obs_conta"],
        "dt_pagamento": linha["dt_pagamento"],
    }


def _previa_lote(ids: list[int], ordens: list[str], quando: date, encargos: bool) -> list[dict]:
    itens = []
    vistos = set()
    contas = _contas_do_lote(ids)
    if not contas.empty:
        for linha in contas.to_dict("records"):
            if str(linha.get("quitado") or "").strip().casefold() == "sim":
                continue
            saldo = round(max(0.0, valor_banco(linha["valor"]) - valor_banco(linha["valor_pago"])), 2)
            juros, multa = _encargos_do_saldo(saldo, linha["vencimento"], quando, encargos)
            itens.append(
                {
                    "origem": "next",
                    "id": int(linha["id"]),
                    "codigo": texto_limpo(linha.get("codigo")) or "—",
                    "cliente": texto_limpo(linha.get("nome")) or "—",
                    "vencimento": linha["vencimento"],
                    "valor_pago": linha["valor_pago"],
                    "obs_conta": linha.get("obs_conta"),
                    "dt_pagamento": linha.get("dt_pagamento"),
                    "saldo": saldo,
                    "juros": juros,
                    "multa": multa,
                }
            )
            vistos.add(int(linha["id"]))
    for chave in ordens:
        linha = _linha_os_lote(chave)
        if linha is None:
            continue
        if linha["origem"] == "next" and int(linha["id"]) in vistos:
            continue
        saldo = round(max(0.0, valor_banco(linha["valor"]) - valor_banco(linha["valor_pago"])), 2)
        juros, multa = _encargos_do_saldo(saldo, linha["vencimento"], quando, encargos)
        itens.append({**linha, "saldo": saldo, "juros": juros, "multa": multa})
        if linha["origem"] == "next":
            vistos.add(int(linha["id"]))
    return itens


def _salvar_lote_receber(ids: list[int]) -> None:
    quando = data_iso(st.session_state.get("nx_lote_quando"))
    if quando is None:
        st.error("Informe a data do pagamento.")
        return
    encargos = bool(st.session_state.get("nx_lote_encargos"))
    ordens = [str(valor) for valor in (st.session_state.get("nx_baixa_lote_os") or [])]
    itens = _previa_lote(ids, ordens, quando, encargos)
    if not itens:
        st.error("Nenhuma conta em aberto para baixar.")
        return
    for item in itens:
        pago_desta = round(item["saldo"] + item["juros"] + item["multa"], 2)
        pago_total = round(valor_banco(item["valor_pago"]) + pago_desta, 2)
        obs = obs_com_novo_pagamento(
            sem_cruzamento(texto_banco(item.get("obs_conta"))),
            ja_pago=valor_banco(item["valor_pago"]),
            data_anterior=data_iso(item.get("dt_pagamento")),
            pago_desta=pago_desta,
            data_nova=quando,
            quitar=True,
            reabrir=False,
        )
        if item["origem"] == "oficina":
            gravar_conta_baixa(
                int(item["id"]),
                pago=pago_total,
                juros=item["juros"],
                multa=item["multa"],
                quando=quando,
                obs=obs,
                quitar=True,
            )
        else:
            gravar_next_baixa(
                int(item["id"]),
                pago=pago_total,
                juros=item["juros"],
                multa=item["multa"],
                quando=quando,
                obs=obs,
                quitar=True,
            )
    st.session_state.next_baixa_aviso = len(itens)
    st.session_state.next_baixa_aviso_texto = (
        f"Baixa de {inteiro(len(itens))} documento(s) registrada em {data_br(quando)}."
    )
    gravados = {int(item["id"]) for item in itens if item["origem"] == "next"}
    st.session_state.nx_lote_marcados = [
        int(valor)
        for valor in (st.session_state.get("nx_lote_marcados") or [])
        if int(valor) not in gravados
    ]
    st.session_state.nx_lote_os = [
        str(valor)
        for valor in (st.session_state.get("nx_lote_os") or [])
        if str(valor) not in set(ordens)
    ]
    fechar_baixa_lote()
    st.cache_data.clear()
    st.rerun()


@st.dialog("Baixa dos selecionados", width="large", on_dismiss=fechar_baixa_lote)
def dialogo_baixa_lote() -> None:
    ids = [int(valor) for valor in (st.session_state.get("nx_baixa_lote") or [])]
    ordens = [str(valor) for valor in (st.session_state.get("nx_baixa_lote_os") or [])]
    if not ids and not ordens:
        return
    quando = data_iso(st.session_state.get("nx_lote_quando")) or date.today()
    encargos = bool(st.session_state.get("nx_lote_encargos"))
    itens = _previa_lote(ids, ordens, quando, encargos)
    if not itens:
        st.info("Os documentos marcados já estão quitados.")
        return
    total = round(sum(item["saldo"] + item["juros"] + item["multa"] for item in itens), 2)
    st.caption(
        f"{inteiro(len(itens))} documento(s) em aberto. "
        f"O pagamento quita o saldo de cada um em {data_br(quando)}."
    )
    data_col, encargos_col = st.columns([1, 1.4], vertical_alignment="bottom")
    data_col.date_input("Data do pagamento", format="DD/MM/YYYY", key="nx_lote_quando")
    encargos_col.checkbox(
        "Aplicar juros e multa previstos em lei",
        key="nx_lote_encargos",
        help="Multa de 2% e juros de 1% ao mês, proporcionais aos dias até a data do pagamento.",
    )
    visivel = pd.DataFrame(
        {
            "Documento": [item["codigo"] for item in itens],
            "Cliente": [item["cliente"] for item in itens],
            "Vencimento": [data_br(item["vencimento"]) or "—" for item in itens],
            "Saldo": [item["saldo"] for item in itens],
            "Juros": [item["juros"] for item in itens],
            "Multa": [item["multa"] for item in itens],
        }
    )
    st.dataframe(
        visivel,
        width="stretch",
        hide_index=True,
        height=min(420, 48 + 36 * len(visivel)),
        column_config={
            "Saldo": st.column_config.NumberColumn("Saldo", format="R$ %.2f"),
            "Juros": st.column_config.NumberColumn("Juros", format="R$ %.2f"),
            "Multa": st.column_config.NumberColumn("Multa", format="R$ %.2f"),
        },
        alt="Documentos selecionados para baixa",
    )
    st.metric("Total desta baixa", brl(total))
    if st.button("Confirmar baixa", type="primary", width="stretch", key="nx_confirmar_lote"):
        _salvar_lote_receber(ids)


def _abrir_baixa_escolhida(origem: str, conta_id: int, quitado: bool) -> None:
    st.session_state.nx_baixa_docs = None
    if origem == "oficina":
        abrir_baixa(int(conta_id), ver=quitado)
    else:
        abrir_baixa_next(int(conta_id), ver=quitado)
    st.rerun()


def _cartao_baixa_pedido(pedido: str) -> None:
    valor = valor_documento_pedido(pedido)
    conta = conta_baixa_pedido(pedido, valor)
    st.metric(f"Pedido {pedido}", brl(valor) if valor is not None else "—")
    if not conta:
        st.caption("Sem conta de baixa deste pedido.")
        return
    quitado = str(conta["quitado"] or "").strip().casefold() == "sim"
    st.caption("Quitado" if quitado else "Em aberto")
    if st.button("Baixa do pedido", type="primary", key=f"par_ped_{pedido}", width="stretch"):
        _abrir_baixa_escolhida("next", int(conta["id"]), quitado)


def _cartao_baixa_os(numero: str, oficina: bool) -> None:
    if oficina:
        codigo = numero_os(numero)
        valor = valor_documento_os(codigo) if codigo is not None else None
        conta = conta_baixa_os(codigo, valor) if codigo is not None else None
        titulo = f"O.S. {numero}"
        origem = "oficina"
    else:
        valor = valor_os_next(numero)
        conta = conta_baixa_os_next(numero)
        titulo = f"O.S. NeXT {numero}"
        origem = "next"
    st.metric(titulo, brl(valor) if valor is not None else "—")
    if not conta:
        st.caption("Sem conta de baixa desta O.S.")
        return
    quitado = str(conta["quitado"] or "").strip().casefold() == "sim"
    st.caption("Quitado" if quitado else "Em aberto")
    if st.button("Baixa da O.S.", type="primary", key=f"par_os_{origem}_{numero}", width="stretch"):
        _abrir_baixa_escolhida(origem, int(conta["id"]), quitado)


@st.dialog("Baixa dos documentos", width="large", on_dismiss=fechar_baixa_documentos)
def dialogo_baixa_documentos() -> None:
    dados = st.session_state.get("nx_baixa_docs") or {}
    pedidos = _numeros_vinculo(dados.get("pedido"))
    oficinas = _numeros_vinculo(dados.get("os_oficina"))
    proximas = _numeros_vinculo(dados.get("os_next"))
    st.caption("Pedido e O.S. têm baixas separadas. Só o documento quitado sai do topo da lista.")
    cartoes = [("pedido", numero) for numero in pedidos]
    cartoes += [("oficina", numero) for numero in oficinas]
    cartoes += [("next", numero) for numero in proximas]
    if not cartoes:
        st.info("Não há pedido nem O.S. nesta linha.")
        return
    colunas = st.columns(len(cartoes))
    for coluna, (tipo, numero) in zip(colunas, cartoes, strict=True):
        with coluna:
            if tipo == "pedido":
                _cartao_baixa_pedido(numero)
            else:
                _cartao_baixa_os(numero, tipo == "oficina")


def click_abrir_pessoa() -> None:
    papel = st.session_state.get("nx_pessoa_papel") or "cliente"
    click = st.session_state.get(f"nx_click_pessoa_{papel}")
    nomes = list(st.session_state.get(f"nx_nomes_pessoa_{papel}") or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int) and 0 <= indice < len(nomes):
        st.session_state.nx_pessoa_aberta = nomes[indice]
        st.session_state.nx_pessoa_papel_aberta = papel
        st.session_state.cruz_ver_cliente = f"cad:{nomes[indice]}"


def click_abrir_os_aberta() -> None:
    click = st.session_state.get("nx_click_os_aberta")
    ids = list(st.session_state.get("nx_ids_os_aberta") or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int) and 0 <= indice < len(ids):
        st.session_state.cruz_lista = "os"
        st.session_state.cruz_doc_tipo = "os"
        st.session_state.cruz_doc_id = str(ids[indice])


def titulo_central(texto: str) -> None:
    st.markdown(
        "<h3 style='text-align:center;margin:0.15rem 0 0.45rem'>"
        f"{html.escape(texto)}</h3>",
        unsafe_allow_html=True,
    )


def nome_lista_next(tipo: str, vencida: bool) -> str:
    if tipo == "pagar":
        return "Contas a pagar vencidas" if vencida else "Contas a pagar a vencer"
    return "Contas a receber vencidas" if vencida else "Contas a vencer não vencidas"


_MESES_PT = (
    "Janeiro",
    "Fevereiro",
    "Março",
    "Abril",
    "Maio",
    "Junho",
    "Julho",
    "Agosto",
    "Setembro",
    "Outubro",
    "Novembro",
    "Dezembro",
)


def grupos_a_vencer_por_mes(contas: pd.DataFrame) -> list[tuple[str, str, pd.DataFrame]]:
    if contas.empty:
        return []
    quando = pd.to_datetime(contas["vencimento"], errors="coerce")
    grupos: list[tuple[str, str, pd.DataFrame]] = []
    com_data = contas.loc[quando.notna()]
    meses = pd.to_datetime(com_data["vencimento"], errors="coerce").dt.to_period("M")
    for periodo in sorted(meses.unique(), key=lambda item: (item.year, item.month)):
        titulo = f"{_MESES_PT[periodo.month - 1]}/{periodo.year}"
        grupos.append((f"{periodo.year:04d}{periodo.month:02d}", titulo, com_data.loc[meses == periodo]))
    sem_data = contas.loc[quando.isna()]
    if not sem_data.empty:
        grupos.append(("sem", "Sem vencimento", sem_data))
    return grupos


def _contas_com_divida(contas: pd.DataFrame) -> pd.DataFrame:
    if contas.empty:
        return contas
    trabalho = contas.copy()
    if "cliente" not in trabalho.columns:
        trabalho["cliente"] = trabalho.get("descricao", "")
    trabalho["cliente"] = trabalho["cliente"].map(lambda valor: texto_limpo(valor) or "Sem identificação")
    trabalho["chave"] = trabalho["cliente"].map(sem_acento)
    vencimento = pd.to_datetime(trabalho["vencimento"], errors="coerce")
    trabalho["eh_vencida"] = vencimento.notna() & (vencimento < pd.Timestamp(date.today()))
    trabalho["divida"] = [
        valor_divida_exibida(valor, pago)
        for valor, pago in zip(trabalho["valor"], trabalho["valor_pago"], strict=True)
    ]
    return trabalho


def abrir_notas_cliente() -> None:
    click = st.session_state.get("nx_cli_click")
    if click is None:
        return
    ordem = list(st.session_state.get("nx_cli_ordem") or [])
    rotulos = list(st.session_state.get("nx_cli_rotulos") or [])
    nomes = list(st.session_state.get("nx_cli_nomes") or [])
    try:
        rotulo = click.label
        indice = click.row
    except AttributeError:
        rotulo = click["label"]
        indice = click["row"]
    escolhido = None
    if isinstance(rotulo, str) and rotulos.count(rotulo) == 1:
        escolhido = rotulos.index(rotulo)
    elif isinstance(indice, int) and 0 <= indice < len(ordem):
        escolhido = indice
    if escolhido is None:
        return
    st.session_state.nx_cli_cliente = ordem[escolhido]
    st.session_state.nx_cli_nome = nomes[escolhido] if escolhido < len(nomes) else ordem[escolhido]


def fechar_notas_cliente() -> None:
    st.session_state.nx_cli_cliente = None
    st.session_state.nx_cli_nome = None


@st.dialog("Notas em aberto", width="large", on_dismiss=fechar_notas_cliente)
def dialogo_notas_cliente() -> None:
    chave = st.session_state.get("nx_cli_cliente")
    base = st.session_state.get("nx_notas_base")
    if not chave or base is None or getattr(base, "empty", True):
        return
    nome = st.session_state.get("nx_cli_nome") or chave
    linhas = base[base["chave"] == chave].copy()
    st.subheader(nome)
    if linhas.empty:
        st.info("Este cliente não tem notas em aberto.")
        return
    vencido = float(linhas.loc[linhas["eh_vencida"], "divida"].sum())
    a_vencer = float(linhas.loc[~linhas["eh_vencida"], "divida"].sum())
    st.caption(
        f"{inteiro(len(linhas))} notas em aberto. "
        f"Vencidas: {brl(vencido)}. A vencer: {brl(a_vencer)}."
    )
    if st.session_state.get("otop_numero"):
        st.info(mensagem_os_top(str(st.session_state.otop_numero)))
        botao_oficina_top("link_os_top_notas")
    st.session_state.nx_ids_notas = [int(valor) for valor in linhas["id"].tolist()]
    descricoes = (
        linhas["descricao"].map(lambda valor: texto_limpo(valor) or "—")
        if "descricao" in linhas.columns
        else pd.Series(["—"] * len(linhas), index=linhas.index)
    )
    pedidos = [numero_pedido_texto(valor) for valor in descricoes.tolist()]
    os_next, os_oficina, os_top = rotulos_os_pedido(pedidos)
    st.session_state.nx_pedidos_notas = pedidos
    st.session_state.nx_os_next_notas = os_next
    st.session_state.nx_os_oficina_notas = os_oficina
    st.session_state.nx_os_top_notas = os_top
    mapa_pedidos_notas = mapa_total_pedidos(pedidos)
    mapa_os = mapa_aberto_os_oficina(os_oficina)
    grupos_pedido = [_linhas_numero(pedido, mapa_pedidos_notas, "PV") for pedido in pedidos]
    grupos_os = [
        _linhas_os(proximo, oficina, topo, mapa_os)
        for proximo, oficina, topo in zip(os_next, os_oficina, os_top, strict=True)
    ]
    pedidos_tela, os_tela, altura_linha = preparar_cartoes(grupos_pedido, grupos_os)
    mostrar_aviso_os_top("notas")
    visivel = pd.DataFrame(
        {
            "Código": linhas["codigo"].map(lambda valor: texto_limpo(valor) or "—"),
            "Descrição": descricoes,
            "Vencimento": linhas["vencimento"].map(lambda valor: data_br(valor) or "—"),
            "Situação": ["Vencida" if flag else "A vencer" for flag in linhas["eh_vencida"]],
            "Valor da dívida": linhas["divida"],
            "Pedido": pedidos_tela,
            "O.S.": os_tela,
            "Baixar": ["Baixar"] * len(linhas),
        }
    )
    chave_grade = "nx_grade_notas"
    clique_rotulo = _celula_da_grade(chave_grade)
    mostrar_planilha(
        visivel,
        width="stretch",
        hide_index=True,
        height=min(420, max(160, 48 + len(visivel) * 35)),
        row_height=altura_linha,
        key=chave_grade,
        on_select="rerun",
        selection_mode="single-cell",
        column_config={
            "Código": st.column_config.TextColumn("Código", width="small"),
            "Descrição": st.column_config.TextColumn("Descrição", width=160),
            "Vencimento": st.column_config.TextColumn("Vencimento", width="small"),
            "Situação": st.column_config.TextColumn("Situação", width="small"),
            "Valor da dívida": st.column_config.NumberColumn("Valor da dívida", format="R$ %.2f", width="small"),
            "Pedido": coluna_rotulo(
                "Pedido",
                _LARGURA_PEDIDO,
                "Clique para abrir o pedido. O número fica em cima e o valor em aberto embaixo.",
            ),
            "O.S.": coluna_rotulo(
                "O.S.",
                _LARGURA_OS,
                "Nome em cima e código embaixo. Clique para abrir a O.S.",
            ),
            "Baixar": st.column_config.ButtonColumn(
                "Baixar",
                type="primary",
                width="small",
                on_click=click_baixar_notas,
                key="nx_click_baixar_notas",
            ),
        },
        alt=f"Notas em aberto de {nome}",
    )
    if clique_rotulo:
        _despachar_clique_grade(
            clique_rotulo[0],
            clique_rotulo[1],
            ids=list(st.session_state.get("nx_ids_notas") or []),
            pedidos=pedidos,
            os_next=os_next,
            os_oficina=os_oficina,
            os_top=os_top,
            fechar_notas=True,
        )


def mostrar_totais_cliente(contas: pd.DataFrame) -> None:
    trabalho = _contas_com_divida(contas)
    st.session_state.nx_notas_base = trabalho
    if trabalho.empty:
        st.info("Nenhuma conta em aberto para esse cliente.")
        return
    trabalho = trabalho.copy()
    trabalho["vencido"] = trabalho["divida"].where(trabalho["eh_vencida"], 0.0)
    trabalho["a_vencer"] = trabalho["divida"].where(~trabalho["eh_vencida"], 0.0)
    resumo = (
        trabalho.groupby("chave", as_index=False)
        .agg(
            cliente=("cliente", nome_do_grupo),
            vencido=("vencido", "sum"),
            a_vencer=("a_vencer", "sum"),
            notas=("id", "count"),
        )
        .sort_values(["vencido", "a_vencer", "cliente"], ascending=[False, False, True])
    )
    t1, t2 = st.columns(2)
    t1.metric("Valor vencido", brl(resumo["vencido"].sum()))
    t2.metric("Valor a vencer", brl(resumo["a_vencer"].sum()))
    grade = resumo[["cliente", "vencido", "a_vencer"]].copy()
    rotulos = [f"{int(qtd)} notas" for qtd in resumo["notas"]]
    grade["notas"] = rotulos
    def cor_cliente(linha):
        tinta = VERMELHO if valor_banco(linha["vencido"]) > 0 else AZUL
        return ["" if coluna == "notas" else tinta for coluna in linha.index]

    grade_pagina = pagina_tabela(grade, "next_totais_cliente")
    indices_pagina = grade_pagina.index
    st.session_state.nx_cli_ordem = resumo.loc[indices_pagina, "chave"].tolist()
    st.session_state.nx_cli_rotulos = grade_pagina["notas"].tolist()
    st.session_state.nx_cli_nomes = resumo.loc[indices_pagina, "cliente"].tolist()
    mostrar_planilha(
        grade_pagina.style.apply(cor_cliente, axis=1),
        width="stretch",
        hide_index=True,
        height=min(420, max(160, 48 + len(grade) * 35)),
        column_config={
            "cliente": st.column_config.TextColumn("Cliente", width="medium"),
            "vencido": st.column_config.NumberColumn("Vencidas", format="R$ %.2f", width="small"),
            "a_vencer": st.column_config.NumberColumn("A vencer", format="R$ %.2f", width="small"),
            "notas": st.column_config.ButtonColumn(
                "Notas em aberto",
                type="primary",
                width="small",
                help="Quantidade de notas em aberto e o valor de cada uma",
                on_click=abrir_notas_cliente,
                key="nx_cli_click",
            ),
        },
        alt="Totais do cliente em contas vencidas e a vencer",
    )
    if st.session_state.get("nx_cli_cliente"):
        dialogo_notas_cliente()


def listar_next_abertas(
    contas: pd.DataFrame,
    *,
    chave_ids: str,
    chave_click: str,
    ao_clicar,
    alt: str,
    vermelho: bool = False,
    mostrar_dias: bool = True,
    mostrar_vinculo: bool = False,
    mostrar_excluir: bool = False,
    tipo: str = "receber",
) -> None:
    st.session_state[chave_ids] = [int(valor) for valor in contas["id"].tolist()]
    chave_pedido = f"{chave_ids}_pedidos"
    chave_pedido_click = f"{chave_ids}_pedido_click"
    pedidos = [numero_pedido_texto(valor) for valor in contas["descricao"].tolist()]
    st.session_state[chave_pedido] = pedidos
    os_next: list[str] = []
    os_oficina: list[str] = []
    os_top: list[str] = []
    if mostrar_vinculo:
        os_next, os_oficina, os_top = rotulos_os_pedido(pedidos)
        st.session_state[f"{chave_ids}_os_next"] = os_next
        st.session_state[f"{chave_ids}_os_oficina"] = os_oficina
        st.session_state[f"{chave_ids}_os_top"] = os_top
    mapa_pedido = mapa_total_pedidos(pedidos)
    mapa_os = mapa_aberto_os_oficina(os_oficina) if os_oficina else {}
    leve = len(contas) > LIMITE_GRADE_IMAGEM
    altura_linha = 36 if leve else ALTURA_LINHA_ROTULO
    if leve:
        pedidos_tela = com_uma_linha(pedidos, mapa_pedido, "PV")
    else:
        grupos_pedido = [_linhas_numero(pedido, mapa_pedido, "PV") for pedido in pedidos]
        grupos_os = [
            _linhas_os(proximo, oficina, topo, mapa_os)
            for proximo, oficina, topo in zip(os_next, os_oficina, os_top, strict=True)
        ] if mostrar_vinculo else []
        pedidos_tela, os_tela, altura_linha = preparar_cartoes(grupos_pedido, grupos_os)
    if leve and mostrar_vinculo:
        os_tela = celulas_os(os_next, os_oficina, os_top, mapa_os)
    elif not mostrar_vinculo:
        os_tela = []
    notas_lista = [texto or "—" for texto in serie_notas_lancamento(contas, tipo)]
    colunas = {
        "Código": contas["codigo"].map(lambda valor: texto_limpo(valor) or "—"),
        "Descrição": contas["descricao"].map(lambda valor: texto_limpo(valor) or "—"),
        "Notas": notas_lista,
        "Vencimento": contas["vencimento"].map(lambda valor: data_br(valor) or "—"),
        "Valor da dívida": [
            valor_divida_exibida(valor, pago, juros, multa)
            for valor, pago, juros, multa in zip(
                contas["valor"],
                contas["valor_pago"],
                contas["juros"] if "juros" in contas.columns else [0] * len(contas),
                contas["multa"] if "multa" in contas.columns else [0] * len(contas),
                strict=True,
            )
        ],
        "Pedido": _sem_vazio(pedidos_tela) if leve else pedidos_tela,
        "Baixar": ["Baixar"] * len(contas),
    }
    if mostrar_vinculo:
        colunas["O.S."] = os_tela
        baixar = colunas.pop("Baixar")
        colunas["Baixar"] = baixar
    if mostrar_dias:
        colunas = {
            "Código": colunas["Código"],
            "Descrição": colunas["Descrição"],
            "Notas": colunas["Notas"],
            "Vencimento": colunas["Vencimento"],
            "Dias vencidos": [
                dias_em_atraso(vencimento, quitado)
                for vencimento, quitado in zip(contas["vencimento"], contas["quitado"], strict=True)
            ],
            "Valor da dívida": colunas["Valor da dívida"],
            "Pedido": colunas["Pedido"],
            "Baixar": colunas["Baixar"],
        }
        if mostrar_vinculo:
            colunas = {
                **{chave: colunas[chave] for chave in list(colunas) if chave not in {"Baixar", "O.S."}},
                "O.S.": os_tela,
                "Baixar": colunas["Baixar"],
            }
    if mostrar_excluir and usuario_admin():
        colunas["Excluir"] = ["Excluir"] * len(contas)
    visivel = pd.DataFrame(colunas)
    exceto = {"Baixar", "Pedido", "O.S.", "Excluir"}
    os_em_lista = "O.S." in visivel.columns and any(isinstance(valor, list) for valor in visivel["O.S."])
    if leve or os_em_lista:
        tabela = visivel
    elif mostrar_dias and "Dias vencidos" in visivel.columns:
        tabela = pintar_dias_vencidos(visivel, "Dias vencidos", exceto, VERMELHO if vermelho else "")
    elif vermelho:
        tabela = pintar_faixa(visivel, VERMELHO, exceto)
    else:
        tabela = visivel
    config = {
        "Código": st.column_config.TextColumn("Código", width="small"),
        "Descrição": st.column_config.TextColumn("Descrição", width=160),
        "Notas": st.column_config.TextColumn(
            "Notas",
            width=170,
            help="NF-e de produto ou NFS-e de serviço vinculada ao documento.",
        ),
        "Vencimento": st.column_config.TextColumn("Vencimento", width="small"),
        "Valor da dívida": st.column_config.NumberColumn("Valor da dívida", format="R$ %.2f", width="small"),
        "Pedido": coluna_numero(
            leve,
            "Pedido",
            _LARGURA_PEDIDO,
            "Clique para abrir o pedido. O valor é o total do pedido.",
            _clique_pedido(chave_pedido, chave_pedido_click),
            chave_pedido_click,
        ),
        "Baixar": st.column_config.ButtonColumn(
            "Baixar",
            type="primary",
            width="small",
            on_click=ao_clicar,
            key=chave_click,
        ),
    }
    if mostrar_excluir and usuario_admin() and "Excluir" in visivel.columns:
        config["Excluir"] = st.column_config.ButtonColumn(
            "Excluir",
            width="small",
            help="Exclui este documento de contas a pagar. Somente o administrador.",
            on_click=_clique_excluir_pagar(chave_ids, f"{chave_ids}_excluir"),
            key=f"{chave_ids}_excluir",
        )
    if mostrar_vinculo and not leve:
        config["O.S."] = coluna_rotulo(
            "O.S.",
            _LARGURA_OS,
            "Nome em cima e código embaixo. Clique para abrir a O.S.",
        )
    elif mostrar_vinculo:
        config["O.S."] = coluna_os_botao(f"{chave_ids}_os_click")
    if mostrar_dias:
        config["Dias vencidos"] = st.column_config.NumberColumn("Dias vencidos", format="%d", width="small")
    chave_grade = f"{chave_ids}_grade"
    clique_rotulo = None if leve else _celula_da_grade(chave_grade)
    opcoes_grade = {
        "width": "stretch",
        "hide_index": True,
        "height": min(480, max(160, 48 + len(contas) * 35)),
        "row_height": altura_linha,
        "key": chave_grade,
        "column_config": config,
        "alt": alt,
    }
    if not leve:
        opcoes_grade["on_select"] = "rerun"
        opcoes_grade["selection_mode"] = "single-cell"
    elif len(contas) > 1000:
        opcoes_grade["lazy"] = True
    mostrar_planilha(tabela, **opcoes_grade)
    if clique_rotulo:
        _despachar_clique_grade(
            clique_rotulo[0],
            clique_rotulo[1],
            ids=list(st.session_state.get(chave_ids) or []),
            pedidos=pedidos,
            os_next=os_next,
            os_oficina=os_oficina,
            os_top=os_top,
        )


def listar_pagar_a_vencer_por_mes(contas: pd.DataFrame, total_lista) -> None:
    st.html('<div id="next-avencer" style="scroll-margin-top:80px"></div>')
    titulo_central(nome_lista_next("pagar", False))
    a1, a2 = st.columns(2)
    a1.metric("Quantidade", inteiro(len(contas)))
    a2.metric("Valor", brl(total_lista(contas)))
    if contas.empty:
        st.info("Nenhuma conta em aberto por vencer.")
        return
    st.caption(
        "Cada mês de vencimento fica na sua própria listagem. "
        "No dia seguinte ao vencimento, se não forem quitadas, passam para a lista vermelha. "
        "Pedido abre o pedido de venda. Baixar abre a baixa."
    )
    for chave, titulo, bloco in grupos_a_vencer_por_mes(contas):
        with st.container(border=True):
            st.subheader(titulo)
            m1, m2 = st.columns(2)
            m1.metric("Quantidade", inteiro(len(bloco)))
            m2.metric("Valor", brl(total_lista(bloco)))
            listar_next_abertas(
                bloco,
                chave_ids=f"nx_ids_pagar_{chave}",
                chave_click=f"nx_click_pagar_{chave}",
                ao_clicar=_clique_baixa_next(f"nx_ids_pagar_{chave}", f"nx_click_pagar_{chave}"),
                alt=f"Contas a pagar a vencer em {titulo}",
                mostrar_dias=False,
                mostrar_excluir=True,
                tipo="pagar",
            )


def listar_next_recentes(
    contas: pd.DataFrame, *, mostrar_vinculo: bool = False, mostrar_excluir: bool = False, tipo: str = "receber"
) -> None:
    st.session_state.nx_ids_recentes = [int(valor) for valor in contas["id"].tolist()]
    pedidos = [numero_pedido_texto(valor) for valor in contas["descricao"].tolist()]
    st.session_state.nx_pedidos_recentes = pedidos
    leve = len(contas) > LIMITE_GRADE_IMAGEM
    mapa_pedido = mapa_total_pedidos(pedidos)
    os_next: list[str] = []
    os_oficina: list[str] = []
    if mostrar_vinculo:
        os_next, os_oficina, os_top = rotulos_os_pedido(pedidos)
        st.session_state.nx_os_next_recentes = os_next
        st.session_state.nx_os_oficina_recentes = os_oficina
        st.session_state.nx_os_top_recentes = os_top
        mapa_os = mapa_aberto_os_oficina(os_oficina)
    else:
        os_top = []
        mapa_os = {}
    altura_linha = 36 if leve else ALTURA_LINHA_ROTULO
    if leve:
        pedidos_tela = _sem_vazio(com_uma_linha(pedidos, mapa_pedido, "PV"))
    else:
        grupos_pedido = [_linhas_numero(pedido, mapa_pedido, "PV") for pedido in pedidos]
        grupos_os = [
            _linhas_os(proximo, oficina, topo, mapa_os)
            for proximo, oficina, topo in zip(os_next, os_oficina, os_top, strict=True)
        ] if mostrar_vinculo else []
        pedidos_tela, os_tela, altura_linha = preparar_cartoes(grupos_pedido, grupos_os)
    if leve and mostrar_vinculo:
        os_tela = celulas_os(os_next, os_oficina, os_top, mapa_os)
    elif not mostrar_vinculo:
        os_tela = []
    notas_lista = [texto or "—" for texto in serie_notas_lancamento(contas, tipo)]
    colunas = {
        "Código": contas["codigo"].map(lambda valor: texto_limpo(valor) or "—"),
        "Descrição": contas["descricao"].map(lambda valor: texto_limpo(valor) or "—"),
        "Notas": notas_lista,
        "Pagamento": contas["dt_pagamento"].map(lambda valor: data_br(valor) or "—"),
        "Valor pago": pd.to_numeric(contas["valor_pago"], errors="coerce"),
        "Pedido": pedidos_tela,
        "Ver documento": ["Ver documento"] * len(contas),
        "Reabrir baixa": ["Reabrir baixa"] * len(contas),
    }
    if mostrar_vinculo:
        colunas = {
            "Código": colunas["Código"],
            "Descrição": colunas["Descrição"],
            "Notas": colunas["Notas"],
            "Pagamento": colunas["Pagamento"],
            "Valor pago": colunas["Valor pago"],
            "Pedido": pedidos_tela,
            "O.S.": os_tela,
            "Ver documento": colunas["Ver documento"],
            "Reabrir baixa": colunas["Reabrir baixa"],
        }
    if mostrar_excluir and usuario_admin():
        colunas["Excluir"] = ["Excluir"] * len(contas)
    visivel = pd.DataFrame(colunas)
    config = {
        "Código": st.column_config.TextColumn("Código", width="small"),
        "Descrição": st.column_config.TextColumn("Descrição", width=160),
        "Notas": st.column_config.TextColumn(
            "Notas",
            width=170,
            help="NF-e de produto ou NFS-e de serviço vinculada ao documento.",
        ),
        "Pagamento": st.column_config.TextColumn("Pagamento", width="small"),
        "Valor pago": st.column_config.NumberColumn("Valor pago", format="R$ %.2f", width="small"),
        "Pedido": coluna_numero(
            leve,
            "Pedido",
            _LARGURA_PEDIDO,
            "Clique para abrir o pedido. O valor é o total do pedido.",
            click_pedido_recentes,
            "nx_click_pedido_recentes",
        ),
        "Ver documento": st.column_config.ButtonColumn(
            "Ver documento",
            type="primary",
            width="small",
            on_click=click_ver_documento_next,
            key="nx_click_ver",
        ),
        "Reabrir baixa": st.column_config.ButtonColumn(
            "Reabrir baixa",
            width="small",
            on_click=click_reabrir_next,
            key="nx_click_reabrir",
        ),
    }
    if mostrar_excluir and usuario_admin() and "Excluir" in visivel.columns:
        config["Excluir"] = st.column_config.ButtonColumn(
            "Excluir",
            width="small",
            help="Exclui este documento de contas a pagar. Somente o administrador.",
            on_click=_clique_excluir_pagar("nx_ids_recentes", "nx_click_excluir_recentes", "recentes"),
            key="nx_click_excluir_recentes",
        )
    if mostrar_vinculo and not leve:
        config["O.S."] = coluna_rotulo(
            "O.S.",
            _LARGURA_OS,
            "Nome em cima e código embaixo. Clique para abrir a O.S.",
        )
    elif mostrar_vinculo:
        config["O.S."] = coluna_os_botao("nx_click_os_recentes")
    chave_grade = "nx_grade_recentes"
    clique_rotulo = None if leve else _celula_da_grade(chave_grade)
    opcoes_grade = {
        "width": "stretch",
        "hide_index": True,
        "height": min(480, max(160, 48 + len(contas) * 35)),
        "row_height": altura_linha,
        "key": chave_grade,
        "column_config": config,
        "alt": "Documentos baixados do Next",
    }
    if not leve:
        opcoes_grade["on_select"] = "rerun"
        opcoes_grade["selection_mode"] = "single-cell"
    elif len(contas) > 1000:
        opcoes_grade["lazy"] = True
    mostrar_planilha(visivel, **opcoes_grade)
    if clique_rotulo:
        _despachar_clique_grade(
            clique_rotulo[0],
            clique_rotulo[1],
            ids=list(st.session_state.get("nx_ids_recentes") or []),
            pedidos=pedidos,
            os_next=os_next,
            os_oficina=os_oficina,
            os_top=os_top,
            origem="recentes",
        )


def abrir_baixa_next(conta_id: int, reabrir: bool = False, ver: bool = False, origem: str = "painel") -> None:
    st.session_state.nx_baixa_origem = origem
    st.session_state.next_baixa_id = int(conta_id)
    st.session_state.next_baixa_reabrir = bool(reabrir)
    st.session_state.next_baixa_ver = bool(ver)
    st.session_state.next_baixa_init = None
    st.session_state.nx_pedido_da_conta = False
    st.session_state.nx_os_da_conta = False
    st.session_state.otop_numero = None
    _limpar_selecao_grades()


def fechar_baixa_next() -> None:
    st.session_state.next_baixa_id = None
    st.session_state.next_baixa_reabrir = False
    st.session_state.next_baixa_ver = False
    st.session_state.nx_baixa_origem = None
    st.session_state.baixa_estorno = None
    st.session_state.nx_excluir_doc = None


def _apagar_conta_pagar(conta_id: int) -> None:
    if not usuario_admin():
        return
    linha = buscar_next(int(conta_id))
    if linha is None or not _conta_a_pagar(linha) or not _conta_em_aberto(linha):
        return
    codigo = texto_limpo(linha.get("codigo")) or str(int(conta_id))
    nome = texto_limpo(linha.get("nome")) or "sem nome"
    with engine().begin() as conn:
        conn.execute(
            text("DELETE FROM next_lancamento WHERE id = :id AND tipo = 'pagar'"),
            {"id": int(conta_id)},
        )
        registrar_log(
            "excluir",
            f"Excluiu conta a pagar {codigo} de {nome} (id {int(conta_id)})",
            modulo="NeXT",
            conn=conn,
        )
    st.cache_data.clear()
    st.session_state.nx_excluir_id = None
    fechar_baixa_next()
    st.session_state.next_baixa_aviso = 1
    st.session_state.next_baixa_aviso_texto = f"Documento {codigo} excluído."


def _conta_em_aberto(linha) -> bool:
    return str(linha.get("quitado", "")).strip().casefold() != "sim"


def _excluir_no_documento(conta_id: int, linha) -> None:
    if not usuario_admin() or not _conta_a_pagar(linha) or not _conta_em_aberto(linha):
        return
    if st.session_state.get("nx_excluir_doc") == int(conta_id):
        st.warning(
            "Excluir este documento de contas a pagar? Essa exclusão não volta.",
            title="Confirmar exclusão",
        )
        confirmar, cancelar = st.columns(2)
        if confirmar.button("Confirmar exclusão", type="primary", width="stretch", key=f"nx_ok_exc_{conta_id}"):
            _apagar_conta_pagar(int(conta_id))
            st.rerun()
        if cancelar.button("Cancelar", width="stretch", key=f"nx_no_exc_{conta_id}"):
            st.session_state.nx_excluir_doc = None
            st.rerun()
        return
    if st.button("Excluir", width="stretch", key=f"nx_exc_doc_{conta_id}"):
        st.session_state.nx_excluir_doc = int(conta_id)
        st.rerun()


def fechar_exclusao_pagar() -> None:
    st.session_state.nx_excluir_id = None


@st.dialog("Excluir documento", width="small", on_dismiss=fechar_exclusao_pagar)
def dialogo_excluir_pagar() -> None:
    if not usuario_admin():
        st.session_state.nx_excluir_id = None
        return
    conta_id = st.session_state.get("nx_excluir_id")
    if not conta_id:
        return
    linha = buscar_next(int(conta_id))
    if linha is None or not _conta_a_pagar(linha) or not _conta_em_aberto(linha):
        st.session_state.nx_excluir_id = None
        st.warning("Só é possível excluir um documento de contas a pagar que ainda está em aberto.")
        return
    codigo = texto_limpo(linha.get("codigo")) or "—"
    nome = texto_limpo(linha.get("nome")) or "—"
    st.warning(
        f"Excluir o documento {codigo} de {nome}, no valor de {brl(linha.get('valor'))}? Essa exclusão não volta.",
        title="Confirmar exclusão",
    )
    if st.button("Confirmar exclusão", type="primary", width="stretch", key="nx_confirmar_excluir"):
        _apagar_conta_pagar(int(conta_id))
        st.rerun()
    if st.button("Cancelar", width="stretch", key="nx_cancelar_excluir"):
        st.session_state.nx_excluir_id = None
        st.rerun()


def buscar_next(conta_id: int) -> pd.Series | None:
    frame = query(
        """
        SELECT id,
               codigo AS os,
               codigo,
               COALESCE(NULLIF(TRIM(nome), ''), NULLIF(TRIM(historico), '')) AS nome,
               quitado,
               vencimento,
               valor_liquido AS valor,
               COALESCE(valor_pago, 0) AS valor_pago,
               data_pagamento AS dt_pagamento,
               obs_conta,
               duplicata AS parcela,
               COALESCE(NULLIF(TRIM(historico), ''), NULLIF(TRIM(nome), '')) AS descricao,
               tipo,
               juros,
               multa
        FROM next_lancamento
        WHERE id = ?
        """,
        (int(conta_id),),
    )
    if frame.empty:
        return None
    return frame.iloc[0]


def _sync_data_next(conta_id: int) -> None:
    pago = valor_banco(st.session_state.get(f"nx_pago_{conta_id}"))
    if pago > 0 and st.session_state.get(f"nx_data_{conta_id}") is None:
        st.session_state[f"nx_data_{conta_id}"] = date.today()


def _conta_a_pagar(linha: pd.Series) -> bool:
    return str(linha.get("tipo", "")).strip().casefold() == "pagar"


def _recalcular_next(conta_id: int, saldo: float, dias: int | None, aplicar_juros: bool = True) -> None:
    juros, multa = encargos_legais(saldo, dias)
    st.session_state[f"nx_juros_{conta_id}"] = juros if aplicar_juros else 0.0
    st.session_state[f"nx_multa_{conta_id}"] = multa


def _preparar_baixa_next(conta_id: int, linha: pd.Series, reabrir: bool, *, cruzar: bool = True) -> None:
    if st.session_state.get("next_baixa_init") == conta_id:
        return
    juros, multa, tem_salvo = _encargos_salvos(linha)
    dias = dias_em_atraso(linha["vencimento"], "Nao" if reabrir else linha["quitado"])
    saldo = round(max(0.0, valor_banco(linha["valor"]) - valor_banco(linha["valor_pago"])), 2)
    if not tem_salvo:
        if _conta_a_pagar(linha):
            _, multa = encargos_legais(valor_banco(linha["valor"]) if reabrir else saldo, dias)
            juros = 0.0
        else:
            juros, multa = 0.0, 0.0
    elif _conta_a_pagar(linha):
        juros = 0.0
    obs, _, _ = separar_obs_encargos(texto_banco(linha["obs_conta"]))
    obs = sem_cruzamento(obs)
    if not reabrir:
        obs = historico_para_obs(obs, valor_banco(linha["valor_pago"]), data_iso(linha["dt_pagamento"]))
    if cruzar:
        texto, refs = cruzamento_titulo(linha, "next")
    else:
        texto, refs = "", []
    st.session_state[f"nx_cruz_{conta_id}"] = refs
    obs = juntar_obs_cruzamento(obs, texto)
    st.session_state[f"nx_juros_{conta_id}"] = float(juros)
    st.session_state[f"nx_multa_{conta_id}"] = float(multa)
    st.session_state[f"nx_obs_{conta_id}"] = obs
    st.session_state[f"nx_pago_{conta_id}"] = float(valor_banco(linha["valor_pago"]) if reabrir else 0.0)
    st.session_state[f"nx_data_{conta_id}"] = data_iso(linha["dt_pagamento"]) if reabrir else None
    st.session_state[f"nx_valor_{conta_id}"] = float(valor_banco(linha["valor"]))
    st.session_state[f"nx_ja_{conta_id}"] = float(valor_banco(linha["valor_pago"]))
    st.session_state[f"nx_venc_{conta_id}"] = data_iso(linha["vencimento"])
    st.session_state.next_baixa_init = conta_id


def _valor_divida_next(linha: pd.Series, conta_id: int) -> float:
    chave = f"nx_valor_{conta_id}"
    if chave in st.session_state:
        return round(valor_banco(st.session_state.get(chave)), 2)
    return round(valor_banco(linha["valor"]), 2)


def _ja_pago_next(linha: pd.Series, conta_id: int) -> float:
    chave = f"nx_ja_{conta_id}"
    if chave in st.session_state:
        return round(valor_banco(st.session_state.get(chave)), 2)
    return round(valor_banco(linha["valor_pago"]), 2)


def _gravar_titulo_next(conta_id: int) -> None:
    valor = round(valor_banco(st.session_state.get(f"nx_valor_{conta_id}")), 2)
    pago = round(valor_banco(st.session_state.get(f"nx_ja_{conta_id}")), 2)
    vencimento = data_iso(st.session_state.get(f"nx_venc_{conta_id}"))
    if valor < 0 or pago < 0:
        return
    with engine().begin() as conn:
        antes = conn.execute(
            text(
                """
                SELECT codigo, nome, valor_liquido, valor_pago, vencimento
                FROM next_lancamento
                WHERE id = :id
                """
            ),
            {"id": int(conta_id)},
        ).mappings().first()
        if antes is None:
            return
        anterior_valor = round(float(antes["valor_liquido"] or 0), 2)
        anterior_pago = round(float(antes["valor_pago"] or 0), 2)
        anterior_venc = data_iso(antes["vencimento"])
        if (
            abs(anterior_valor - valor) < 0.005
            and abs(anterior_pago - pago) < 0.005
            and anterior_venc == vencimento
        ):
            return
        if st.session_state.get("next_baixa_reabrir"):
            st.session_state[f"nx_pago_{conta_id}"] = pago
        codigo = texto_banco(antes["codigo"]) or str(int(conta_id))
        registrar_alteracoes(
            "baixa_next",
            codigo,
            {
                "valor_liquido": anterior_valor,
                "valor_pago": anterior_pago,
                "vencimento": data_br(anterior_venc),
            },
            {"valor_liquido": valor, "valor_pago": pago, "vencimento": data_br(vencimento)},
            conn,
        )
        conn.execute(
            text(
                """
                UPDATE next_lancamento
                SET valor_liquido = :valor,
                    valor_pago = :pago,
                    vencimento = :vencimento
                WHERE id = :id
                """
            ),
            {
                "valor": valor,
                "pago": pago,
                "vencimento": None if vencimento is None else vencimento.isoformat(),
                "id": int(conta_id),
            },
        )
        nome = texto_banco(antes["nome"]) or "sem nome"
        registrar_log(
            "Alteração",
            (
                f"Código {codigo}, {nome}: vencimento {data_br(anterior_venc) or 'sem data'} para "
                f"{data_br(vencimento) or 'sem data'}, valor original de {brl(anterior_valor)} para {brl(valor)}, "
                f"já pago de {brl(anterior_pago)} para {brl(pago)}."
            ),
            modulo=MODULO_PV,
            conn=conn,
        )
    st.cache_data.clear()


def _totais_next(linha: pd.Series, conta_id: int, reabrir: bool) -> tuple[float, float, float, float]:
    juros = 0.0 if _conta_a_pagar(linha) else valor_banco(st.session_state.get(f"nx_juros_{conta_id}"))
    multa = valor_banco(st.session_state.get(f"nx_multa_{conta_id}"))
    pago_campo = valor_banco(st.session_state.get(f"nx_pago_{conta_id}"))
    ja_pago = _ja_pago_next(linha, conta_id)
    pago_total = pago_campo if reabrir else round(ja_pago + pago_campo, 2)
    devido = round(_valor_divida_next(linha, conta_id) + juros + multa, 2)
    return juros, multa, pago_total, devido


def gravar_next_baixa(
    conta_id: int,
    *,
    pago: float,
    juros: float,
    multa: float,
    quando: date | None,
    obs: str,
    quitar: bool,
    estorno: bool = False,
) -> None:
    pagamento = None if quando is None else quando.isoformat()
    quitado = "Sim" if quitar else "Nao"
    with engine().begin() as conn:
        antes = conn.execute(
            text(
                """
                SELECT codigo, nome, historico, quitado, valor_pago, data_pagamento,
                       obs_conta, juros, multa
                FROM next_lancamento
                WHERE id = :id
                """
            ),
            {"id": int(conta_id)},
        ).mappings().first()
        if antes is None:
            return
        registrar_alteracoes(
            "baixa_next",
            texto_banco(antes["codigo"]) or str(conta_id),
            {
                "quitado": texto_banco(antes.get("quitado")),
                "valor_pago": antes.get("valor_pago"),
                "data_pagamento": data_br(antes.get("data_pagamento")),
                "juros": antes.get("juros"),
                "multa": antes.get("multa"),
                "obs_conta": texto_banco(antes.get("obs_conta")),
            },
            {
                "quitado": quitado,
                "valor_pago": round(pago, 2),
                "data_pagamento": data_br(pagamento),
                "juros": round(juros, 2),
                "multa": round(multa, 2),
                "obs_conta": obs,
            },
            conn,
        )
        conn.execute(
            text(
                """
                UPDATE next_lancamento
                SET quitado = :quitado,
                    data_pagamento = :pagamento,
                    valor_pago = :pago,
                    obs_conta = :obs,
                    juros = :juros,
                    multa = :multa,
                    baixa_painel = true
                WHERE id = :id
                """
            ),
            {
                "quitado": quitado,
                "pagamento": pagamento,
                "pago": round(pago, 2),
                "obs": obs,
                "juros": round(juros, 2),
                "multa": round(multa, 2),
                "id": int(conta_id),
            },
        )
        codigo = texto_banco(antes["codigo"]) or "sem código"
        cliente = texto_banco(antes["nome"]) or texto_banco(antes["historico"]) or "sem nome"
        if estorno:
            evento = "Estorno"
            detalhe = (
                f"Código {codigo}, {cliente}, lançamento {int(conta_id)}: estorno da baixa, "
                f"valor que estava pago {brl(antes.get('valor_pago'))}. A conta voltou a ficar em aberto."
            )
        else:
            evento = "Baixa"
            situacao = "quitada" if quitar else "parcial"
            detalhe = (
                f"Código {codigo}, {cliente}, lançamento {int(conta_id)}: baixa {situacao}, "
                f"valor pago {brl(pago)}, juros {brl(juros)}, multa {brl(multa)}, "
                f"pagamento em {data_br(pagamento) or 'sem data'}."
            )
        registrar_log(evento, detalhe, modulo=MODULO_PV, conn=conn)


def _salvar_baixa_next(linha: pd.Series, conta_id: int, reabrir: bool, quitar: bool) -> None:
    _gravar_titulo_next(conta_id)
    juros, multa, pago_total, devido = _totais_next(linha, conta_id, reabrir)
    pago_campo = valor_banco(st.session_state.get(f"nx_pago_{conta_id}"))
    quando = data_iso(st.session_state.get(f"nx_data_{conta_id}"))
    if quitar and pago_total + 0.004 < devido:
        complemento = "multa" if _conta_a_pagar(linha) else "juros e multa"
        st.error(f"A baixa só é concluída quando o valor pago é igual ou maior que a dívida com {complemento}.")
        return
    if not quitar and pago_total + 0.004 >= devido:
        st.error("A baixa parcial fica para um valor menor que o total para quitação.")
        return
    if not quitar and not reabrir and pago_campo <= 0:
        st.error("Informe o valor pago nesta baixa parcial.")
        return
    if pago_total > 0 and quando is None:
        st.error("Informe a data do pagamento.")
        return
    obs = obs_com_novo_pagamento(
        sem_cruzamento(texto_banco(st.session_state.get(f"nx_obs_{conta_id}"))),
        ja_pago=_ja_pago_next(linha, conta_id),
        data_anterior=data_iso(linha["dt_pagamento"]),
        pago_desta=pago_campo,
        data_nova=quando,
        quitar=quitar,
        reabrir=reabrir,
    )
    gravar_next_baixa(
        conta_id,
        pago=pago_total,
        juros=juros,
        multa=multa,
        quando=quando,
        obs=obs,
        quitar=quitar,
    )
    st.session_state.next_baixa_aviso = 1
    st.session_state.next_baixa_aviso_texto = (
        "Baixa registrada. A conta foi quitada." if quitar else "Baixa parcial registrada. A conta continua em aberto."
    )
    fechar_baixa_next()
    st.cache_data.clear()
    st.rerun()


def _ficha_next(
    linha: pd.Series,
    dias: int | None,
    *,
    mostrar_baixa: bool = False,
    ocultar_valor: bool = False,
    ocultar_titulo: bool = False,
) -> None:
    juros = valor_banco(linha.get("juros"))
    multa = valor_banco(linha.get("multa"))
    valor = valor_banco(linha["valor"])
    tipo_conta = "pagar" if _conta_a_pagar(linha) else "receber"
    notas_conta = serie_notas_lancamento(
        pd.DataFrame({"descricao": [linha.get("descricao")], "parcela": [linha.get("parcela")]}),
        tipo_conta,
    )
    pares = [
        ("Fornecedor" if tipo_conta == "pagar" else "Cliente", texto_limpo(linha["nome"]) or "—"),
        ("Código", texto_limpo(linha["codigo"]) or "—"),
        ("Descrição", texto_limpo(linha["descricao"]) or "—"),
        ("Notas fiscais", notas_conta[0] if notas_conta else "—"),
        ("Parcela", texto_limpo(linha["parcela"]) or "—"),
    ]
    if not ocultar_titulo:
        pares.append(("Vencimento", data_br(linha["vencimento"]) or "—"))
    pares.append(("Dias vencidos", str(dias) if dias else "—"))
    if not ocultar_valor and not ocultar_titulo:
        pares.append(("Valor original", brl(valor)))
    if not ocultar_titulo:
        pares.append(("Já pago", brl(linha["valor_pago"])))
    if mostrar_baixa:
        obs, _, _ = separar_obs_encargos(texto_banco(linha["obs_conta"]))
        pares.extend(
            [
                ("Data do pagamento", data_br(linha["dt_pagamento"]) or "—"),
                ("Juros", brl(juros)),
                ("Multa", brl(multa)),
                ("Juros + multa", brl(round(juros + multa, 2))),
                ("Valor total com juros e multa", brl(round(valor + juros + multa, 2))),
                ("Obs", obs or "—"),
            ]
        )
    linhas = "".join(_linha_doc(rotulo, valor_item) for rotulo, valor_item in pares)
    st.html(
        "<style>.ficha-baixa th,.ficha-baixa td{border:1px solid #d5e4ee;padding:6px 8px;font-size:14px;text-align:left}"
        ".ficha-baixa{width:100%;border-collapse:collapse}.ficha-baixa th{width:34%;background:#f4f8fb}</style>"
        f"<table class='ficha-baixa'>{linhas}</table>"
    )


@st.dialog("Baixa da conta", width="large", on_dismiss=fechar_baixa_next)
def dialogo_baixa_next() -> None:
    conta_id = st.session_state.get("next_baixa_id")
    if not conta_id:
        return
    linha = buscar_next(int(conta_id))
    if linha is None:
        st.warning("Esta conta não está mais no Next.")
        return
    reabrir = bool(st.session_state.get("next_baixa_reabrir"))
    ver = bool(st.session_state.get("next_baixa_ver")) and not reabrir
    _preparar_baixa_next(int(conta_id), linha, reabrir, cruzar=not ver)
    vencimento_tela = st.session_state.get(f"nx_venc_{conta_id}", linha["vencimento"])
    dias = dias_em_atraso(vencimento_tela, "Nao")
    if ver:
        st.subheader("Documento da baixa")
        _ficha_next(linha, dias, mostrar_baixa=True)
        refs_ver = list(st.session_state.get(f"nx_cruz_{conta_id}") or [])
        obs_ver = texto_banco(st.session_state.get(f"nx_obs_{conta_id}"))
        if refs_ver or obs_ver.strip():
            mostrar_obs_documentos(
                f"nx_obs_{conta_id}",
                refs_ver,
                f"ver_nx_{conta_id}",
                liberado=False,
                altura=160,
                somente_leitura=True,
            )
        mostrar_documento_baixa(linha, f"nx_doc_{conta_id}")
        botoes_estorno("next", int(conta_id), linha)
        if st.button("Reabrir baixa", type="primary", width="stretch", key=f"nx_reabrir_doc_{conta_id}"):
            st.session_state.next_baixa_reabrir = True
            st.session_state.next_baixa_ver = False
            st.session_state.next_baixa_init = None
            st.session_state.nx_excluir_doc = None
            st.rerun()
        _excluir_no_documento(int(conta_id), linha)
        return
    if reabrir:
        st.subheader("Reabrir baixa")
    pagar = _conta_a_pagar(linha)
    _ficha_next(linha, dias, mostrar_baixa=reabrir, ocultar_titulo=True)
    t1, t2, t3 = st.columns(3)
    t1.date_input(
        "Vencimento",
        format="DD/MM/YYYY",
        key=f"nx_venc_{conta_id}",
        on_change=_gravar_titulo_next,
        args=(int(conta_id),),
    )
    t2.number_input(
        "Valor original",
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key=f"nx_valor_{conta_id}",
        on_change=_gravar_titulo_next,
        args=(int(conta_id),),
        help="Valor sem juros e sem multa. A alteração é gravada ao sair do campo.",
    )
    t3.number_input(
        "Já pago",
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key=f"nx_ja_{conta_id}",
        on_change=_gravar_titulo_next,
        args=(int(conta_id),),
        help="O que já entrou nesta conta, sem incluir o valor desta baixa.",
    )
    liberado = indagar_edicao("baixa_next", str(conta_id), "esta baixa")
    saldo = round(max(0.0, _valor_divida_next(linha, int(conta_id)) - _ja_pago_next(linha, int(conta_id))), 2)
    base_legal = _valor_divida_next(linha, int(conta_id)) if reabrir else saldo
    if pagar:
        _, multa_lei = encargos_legais(base_legal, dias)
        st.caption(
            "Contas a pagar não recebem juros. A multa sugerida pode ser alterada antes de salvar. "
            f"Sugestão para {dias or 0} dia(s): multa {brl(multa_lei)}."
        )
        j1, j2 = st.columns([1, 1], vertical_alignment="bottom")
        j1.number_input("Multa", min_value=0.0, step=0.01, format="%.2f", key=f"nx_multa_{conta_id}", disabled=not liberado)
        j2.button(
            "Recalcular pela lei",
            key=f"nx_recalc_{conta_id}",
            on_click=_recalcular_next,
            args=(int(conta_id), base_legal, dias, False),
            width="stretch",
            disabled=not liberado,
        )
    else:
        st.button(
            "Aplicar juros e multa previstos em lei",
            type="primary",
            width="stretch",
            key=f"nx_recalc_{conta_id}",
            on_click=_recalcular_next,
            args=(int(conta_id), base_legal, dias, True),
            disabled=not liberado,
        )
        st.caption(
            "O botão preenche a multa de 2% e os juros de 1% ao mês, proporcionais aos dias. "
            "Os campos podem ser alterados antes de salvar."
        )
        j1, j2 = st.columns(2)
        j1.number_input("Juros", min_value=0.0, step=0.01, format="%.2f", key=f"nx_juros_{conta_id}", disabled=not liberado)
        j2.number_input("Multa", min_value=0.0, step=0.01, format="%.2f", key=f"nx_multa_{conta_id}", disabled=not liberado)
    rotulo_pago = "Valor pago" if reabrir else "Valor pago nesta baixa"
    p1, p2 = st.columns(2)
    p1.number_input(
        rotulo_pago,
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key=f"nx_pago_{conta_id}",
        on_change=_sync_data_next,
        args=(int(conta_id),),
        disabled=not liberado,
    )
    p2.date_input("Data do pagamento", format="DD/MM/YYYY", key=f"nx_data_{conta_id}", disabled=not liberado)
    if valor_banco(linha["valor_pago"]) > 0.004 and not reabrir:
        st.caption(
            "A partir desta baixa, a observação lista cada pagamento com a data e o valor, "
            "desde a primeira parcial até a quitação."
        )
    obs_tela = texto_banco(st.session_state.get(f"nx_obs_{conta_id}"))
    altura_obs = 160 if MARCA_CRUZAMENTO in obs_tela else (140 if valor_banco(linha["valor_pago"]) > 0.004 else 80)
    mostrar_obs_documentos(
        f"nx_obs_{conta_id}",
        list(st.session_state.get(f"nx_cruz_{conta_id}") or []),
        f"nx_{conta_id}",
        liberado=liberado,
        altura=altura_obs,
        somente_leitura=False,
    )
    juros, multa, pago_total, devido = _totais_next(linha, int(conta_id), reabrir)
    restante = round(max(0.0, devido - pago_total), 2)
    if pagar:
        r1, r2, r3 = st.columns(3)
        r1.metric("Total para quitação", brl(devido))
        r2.metric("Valor pago acumulado", brl(pago_total))
        r3.metric("Valor restante", brl(restante))
    else:
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Juros + multa", brl(round(juros + multa, 2)))
        r2.metric("Valor total com juros e multa", brl(devido))
        r3.metric("Valor pago acumulado", brl(pago_total))
        r4.metric("Valor restante", brl(restante))
    pode_quitar = pago_total + 0.004 >= devido and pago_total > 0
    pode_parcial = pago_total + 0.004 < devido and (
        valor_banco(st.session_state.get(f"nx_pago_{conta_id}")) > 0 or reabrir
    )
    botoes_estorno("next", int(conta_id), linha)
    b1, b2 = st.columns(2)
    if b1.button("Salvar baixa", type="primary", width="stretch", key=f"nx_salvar_{conta_id}", disabled=not (liberado and pode_quitar)):
        _salvar_baixa_next(linha, int(conta_id), reabrir, True)
    if b2.button("Salvar baixa parcial", width="stretch", key=f"nx_parcial_{conta_id}", disabled=not (liberado and pode_parcial)):
        _salvar_baixa_next(linha, int(conta_id), reabrir, False)
    if not pode_quitar:
        st.caption("A baixa integral só fica disponível quando o valor pago é igual ou maior que o total para quitação.")
    quando = data_iso(st.session_state.get(f"nx_data_{conta_id}"))
    obs = texto_banco(st.session_state.get(f"nx_obs_{conta_id}"))
    dados = _dados_documento(linha, juros, multa, pago_total, quando, obs)
    dados_nota = dict(dados)
    valor_nota = restante if restante > 0 else devido
    dados_nota["valor"] = brl(valor_nota)
    dados_nota["extenso"] = reais_por_extenso(valor_nota)
    if dados.get("pagar"):
        if st.button(
            "Imprimir comprovante de pagamento",
            width="stretch",
            key=f"nx_recibo_{conta_id}",
            disabled=not pode_quitar,
        ):
            disparar_impressao(html_recibo(dados))
    else:
        i1, i2 = st.columns(2)
        if i1.button("Imprimir recibo quitado", width="stretch", key=f"nx_recibo_{conta_id}", disabled=not pode_quitar):
            disparar_impressao(html_recibo(dados))
        if i2.button("Imprimir nota promissória", width="stretch", key=f"nx_nota_{conta_id}"):
            disparar_impressao(html_promissoria(dados_nota))
    _excluir_no_documento(int(conta_id), linha)


def tabela_next(frame: pd.DataFrame, tipo: str, destacar_dias: bool = False, excluir: bool = False) -> None:
    if frame.empty:
        st.info("Nenhuma conta encontrada com esses filtros.")
        return
    trabalho = frame
    ids_exclusao: list[int] | None = None
    if "id" in frame.columns:
        if excluir and usuario_admin():
            ids_exclusao = [int(valor) for valor in frame["id"].tolist()]
            st.session_state.nx_ids_todas = ids_exclusao
        trabalho = frame.drop(columns=["id"])
    visivel = format_frame(com_dias_vencidos(trabalho))
    if ids_exclusao is not None and "quitado" in frame.columns:
        rotulos = [
            "Excluir" if str(valor or "").strip().casefold() != "sim" else None
            for valor in frame["quitado"].tolist()
        ]
        if any(rotulos):
            visivel = visivel.copy()
            visivel["Excluir"] = rotulos
        else:
            ids_exclusao = None
    config = column_config(list(visivel.columns))
    if ids_exclusao is not None:
        config["Excluir"] = st.column_config.ButtonColumn(
            "Excluir",
            width="small",
            help="Exclui este documento de contas a pagar. Somente o administrador.",
            on_click=_clique_excluir_pagar("nx_ids_todas", "nx_click_excluir_todas"),
            key="nx_click_excluir_todas",
        )
    if len(visivel) > 200:
        tabela = visivel
    elif destacar_dias and "dias_vencidos" in visivel.columns:
        tabela = pintar_dias_vencidos(visivel, "dias_vencidos", {"Excluir"}, VERMELHO)
    elif "quitado" in visivel.columns:
        tabela = pintar_nao_pagas(visivel, {"Excluir"})
    else:
        tabela = visivel
    mostrar_planilha(
        tabela,
        width="stretch",
        hide_index=True,
        height=560,
        column_config=config,
        alt="Contas do Next",
    )
    st.download_button(
        "Baixar CSV deste resultado",
        data=visivel.drop(columns=["Excluir"], errors="ignore").to_csv(index=False).encode("utf-8-sig"),
        file_name=f"next_{tipo}.csv",
        mime="text/csv",
        key=f"download_next_{tipo}",
    )


def botoes_financeiro_next() -> str:
    st.session_state.setdefault("next_fin_lista", "receber")
    ativa = st.session_state.next_fin_lista
    if ativa not in {"receber", "pagar"}:
        ativa = "receber"
        st.session_state.next_fin_lista = ativa
    marca = "btn_next_receber" if ativa == "receber" else "btn_next_pagar"
    st.html(
        f"""
        <style>
        .st-key-menu_next_fin,
        .st-key-menu_next_fin [data-testid="stHorizontalBlock"] {{
          width: 100%;
          justify-content: center !important;
        }}
        .st-key-menu_next_fin button {{
          background-color: #0c6b4d !important;
          color: #f4fbf7 !important;
          border: 1px solid #084a36 !important;
          border-radius: 999px !important;
          box-shadow: 0 8px 18px rgba(12, 107, 77, 0.34) !important;
          font-weight: 600 !important;
          padding: 0.45rem 0.95rem !important;
        }}
        .st-key-menu_next_fin button:hover {{
          background-color: #14845f !important;
        }}
        .st-key-menu_next_fin .st-key-{marca} button,
        .st-key-menu_next_fin .st-key-{marca} button:hover {{
          background-color: #c4a35a !important;
          color: #1a2e28 !important;
          border-color: #a8883e !important;
          box-shadow: 0 10px 22px rgba(196, 163, 90, 0.45) !important;
        }}
        </style>
        """
    )
    with st.container(
        key="menu_next_fin",
        horizontal=True,
        horizontal_alignment="center",
        vertical_alignment="center",
        gap="small",
    ):
        if st.button("Contas a receber", key="btn_next_receber", type="primary"):
            if ativa != "receber":
                st.session_state.next_fin_lista = "receber"
                st.rerun()
        if st.button("Contas a pagar", key="btn_next_pagar", type="primary"):
            if ativa != "pagar":
                st.session_state.next_fin_lista = "pagar"
                st.rerun()
    return ativa


def _opcoes_lancamento(tipo: str) -> list[tuple[str, str]]:
    del tipo
    return [
        ("todos", "Todas"),
        ("vencidas", "Vencidas"),
        ("ate7", "Até 7 dias"),
        ("ate15", "Até 15 dias"),
        ("ate30", "Até 30 dias"),
        ("ate45", "Até 45 dias"),
        ("vencer", "A vencer"),
        ("efetivadas_dia", "Efetivadas hoje"),
        ("vencer_dia", "A vencer hoje"),
        ("efetivadas", "Efetivadas"),
        ("aberto", "Em aberto"),
    ]


def _status_conta(valor, opcoes: list[tuple[str, str]]) -> str:
    rotulos = [rotulo for _chave, rotulo in opcoes]
    if valor in rotulos:
        return valor
    texto = str(valor or "").casefold()
    for antigo, novo in (
        ("em até 7 dias", "Até 7 dias"),
        ("em até 15 dias", "Até 15 dias"),
        ("em até 30 dias", "Até 30 dias"),
        ("em até 45 dias", "Até 45 dias"),
        ("efetivadas no dia", "Efetivadas hoje"),
        ("a vencer no dia", "A vencer hoje"),
        ("em aberto", "Em aberto"),
        ("efetivadas", "Efetivadas"),
        ("vencidas", "Vencidas"),
        ("a vencer", "A vencer"),
        ("todos", "Todas"),
    ):
        if antigo in texto:
            return novo
    return rotulos[0]


def _sql_opcao_lancamento(codigo: str, params: list) -> str:
    hoje = date.today()
    aberto = " AND lower(COALESCE(quitado, '')) <> 'sim'"
    quitada = " AND lower(COALESCE(quitado, '')) = 'sim'"
    if codigo == "vencidas":
        params.append(hoje.isoformat())
        return " AND vencimento < ?" + aberto
    if codigo.startswith("ate"):
        dias = int(codigo.removeprefix("ate"))
        params.append(hoje.isoformat())
        params.append((hoje + timedelta(days=dias)).isoformat())
        return " AND vencimento >= ? AND vencimento <= ?" + aberto
    if codigo == "vencer":
        params.append(hoje.isoformat())
        return " AND vencimento > ?" + aberto
    if codigo == "vencer_dia":
        params.append(hoje.isoformat())
        return " AND vencimento = ?" + aberto
    if codigo == "efetivadas":
        return quitada
    if codigo == "efetivadas_dia":
        params.append(hoje.isoformat())
        return quitada + " AND data_pagamento = ?"
    if codigo == "aberto":
        return aberto
    return ""


def _limpar_busca_contas() -> None:
    st.session_state.nx_pessoa = ""
    st.session_state.nx_duplicata = ""
    st.session_state.nx_documento = ""
    st.session_state.nx_venc_de = None
    st.session_state.nx_venc_ate = None
    st.session_state.nx_baixa_de = None
    st.session_state.nx_baixa_ate = None
    st.session_state.nx_emis_de = None
    st.session_state.nx_emis_ate = None
    st.session_state.nx_busca_hist = False
    st.session_state.nx_busca_feita = False
    st.session_state.nx_opcao_receber = "Todas"
    st.session_state.nx_opcao_pagar = "Todas"
    st.rerun()


def _termos_combinados(texto: str) -> list[str]:
    bruto = sem_acento(texto).strip()
    if not bruto:
        return []
    ignorar = {
        "de", "da", "do", "das", "dos", "e", "a", "o", "os", "as", "em", "no", "na", "para", "com",
        "o.s", "o.s.", "pedido", "ped", "orcamento", "orc", "placa", "cliente", "fornecedor",
        "mecanico", "servico", "descricao", "historico", "obs", "observacao", "nf", "nfe", "nro",
        "numero", "doc", "documento",
    }
    bruto = bruto.replace("o.s.", " ").replace("o.s", " ")
    bruto = re.sub(r"[;+|]+", " ", bruto)
    bruto = re.sub(r"\s+e\s+", " ", bruto)
    extra = re.findall(
        r"\b(?:os|pedido|ped|orcamento|orc|placa|nf|nfe|nro|nota)\s*[:.]?\s*(\d+)\b",
        bruto,
    )
    extra += re.findall(r"\b(?:os|pedido|ped|orcamento|orc|nf|nfe|nro)(\d+)\b", bruto)
    bruto = re.sub(r"\b(?:os|pedido|ped|orcamento|orc|placa|nf|nfe|nro)\s*[:.]?\s*(?=\d)", " ", bruto)
    bruto = re.sub(r"\b(?:os|pedido|ped|orcamento|orc|nf|nfe|nro)(?=\d)", " ", bruto)
    valores = _RE_VALOR.findall(bruto)
    bruto = _RE_VALOR.sub(" ", bruto)
    pedacos: list[str] = []
    for parte in re.split(r"[\s,]+", bruto):
        parte = parte.strip(" .:-#")
        if not parte:
            continue
        if re.fullmatch(r"\d{5,}/\d{1,2}", parte):
            pedacos.append(parte.split("/", 1)[0])
            continue
        if re.fullmatch(r"\d{3,}/\d{3,}", parte):
            pedacos.extend(parte.split("/"))
            continue
        pedacos.append(parte)
    pedacos.extend(valores)
    pedacos.extend(extra)
    termos: list[str] = []
    for parte in pedacos:
        if parte in ignorar or (len(parte) < 2 and not parte.isdigit()):
            continue
        if parte not in termos:
            termos.append(parte)
    if termos:
        return termos
    return [texto.strip()] if texto.strip() else []


def _where_lancamento(tipo: str) -> tuple[str, list]:
    params: list = [tipo]
    where = " WHERE tipo = ?"
    opcoes = _opcoes_lancamento(tipo)
    escolhida = _status_conta(st.session_state.get(f"nx_opcao_{tipo}"), opcoes)
    codigo = next((chave for chave, rotulo in opcoes if rotulo == escolhida), "todos")
    where += _sql_opcao_lancamento(codigo, params)
    where += date_clause("vencimento", st.session_state.get("nx_venc_de"), st.session_state.get("nx_venc_ate"), params)
    where += date_clause(
        "data_pagamento", st.session_state.get("nx_baixa_de"), st.session_state.get("nx_baixa_ate"), params
    )
    pessoa = str(st.session_state.get("nx_pessoa") or "").strip()
    if pessoa:
        for palavra in _termos_combinados(pessoa):
            where += " AND " + clausula_documento_financeiro(palavra, params)
    return where, params


def _html_lancamentos(frame: pd.DataFrame, titulo: str) -> str:
    linhas = [
        "<html><head><meta charset='utf-8'><title>Lançamentos</title></head><body>",
        f"<h2>{html.escape(titulo)}</h2>",
        "<table border='1' cellspacing='0' cellpadding='4'>",
        "<tr><th>Código</th><th>Duplicata</th><th>Vencimento</th><th>Nome</th>"
        "<th>Histórico</th><th>Pagamento</th><th>Valor da baixa</th></tr>",
    ]
    for item in frame.head(500).itertuples(index=False):
        linhas.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(texto_limpo(item.codigo)),
                html.escape(texto_limpo(item.duplicata)),
                html.escape(data_br(item.vencimento)),
                html.escape(texto_limpo(item.nome)),
                html.escape(texto_limpo(item.historico)),
                html.escape(data_br(item.data_pagamento)),
                html.escape(brl(item.valor_baixa)),
            )
        )
    if len(frame) > 500:
        linhas.append(f"<tr><td colspan='7'>Impressão limitada às primeiras 500 de {len(frame)} linhas.</td></tr>")
    linhas.append("</table></body></html>")
    return "".join(linhas)


def _dialogos_contas() -> None:
    if st.session_state.get("nx_excluir_id") and not usuario_admin():
        st.session_state.nx_excluir_id = None
    if st.session_state.get("nx_excluir_id"):
        dialogo_excluir_pagar()
    elif st.session_state.get("fin_baixa_id"):
        dialogo_baixa()
    elif st.session_state.get("next_baixa_id"):
        dialogo_baixa_next()
    elif st.session_state.get("nx_baixa_docs"):
        dialogo_baixa_documentos()
    elif st.session_state.get("nx_baixa_lote") is not None or st.session_state.get("nx_baixa_lote_os"):
        dialogo_baixa_lote()
    elif st.session_state.get("nx_os_da_conta") and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()
    elif st.session_state.get("nx_pedido_da_conta") and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()
    elif st.session_state.get("otop_numero") and not st.session_state.get("nx_cli_cliente"):
        dialogo_os_top()
    elif str(st.session_state.get("ultimas_lista") or "").startswith("next"):
        dialogo_ultimas_baixas()


@st.fragment
def _painel_operacao_contas(tipo: str) -> None:
    if _pausar_listas_financeiras():
        _dialogos_contas()
        return
    termo = ""
    params_busca: list = []
    filtro = clausula_pesquisa_next(termo, params_busca)
    limite_recente = (date.today() - timedelta(days=DIAS_EDICAO_BAIXA)).isoformat()
    descricao_sql = "COALESCE(NULLIF(TRIM(historico), ''), NULLIF(TRIM(nome), ''))"
    recentes = query(
        f"""
        SELECT id, codigo, duplicata, {descricao_sql} AS descricao, vencimento,
               valor_liquido AS valor, COALESCE(valor_pago, 0) AS valor_pago,
               data_pagamento AS dt_pagamento, quitado
        FROM next_lancamento
        WHERE tipo = ?
          AND (
            lower(trim(COALESCE(quitado, ''))) = 'sim'
            OR data_pagamento IS NOT NULL
          )
        ORDER BY data_pagamento DESC NULLS LAST, id DESC
        LIMIT {int(LIMITE_BAIXAS_RECENTES)}
        """,
        (tipo,),
    )
    abertas = query(
        f"""
        SELECT id, codigo, duplicata, {descricao_sql} AS descricao,
               COALESCE(NULLIF(TRIM(nome), ''), NULLIF(TRIM(historico), ''), 'Sem identificação') AS cliente,
               vencimento,
               valor_liquido AS valor, COALESCE(valor_pago, 0) AS valor_pago,
               juros, multa, quitado
        FROM next_lancamento
        WHERE tipo = ?
          AND lower(COALESCE(quitado, '')) <> 'sim'
          {filtro}
        ORDER BY CASE WHEN vencimento IS NULL THEN 1 ELSE 0 END, vencimento, codigo
        """,
        tuple([tipo, *params_busca]),
    )
    if tipo == "receber" and not abertas.empty:
        abertas = ordenar_contas_receber(abertas)
    vencimento = pd.to_datetime(abertas["vencimento"], errors="coerce") if not abertas.empty else pd.Series(dtype="datetime64[ns]")
    vencidas_mask = vencimento.notna() & (vencimento < pd.Timestamp(date.today()))
    vencidas = abertas.loc[vencidas_mask] if not abertas.empty else abertas
    a_vencer = abertas.loc[~vencidas_mask] if not abertas.empty else abertas
    if tipo == "receber":
        if not vencidas.empty:
            vencidas = vencidas.copy()
            vencidas["juros"] = 0
            vencidas["multa"] = 0
        if not a_vencer.empty:
            a_vencer = a_vencer.copy()
            a_vencer["juros"] = 0
            a_vencer["multa"] = 0
    elif tipo == "pagar":
        if not vencidas.empty:
            vencidas = vencidas.copy()
            vencidas["juros"] = 0
        if not a_vencer.empty:
            a_vencer = a_vencer.copy()
            a_vencer["juros"] = 0

    def total_lista(contas: pd.DataFrame) -> float:
        if contas.empty:
            return 0.0
        return round(
            sum(
                valor_divida_exibida(
                    registro.valor,
                    registro.valor_pago,
                    getattr(registro, "juros", 0),
                    getattr(registro, "multa", 0),
                )
                for registro in contas.itertuples(index=False)
            ),
            2,
        )

    aviso = st.session_state.pop("next_baixa_aviso", None)
    aviso_texto = st.session_state.pop("next_baixa_aviso_texto", None)
    if aviso:
        st.success(aviso_texto or f"{inteiro(aviso)} conta(s) atualizada(s).")
    elif aviso == 0:
        st.info("Nenhuma alteração para salvar.")
    if tipo == "receber":
        st.caption("Na busca, o valor do cliente fica separado em contas vencidas e contas a vencer.")
        mostrar_totais_cliente(abertas)
    if tipo == "receber":
        coluna_vencidas = st.container()
        coluna_avencer = st.container()
    else:
        coluna_vencidas = st.container()
        coluna_avencer = None
    with coluna_vencidas:
        st.html('<div id="next-vencidas" style="scroll-margin-top:80px"></div>')
        titulo_central(nome_lista_next(tipo, True))
        v1, v2 = st.columns(2)
        v1.metric("Quantidade", inteiro(len(vencidas)))
        v2.metric("Valor", brl(total_lista(vencidas)))
        if vencidas.empty:
            st.info("Nenhuma conta vencida.")
        else:
            st.caption(
                (
                    "As que venceram nos últimos 3 dias ficam no topo, da mais recente para a mais antiga. "
                    "Depois vêm as que estão vencidas há mais tempo. O número de dias fica em destaque. "
                    if tipo == "receber"
                    else "Estas contas já passaram do vencimento e ainda não foram quitadas. "
                )
                + "Pedido abre o pedido de venda. Baixar abre juros e multa."
                + (
                    " O.S. reúne Os Top, Os Int. e Os Nex."
                    if tipo == "receber"
                    else ""
                )
            )
            listar_next_abertas(
                vencidas,
                chave_ids="nx_ids_vencidas",
                chave_click="nx_click_baixar_vencidas",
                ao_clicar=click_baixar_vencidas,
                alt="Contas vencidas do Next",
                vermelho=True,
                mostrar_vinculo=tipo == "receber",
                mostrar_excluir=tipo == "pagar",
                tipo=tipo,
            )
    if tipo == "pagar":
        listar_pagar_a_vencer_por_mes(a_vencer, total_lista)
    else:
        with coluna_avencer:
            st.html('<div id="next-avencer" style="scroll-margin-top:80px"></div>')
            titulo_central(nome_lista_next(tipo, False))
            a1, a2 = st.columns(2)
            a1.metric("Quantidade", inteiro(len(a_vencer)))
            a2.metric("Valor", brl(total_lista(a_vencer)))
            if a_vencer.empty:
                st.info("Nenhuma conta em aberto por vencer.")
            else:
                st.caption(
                    "No dia seguinte ao vencimento, se não forem quitadas, passam para a lista vermelha. "
                    "Pedido abre o pedido de venda. "
                    "O.S. reúne Os Top, Os Int. e Os Nex."
                )
                listar_next_abertas(
                    a_vencer,
                    chave_ids="nx_ids_avencer",
                    chave_click="nx_click_baixar_avencer",
                    ao_clicar=click_baixar_avencer,
                    alt="Contas a vencer do Next",
                    mostrar_vinculo=True,
                    tipo=tipo,
                )
    st.html('<div id="next-recentes" style="scroll-margin-top:80px"></div>')
    st.subheader("Documentos baixados")
    if len(recentes) >= LIMITE_BAIXAS_RECENTES:
        texto_recentes = (
            f"As {inteiro(LIMITE_BAIXAS_RECENTES)} baixas mais recentes deste menu, da mais nova para a mais antiga. "
            "As mais antigas continuam na pesquisa e em Todas as contas. "
        )
    else:
        texto_recentes = "Documentos já baixados neste menu, da baixa mais nova para a mais antiga. "
    st.caption(
        texto_recentes
        + "O valor pago é o da baixa. Ver documento abre a ficha. Reabrir baixa ajusta juros, multa e pagamento."
    )
    if recentes.empty:
        st.info("Nenhum documento baixado neste menu.")
    else:
        r1, r2 = st.columns(2)
        r1.metric("Documentos baixados", inteiro(len(recentes)))
        r2.metric("Valor dessas baixas", brl(recentes["valor_pago"].sum()))
        listar_next_recentes(recentes, mostrar_vinculo=tipo == "receber", tipo=tipo)
    exp_todas = st.expander("Todas as contas", on_change="rerun")
    if exp_todas.open:
        with exp_todas:
            _corpo_todas_contas(tipo, limite_recente, descricao_sql)
    _dialogos_contas()


def _corpo_todas_contas(tipo: str, limite_recente: str, descricao_sql: str) -> None:
    termo = ""
    st.html('<div id="next-todas" style="scroll-margin-top:80px"></div>')
    if tipo == "receber":
        st.caption(
            "No topo ficam, por 3 dias, as contas que acabaram de vencer, da mais recente para a mais antiga. "
            "Em seguida vêm as vencidas há mais tempo. O número de dias fica em destaque. A pesquisa usa a mesma ordem."
        )
    else:
        st.caption(
            f"Contas pagas nos últimos {DIAS_EDICAO_BAIXA} dias ficam no topo, "
            "da baixa mais nova para a mais antiga. Depois desse prazo elas seguem a ordem de vencimento."
        )
    quadro_quitado = query(
        """
        SELECT DISTINCT quitado
        FROM next_lancamento
        WHERE quitado IS NOT NULL AND TRIM(quitado) <> ''
        ORDER BY 1
        """
    )
    quitados = [str(valor) for valor in quadro_quitado.iloc[:, 0].tolist()] if not quadro_quitado.empty else ["Nao", "Sim"]
    with st.form("filtro_todas_contas"):
        f1, f2, f3 = st.columns([2, 1, 1])
        texto = f1.text_input(
            "Pesquisar",
            placeholder="Código, nome, NF-e, NFS-e, histórico, observação ou valor. Pode combinar.",
            key="busca_next_fin",
            persist_state="session",
        )
        quitado = f2.multiselect(
            "Quitado",
            quitados,
            key="quitado_next_fin",
            persist_state="session",
        )
        limite = f3.slider(
            "Máximo de linhas",
            50,
            5000,
            500,
            50,
            key="limite_next_fin",
            persist_state="session",
        )
        d1, d2 = st.columns(2)
        inicio = d1.date_input(
            "Vencimento de",
            value=None,
            key="next_de_fin",
            format="DD/MM/YYYY",
            persist_state="session",
        )
        fim = d2.date_input(
            "Vencimento até",
            value=None,
            key="next_ate_fin",
            format="DD/MM/YYYY",
            persist_state="session",
        )
        st.form_submit_button("Buscar", type="primary")
    params: list = [tipo]
    where = " WHERE tipo = ?"
    where += clausula_pesquisa_next(termo, params)
    for palavra in _termos_combinados(texto):
        where += " AND " + clausula_documento_financeiro(palavra, params)
    where += in_clause("quitado", quitado, params)
    where += date_clause("vencimento", inicio, fim, params)
    totais = query(
        f"""
        SELECT COUNT(*) AS n, SUM(valor_liquido) AS valor, SUM(valor_pago) AS pago,
               SUM(valor_liquido - COALESCE(valor_pago, 0)) AS aberto
        FROM next_lancamento{where}
        """,
        tuple(params),
    )
    recebida = (
        "lower(COALESCE(quitado, '')) = 'sim' "
        "AND substr(COALESCE(CAST(data_pagamento AS TEXT), ''), 1, 10) >= ?"
    )
    if tipo == "receber":
        ordem_sql = """
            CASE
                WHEN lower(COALESCE(quitado, '')) = 'sim' OR vencimento IS NULL THEN 3
                WHEN CAST(vencimento AS date) < CURRENT_DATE
                 AND CAST(vencimento AS date) >= CURRENT_DATE - INTERVAL '3 days' THEN 0
                WHEN CAST(vencimento AS date) < CURRENT_DATE THEN 1
                ELSE 2
            END,
            CASE
                WHEN lower(COALESCE(quitado, '')) <> 'sim'
                 AND CAST(vencimento AS date) < CURRENT_DATE
                 AND CAST(vencimento AS date) >= CURRENT_DATE - INTERVAL '3 days'
                THEN CAST(vencimento AS date)
            END DESC NULLS LAST,
            CASE
                WHEN lower(COALESCE(quitado, '')) <> 'sim'
                 AND CAST(vencimento AS date) < CURRENT_DATE - INTERVAL '3 days'
                THEN CAST(vencimento AS date)
            END ASC NULLS LAST,
            CAST(vencimento AS date) ASC NULLS LAST, codigo
        """
        params_ordem: list = []
    else:
        ordem_sql = f"""
            CASE WHEN lower(COALESCE(quitado, '')) <> 'sim' THEN 0 ELSE 1 END,
            CASE WHEN {recebida} THEN 0 ELSE 1 END,
            CASE WHEN {recebida} THEN data_pagamento END DESC,
            CASE WHEN vencimento IS NULL THEN 1 ELSE 0 END,
            vencimento, codigo
        """
        params_ordem = [limite_recente, limite_recente]
    frame = query(
        f"""
        SELECT id, codigo, {descricao_sql} AS descricao, duplicata, vencimento, quitado,
               valor_liquido AS valor, COALESCE(valor_pago, 0) AS valor_pago,
               data_pagamento AS dt_pagamento
        FROM next_lancamento{where}
        ORDER BY {ordem_sql}
        LIMIT ?
        """,
        tuple([*params, *params_ordem, int(limite)]),
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Linhas no filtro", inteiro(totais.iat[0, 0] or 0))
    m2.metric("Valor filtrado", brl(totais.iat[0, 1]))
    m3.metric("Valor baixado", brl(totais.iat[0, 2]))
    if tipo == "receber" and not frame.empty:
        frame = ordenar_contas_receber(frame)
    if not frame.empty:
        frame = frame.copy()
        frame.insert(
            list(frame.columns).index("descricao") + 1,
            "Notas",
            [texto or "—" for texto in serie_notas_lancamento(frame, tipo)],
        )
    tabela_next(frame, "fin", destacar_dias=tipo == "receber", excluir=tipo == "pagar")


@st.dialog("O. TOP", width="small", on_dismiss=fechar_os_top)
def dialogo_os_top() -> None:
    numero = str(st.session_state.get("otop_numero") or "").strip()
    if not numero:
        return
    st.info(mensagem_os_top(numero), title=f"O. TOP {numero}")
    botao_oficina_top("link_dialogo_os_top")


def _escolher_conta(conta: str) -> None:
    if st.session_state.get("nx_visualizar") == conta:
        return
    st.session_state.nx_visualizar = conta
    st.session_state.next_fin_lista = "pagar" if conta == "Contas a pagar" else "receber"
    st.rerun()


def _sair_contas() -> None:
    st.session_state.tela_next = "visao"
    st.session_state.menu_next_aberto = "Início"
    st.session_state.tela_next_rotulo = "Início"


def painel_contas_next() -> None:
    for chave in ("nx_pessoa", "nx_venc_de", "nx_venc_ate", "nx_baixa_de", "nx_baixa_ate"):
        st.session_state.setdefault(chave, "" if chave == "nx_pessoa" else None)
    st.session_state.setdefault("nx_busca_feita", False)
    if st.session_state.get("nx_visualizar") not in {"Contas a pagar", "Contas a receber"}:
        lista = st.session_state.get("next_fin_lista") or "receber"
        st.session_state.nx_visualizar = "Contas a pagar" if lista == "pagar" else "Contas a receber"
    st.html(
        """
        <style>
        .st-key-nx_btn_pagar button,
        .st-key-nx_btn_receber button {
          min-height: 2.75rem;
          min-width: 7.5rem;
          font-size: 1rem !important;
          font-weight: 700 !important;
          letter-spacing: 0;
          border-width: 2px !important;
        }
        .st-key-nx_btn_pagar button p,
        .st-key-nx_btn_receber button p,
        .st-key-nx_btn_pagar [data-testid="stMarkdownContainer"],
        .st-key-nx_btn_receber [data-testid="stMarkdownContainer"] {
          font-size: 1rem !important;
          font-weight: 700 !important;
          line-height: 1.2 !important;
          white-space: nowrap !important;
          overflow: visible !important;
          text-overflow: clip !important;
          width: auto !important;
          min-width: max-content !important;
          max-width: none !important;
          text-align: center !important;
        }
        .st-key-nx_btn_receber button,
        .st-key-nx_btn_receber button p {
          color: #f4fbf7 !important;
          -webkit-text-fill-color: #f4fbf7 !important;
        }
        .st-key-ultimas_nx_contas button,
        .st-key-ultimas_nx_contas button p {
          font-size: 1.35rem !important;
          font-weight: 800 !important;
        }
        .st-key-ultimas_nx_contas button {
          min-height: 3.4rem;
          white-space: nowrap;
        }
        </style>
        """
    )
    cabeca, ultimas, conta, voltar = st.columns([1.15, 1.7, 3.2, 0.75], vertical_alignment="center")
    cabeca.subheader("Lançamentos")
    atual = st.session_state.nx_visualizar
    if ultimas.button("Últimas baixas", key="ultimas_nx_contas", width="stretch"):
        st.session_state.ultimas_lista = "next:pagar" if atual == "Contas a pagar" else "next:receber"
    pagar, receber = conta.columns(2, vertical_alignment="center")
    pagar.button(
        "Pagar",
        key="nx_btn_pagar",
        type="primary" if atual == "Contas a pagar" else "secondary",
        width=150,
        on_click=_escolher_conta,
        args=("Contas a pagar",),
    )
    receber.button(
        "Receber",
        key="nx_btn_receber",
        type="primary" if atual == "Contas a receber" else "secondary",
        width=150,
        on_click=_escolher_conta,
        args=("Contas a receber",),
    )
    voltar.button("Voltar", width="stretch", on_click=_sair_contas)
    tipo = "pagar" if st.session_state.nx_visualizar == "Contas a pagar" else "receber"
    st.session_state.next_fin_lista = tipo
    opcoes = _opcoes_lancamento(tipo)
    st.session_state[f"nx_opcao_{tipo}"] = _status_conta(st.session_state.get(f"nx_opcao_{tipo}"), opcoes)
    with st.container(border=True):
        with st.form("nx_filtro_contas", border=False):
            busca, status = st.columns([3.2, 1.3], vertical_alignment="bottom")
            busca.text_input(
                "Buscar",
                key="nx_pessoa",
                placeholder=(
                    "Fornecedor, número da NF-e, histórico ou valor. Pode combinar."
                    if tipo == "pagar"
                    else "Cliente, placa, O.S., pedido, NF-e, NFS-e ou valor. Pode combinar."
                ),
            )
            status.selectbox(
                "Status",
                [rotulo for _chave, rotulo in opcoes],
                key=f"nx_opcao_{tipo}",
            )
            venc_de, venc_ate, baixa_de, baixa_ate, buscar, limpar = st.columns(
                [1, 1, 1, 1, 0.7, 0.7], vertical_alignment="bottom"
            )
            venc_de.date_input("Vencimento de", format="DD/MM/YYYY", key="nx_venc_de")
            venc_ate.date_input("Vencimento até", format="DD/MM/YYYY", key="nx_venc_ate")
            baixa_de.date_input("Baixa de", format="DD/MM/YYYY", key="nx_baixa_de")
            baixa_ate.date_input("Baixa até", format="DD/MM/YYYY", key="nx_baixa_ate")
            buscou = buscar.form_submit_button("Buscar", type="primary", width="stretch")
            limpar.form_submit_button("Limpar", width="stretch", on_click=_limpar_busca_contas)
        st.caption(
            "Combine fornecedor, número da nota, termos do histórico e valor da dívida. Também combina com vencimento, baixa e status."
            if tipo == "pagar"
            else "Combine cliente, placa, número da O.S., do pedido, do orçamento, da NF-e, da NFS-e, serviço, mecânico e valor da dívida. "
            "Também combina com vencimento, baixa e status."
        )
    if buscou:
        st.session_state.nx_busca_feita = True
        st.session_state.nx_busca_tipo = tipo
    buscar = bool(st.session_state.get("nx_busca_feita")) and st.session_state.get("nx_busca_tipo") == tipo
    frame = pd.DataFrame()
    if buscar and not _pausar_listas_financeiras():
        where, params = _where_lancamento(tipo)
        frame = query(
            f"""
            SELECT codigo, duplicata, vencimento, nome, historico, obs_conta, data_pagamento,
                   valor_baixa, COALESCE(valor_liquido, 0) AS valor_liquido,
                   COALESCE(valor_pago, 0) AS valor_pago, quitado, id
            FROM next_lancamento
            {where}
            ORDER BY CASE WHEN vencimento IS NULL THEN 1 ELSE 0 END, vencimento, codigo
            """,
            tuple(params),
        )
        if tipo == "receber" and not frame.empty:
            frame = frame.copy()
            frame["_aberto_vinculo"] = [
                str(situacao or "").strip().casefold() != "sim"
                for situacao in frame["quitado"]
            ]
        if not frame.empty:
            abertos = frame["_aberto_vinculo"].tolist() if "_aberto_vinculo" in frame.columns else None
            frame = ordenar_busca_lancamento(frame, abertos)
        pago = pd.to_numeric(frame["valor_pago"], errors="coerce").fillna(0)
        baixa_planilha = pd.to_numeric(frame["valor_baixa"], errors="coerce").fillna(0)
        divida = pd.to_numeric(frame["valor_liquido"], errors="coerce").fillna(0)
        quitado_flag = frame["quitado"].map(lambda valor: str(valor or "").strip().casefold() == "sim")
        if "_aberto_vinculo" in frame.columns:
            quitado_flag = [not bool(valor) for valor in frame["_aberto_vinculo"].tolist()]
        dias_resultado = [
            dias_em_atraso(vencimento, "Nao" if not flag else "Sim")
            for vencimento, flag in zip(frame["vencimento"], quitado_flag, strict=True)
        ]
        mascara_vencido = pd.Series([dia is not None for dia in dias_resultado], index=divida.index)
        pedidos = [numero_pedido_texto(valor) for valor in frame["historico"].tolist()]
        st.session_state.nx_ids_lancamento = [int(valor) for valor in frame["id"].tolist()]
        st.session_state.nx_modo_lancamento = ["ver" if flag else "baixar" for flag in quitado_flag]
        st.session_state.nx_pedidos_lancamento = pedidos
        leve = len(frame) > LIMITE_GRADE_IMAGEM
        mapa_pedido = mapa_total_pedidos(pedidos)
        altura_card = 0
        if tipo == "receber":
            os_next, os_oficina, os_top = rotulos_os_pedido(pedidos)
            st.session_state.nx_os_next_lancamento = os_next
            st.session_state.nx_os_oficina_lancamento = os_oficina
            st.session_state.nx_os_top_lancamento = os_top
            mapa_oficina = mapa_aberto_os_oficina(os_oficina)
            grupos_pedido = [_linhas_numero(pedido, mapa_pedido, "PV") for pedido in pedidos]
            grupos_os = [
                _linhas_os(proximo, oficina, topo, mapa_oficina)
                for proximo, oficina, topo in zip(os_next, os_oficina, os_top, strict=True)
            ]
            pedidos_tela, os_tela, altura_card = preparar_cartoes(grupos_pedido, grupos_os)
            abertos_next = _codigos_receber_abertos()
            st.session_state.nx_os_aberta_lancamento = [
                _chaves_os_abertas(oficina, proximo, mapa_oficina, abertos_next)
                for proximo, oficina in zip(os_next, os_oficina, strict=True)
            ]
            leve = False
        else:
            os_next = []
            os_oficina = [""] * len(quitado_flag)
            os_top = []
            mapa_oficina = {}
            if leve:
                pedidos_tela = _sem_vazio(com_uma_linha(pedidos, mapa_pedido, "PV"))
            else:
                grupos_pedido = [_linhas_numero(pedido, mapa_pedido, "PV") for pedido in pedidos]
                pedidos_tela, _, altura_card = preparar_cartoes(grupos_pedido)
            os_tela = []
        saldos_parcela = [
            0.0 if flag else round(max(0.0, float(valor) - float(recebido)), 2)
            for flag, valor, recebido in zip(quitado_flag, divida.tolist(), pago.tolist(), strict=True)
        ]
        if tipo == "receber":
            valores_parcela = [round(float(valor), 2) for valor in divida.tolist()]
        else:
            valores_parcela = saldos_parcela
        serie_total = pd.Series(saldos_parcela, index=divida.index)
        vencido_valor = float(serie_total[mascara_vencido].sum()) if len(serie_total) else 0.0
        aberto_valor = float(serie_total[~mascara_vencido].sum()) if len(serie_total) else 0.0
        titulo_busca, total_vencido, total_aberto = st.columns([2.2, 1.5, 1.7], vertical_alignment="center")
        titulo_busca.markdown(f"**Registros encontrados ({inteiro(len(frame))})**")
        total_vencido.markdown(
            f":red[**Vencidos** {inteiro(int(mascara_vencido.sum()))} · {brl(vencido_valor)}]"
        )
        total_aberto.markdown(
            f"**Não vencidos** {inteiro(int((~mascara_vencido).sum()))} · {brl(aberto_valor)}"
        )
        grade = {
            "Código": frame["codigo"].map(lambda valor: texto_limpo(valor) or "—"),
            "Duplicata": frame["duplicata"].map(lambda valor: texto_limpo(valor) or "—"),
            "Data Vencto.": frame["vencimento"].map(data_br),
            "Dias vencidos": dias_resultado,
            "Nome/Razão Social": frame["nome"].map(lambda valor: texto_limpo(valor) or "—"),
            "Histórico Lançamento": frame["historico"].map(lambda valor: texto_limpo(valor) or "—"),
            "Notas": [
                texto or "—"
                for texto in serie_notas_lancamento(
                    pd.DataFrame({"descricao": frame["historico"], "duplicata": frame["duplicata"]}),
                    tipo,
                )
            ],
            "Observação": frame["obs_conta"].map(texto_banco),
            "Data pagto.": frame["data_pagamento"].map(lambda valor: data_br(valor) or "—"),
            "Valor da Baixa": pago.where(pago > 0, baixa_planilha),
            "Pedido": pedidos_tela,
        }
        if tipo == "receber":
            grade["O.S."] = os_tela
            marcas_os = {str(valor) for valor in (st.session_state.get("nx_lote_os") or [])}
            grade["Marcar O.S."] = [
                _marcador(bool(chaves) and all(chave in marcas_os for chave in chaves), altura_card)
                if chaves
                else None
                for chaves in st.session_state.nx_os_aberta_lancamento
            ]
        nome_valor = "Valor da parcela" if tipo == "receber" else "Valor total da dívida"
        grade[nome_valor] = valores_parcela
        if tipo == "receber":
            marcados = {int(valor) for valor in (st.session_state.get("nx_lote_marcados") or [])}
            grade["Marcar"] = [
                None
                if flag
                else _marcador(int(conta_id) in marcados, altura_card)
                for flag, conta_id in zip(quitado_flag, frame["id"].tolist(), strict=True)
            ]
        grade["Documento"] = ["Ver documento" if flag else "Baixar" for flag in quitado_flag]
        if tipo == "pagar" and usuario_admin():
            rotulos_excluir = [None if flag else "Excluir" for flag in quitado_flag]
            if any(rotulos_excluir):
                grade["Excluir"] = rotulos_excluir
        visivel = pd.DataFrame(grade)
        st.caption(
            "Observação é o texto de dscobservacoes, ao lado do histórico. "
            "Valor da Baixa é o valor pago neste painel. "
            + (
                "Valor da parcela é o valor desta duplicata, sem somar as outras parcelas do pedido. "
                "O cartão do pedido mostra o total do pedido. "
                if tipo == "receber"
                else "Valor total da dívida é o saldo em aberto deste documento. "
            )
            + "Data pagto. é a data em que o documento foi pago. "
            "Baixar abre juros, multa e o pagamento. Ver documento abre a ficha do que já foi baixado."
            + (
                " O marcador da conta e o da O.S. aparecem só quando estão em aberto. "
                "Baixar selecionados abre a conferência da data e do valor, e a baixa só grava ao confirmar. "
                "Pedido abre o pedido. O.S. reúne Os Top, Os Int. e Os Nex."
                if tipo == "receber"
                else ""
            )
        )
        tabela = visivel
        if not leve and "Dias vencidos" in visivel.columns:
            tabela = pintar_dias_vencidos(
                tabela,
                "Dias vencidos",
                {"Pedido", "O.S.", nome_valor, "Documento", "Excluir", "Marcar", "Marcar O.S."},
                VERMELHO,
            )
        chave_grade = f"nx_grade_lancamento_{tipo}"
        clique_rotulo = None if leve else _celula_da_grade(chave_grade)
        config_grade = {
                "Código": st.column_config.TextColumn("Código", width=64),
                "Duplicata": st.column_config.TextColumn("Duplicata", width=72),
                "Data Vencto.": st.column_config.TextColumn("Data Vencto.", width=86),
                "Dias vencidos": st.column_config.NumberColumn("Dias vencidos", format="%d", width=56),
                "Nome/Razão Social": st.column_config.TextColumn("Nome/Razão Social", width=140),
                "Histórico Lançamento": st.column_config.TextColumn("Histórico Lançamento", width=160),
                "Notas": st.column_config.TextColumn(
                    "Notas",
                    width=170,
                    help="NF-e de produto ou NFS-e de serviço vinculada ao lançamento.",
                ),
                "Observação": st.column_config.TextColumn(
                    "Observação",
                    width=220,
                    help="Texto de dscobservacoes, como está no lançamento.",
                ),
                "Data pagto.": st.column_config.TextColumn("Data pagto.", width=108),
                "Valor da Baixa": st.column_config.NumberColumn("Valor da Baixa", format="R$ %.2f", width=82),
                "Pedido": coluna_numero(
                    leve,
                    "Pedido",
                    _LARGURA_PEDIDO,
                    "Clique para abrir o pedido. O valor é o total do pedido.",
                    click_pedido_lancamento,
                    "nx_click_pedido_grade",
                ),
                "O.S.": (
                    coluna_os_botao("nx_click_os_lancamento")
                    if leve
                    else coluna_rotulo(
                        "O.S.",
                        _LARGURA_OS,
                        "Nome em cima e código embaixo. Clique para abrir a O.S.",
                    )
                ),
                "Marcar O.S.": st.column_config.ImageColumn(
                    "Marcar O.S.",
                    width=78,
                    help="Marca a O.S. em aberto desta linha para a baixa em lote.",
                ),
                "Marcar": st.column_config.ImageColumn(
                    "Marcar",
                    width=70,
                    help="Marca este documento em aberto para a baixa em lote.",
                ),
                nome_valor: st.column_config.NumberColumn(
                    nome_valor,
                    format="R$ %.2f",
                    width=110,
                    help=(
                        "Valor desta parcela."
                        if tipo == "receber"
                        else "Saldo em aberto deste documento."
                    ),
                ),
                "Documento": st.column_config.ButtonColumn(
                    "Documento",
                    type="primary",
                    width=84,
                    help="Abre a baixa. Se a linha tiver pedido e O.S., mostra os dois documentos.",
                    on_click=click_lancamento_grade,
                    key="nx_click_lancamento",
                ),
                "Excluir": st.column_config.ButtonColumn(
                    "Excluir",
                    width="small",
                    help="Exclui este documento de contas a pagar. Somente o administrador.",
                    on_click=_clique_excluir_pagar("nx_ids_lancamento", "nx_click_excluir_lancamento"),
                    key="nx_click_excluir_lancamento",
                ),
        }
        if tipo != "receber":
            config_grade.pop("O.S.", None)
            config_grade.pop("Marcar", None)
            config_grade.pop("Marcar O.S.", None)
        if tipo == "receber" and altura_card:
            altura_grade = altura_card
        else:
            altura_grade = 36 if leve else ALTURA_LINHA_ROTULO
        if tipo == "pagar":
            config_grade["Histórico Lançamento"] = st.column_config.TextColumn(
                "Histórico Lançamento",
                width=_LARGURA_HISTORICO,
                help="Histórico completo do lançamento.",
            )
            config_grade["Observação"] = st.column_config.TextColumn(
                "Observação",
                width=_LARGURA_OBSERVACAO,
                help="Texto de dscobservacoes, como está no lançamento.",
            )
            altura_grade = altura_textos_pagar(
                grade["Histórico Lançamento"],
                grade["Observação"],
                altura_grade,
            )
        opcoes_grade = {
            "width": "stretch",
            "hide_index": True,
            "height": 420 if altura_grade <= 160 else min(720, altura_grade + 48),
            "row_height": altura_grade,
            "key": chave_grade,
            "column_config": config_grade,
            "alt": "Lançamentos a pagar e receber",
        }
        if tipo == "receber" or not leve:
            opcoes_grade["on_select"] = "rerun"
            opcoes_grade["selection_mode"] = "single-cell"
        if leve and len(frame) > 1000:
            opcoes_grade["lazy"] = True
        if tipo == "receber":
            aviso_lote = st.session_state.pop("nx_lote_aviso", None)
            if aviso_lote:
                st.warning(aviso_lote)
            _, acao_lote = st.columns([3.4, 1.2])
            acao_lote.button(
                "Baixar selecionados",
                type="primary",
                width="stretch",
                key="nx_btn_baixa_lote",
                on_click=_abrir_lote_receber,
                help="Abre a conferência das contas marcadas. A baixa só grava depois da confirmação.",
            )
        mostrar_planilha(tabela, **opcoes_grade)
        if clique_rotulo and clique_rotulo[1] in {"Marcar", "Marcar O.S."}:
            _alternar_marca_linha(clique_rotulo[0], clique_rotulo[1])
            st.rerun()
        elif clique_rotulo:
            _despachar_clique_grade(
                clique_rotulo[0],
                clique_rotulo[1],
                ids=list(st.session_state.get("nx_ids_lancamento") or []),
                pedidos=pedidos,
                os_next=os_next,
                os_oficina=os_oficina,
                os_top=os_top,
            )
        i1, i2, i3 = st.columns([1, 1, 2])
        i1.download_button(
            "Excel",
            data=visivel.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"lancamentos_{tipo}.csv",
            mime="text/csv",
            width="stretch",
        )
        if i2.button("Impr", width="stretch"):
            disparar_impressao(_html_lancamentos(frame, f"Lançamentos a {tipo}"))
        codigo_abrir = i3.text_input(
            "Código para abrir",
            key="nx_abrir_codigo",
            placeholder="Código do lançamento",
            label_visibility="collapsed",
        )
        if i3.button("Abrir lançamento", width="stretch") and str(codigo_abrir or "").strip():
            achado = query(
                """
                SELECT id FROM next_lancamento
                WHERE tipo = ? AND trim(codigo) = trim(?)
                ORDER BY id
                LIMIT 1
                """,
                (tipo, str(codigo_abrir).strip()),
            )
            if achado.empty:
                st.info("Não há lançamento com esse código neste tipo de conta.")
            else:
                conta = buscar_next(int(achado.iat[0, 0]))
                quitado = conta is not None and str(conta["quitado"] or "").strip().casefold() == "sim"
                abrir_baixa_next(int(achado.iat[0, 0]), False, quitado)
    _painel_operacao_contas(tipo)


def abrir_financeiro_vinculado(termo: str) -> None:
    st.session_state.cruz_doc_id = None
    st.session_state.nx_os_da_conta = False
    st.session_state.nx_pedido_da_conta = False
    st.session_state.next_baixa_id = None
    st.session_state.fin_os_aberta = None
    st.session_state.fin_os_perguntar = None
    st.session_state.modulo = "pv"
    st.session_state.tela_next = "receber"
    st.session_state.menu_next_aberto = "Financeiro"
    st.session_state.tela_next_rotulo = "Financeiro · Contas a receber"
    st.session_state.next_fin_lista = "receber"
    st.session_state.nx_visualizar = "Contas a receber"
    st.session_state.nx_pessoa = str(termo or "").strip()
    st.session_state.nx_busca_hist = False
    st.session_state.nx_duplicata = ""
    st.session_state.nx_documento = ""
    st.session_state.nx_venc_de = None
    st.session_state.nx_venc_ate = None
    st.session_state.nx_baixa_de = None
    st.session_state.nx_baixa_ate = None
    st.session_state.nx_emis_de = None
    st.session_state.nx_emis_ate = None
    st.session_state.nx_opcao_receber = "Todas"
    st.session_state.nx_busca_feita = True
    st.session_state.nx_busca_tipo = "receber"


def botao_financeiro_vinculado(termo: str, chave: str) -> None:
    texto = str(termo or "").strip()
    if not texto:
        return
    st.button(
        "Financeiro da O.S./Pedido",
        key=chave,
        on_click=abrir_financeiro_vinculado,
        args=(texto,),
        help="Abre as contas a receber deste documento para consulta e baixa",
    )


def ir_contas_receber() -> None:
    st.session_state.tela_next = "receber"
    st.session_state.menu_next_aberto = "Financeiro"
    st.session_state.tela_next_rotulo = "Financeiro · Contas a receber"
    st.session_state.next_fin_lista = "receber"
    st.session_state.nx_visualizar = "Contas a receber"
    st.session_state.nx_busca_feita = False


def ir_contas_pagar() -> None:
    st.session_state.tela_next = "pagar"
    st.session_state.menu_next_aberto = "Financeiro"
    st.session_state.tela_next_rotulo = "Financeiro · Contas a pagar"
    st.session_state.next_fin_lista = "pagar"
    st.session_state.nx_visualizar = "Contas a pagar"
    st.session_state.nx_busca_feita = False


def origem_next() -> None:
    origem = query(
        """
        SELECT origem_arquivo AS arquivo,
               CASE tipo WHEN 'pagar' THEN 'Despesa' ELSE 'Receita' END AS aba,
               COUNT(*) AS registros,
               MAX(importado_em) AS importado_em
        FROM next_lancamento
        GROUP BY origem_arquivo, tipo
        ORDER BY origem_arquivo
        """
    )
    if origem.empty:
        return
    with st.expander("Origem da importação"):
        mostrar_planilha(format_frame(origem), width="stretch", hide_index=True)


def _cartao_caixa(titulo: str, valor: str, detalhe: str, fundo: str, borda: str, tinta: str) -> str:
    return (
        f'<div style="background:{fundo};border:2px solid {borda};border-radius:14px;padding:16px 18px;min-height:118px;">'
        f'<div style="font-size:0.92rem;color:{tinta};font-weight:700;">{titulo}</div>'
        f'<div style="font-size:1.85rem;line-height:1.15;color:{tinta};font-weight:800;margin-top:4px;">{valor}</div>'
        f'<div style="color:{tinta};margin-top:6px;">{detalhe}</div>'
        "</div>"
    )


def _celula_faixa(quadro: pd.DataFrame, tipo: str, nome: str):
    if quadro.empty or tipo not in quadro.index:
        return 0
    valor = quadro.at[tipo, nome]
    if valor is None or pd.isna(valor):
        return 0
    return valor


def visao_next() -> None:
    mostrar_lembrete_next()
    st.caption(
        "Posição de caixa do Next. O que foi baixado neste painel permanece. "
        "A idade da dívida usa só as contas que ainda não foram quitadas."
    )
    quadro = query(
        """
        SELECT tipo,
               COUNT(*) FILTER (WHERE aberto) AS abertas,
               COALESCE(SUM(saldo) FILTER (WHERE aberto), 0) AS saldo,
               COUNT(*) FILTER (WHERE aberto AND vencimento > CURRENT_DATE) AS vencer_n,
               COALESCE(SUM(saldo) FILTER (WHERE aberto AND vencimento > CURRENT_DATE), 0) AS vencer_v,
               COUNT(*) FILTER (WHERE aberto AND vencimento = CURRENT_DATE) AS hoje_n,
               COALESCE(SUM(saldo) FILTER (WHERE aberto AND vencimento = CURRENT_DATE), 0) AS hoje_v,
               COUNT(*) FILTER (
                   WHERE aberto AND vencimento < CURRENT_DATE AND vencimento >= CURRENT_DATE - 30
               ) AS d30_n,
               COALESCE(SUM(saldo) FILTER (
                   WHERE aberto AND vencimento < CURRENT_DATE AND vencimento >= CURRENT_DATE - 30
               ), 0) AS d30_v,
               COUNT(*) FILTER (
                   WHERE aberto AND vencimento < CURRENT_DATE - 30 AND vencimento >= CURRENT_DATE - 60
               ) AS d60_n,
               COALESCE(SUM(saldo) FILTER (
                   WHERE aberto AND vencimento < CURRENT_DATE - 30 AND vencimento >= CURRENT_DATE - 60
               ), 0) AS d60_v,
               COUNT(*) FILTER (
                   WHERE aberto AND vencimento < CURRENT_DATE - 60 AND vencimento >= CURRENT_DATE - 90
               ) AS d90_n,
               COALESCE(SUM(saldo) FILTER (
                   WHERE aberto AND vencimento < CURRENT_DATE - 60 AND vencimento >= CURRENT_DATE - 90
               ), 0) AS d90_v,
               COUNT(*) FILTER (WHERE aberto AND vencimento < CURRENT_DATE - 90) AS d91_n,
               COALESCE(SUM(saldo) FILTER (WHERE aberto AND vencimento < CURRENT_DATE - 90), 0) AS d91_v,
               COUNT(*) FILTER (WHERE aberto AND vencimento IS NULL) AS sem_n,
               COALESCE(SUM(saldo) FILTER (WHERE aberto AND vencimento IS NULL), 0) AS sem_v,
               COUNT(*) FILTER (WHERE baixa) AS baixas_n,
               COALESCE(SUM(valor_pago) FILTER (WHERE baixa), 0) AS baixas_v
        FROM (
            SELECT tipo,
                   vencimento,
                   COALESCE(valor_pago, 0) AS valor_pago,
                   lower(COALESCE(quitado, '')) <> 'sim' AS aberto,
                   COALESCE(baixa_painel, false) AS baixa,
                   ROUND((COALESCE(valor_liquido, 0) - COALESCE(valor_pago, 0))::numeric, 2) AS saldo
            FROM next_lancamento
        ) contas
        GROUP BY tipo
        """
    )
    if not quadro.empty:
        quadro = quadro.set_index("tipo")
    receber_n = int(_celula_faixa(quadro, "receber", "abertas"))
    pagar_n = int(_celula_faixa(quadro, "pagar", "abertas"))
    receber_v = _celula_faixa(quadro, "receber", "saldo")
    pagar_v = _celula_faixa(quadro, "pagar", "saldo")
    baixas_n = int(_celula_faixa(quadro, "receber", "baixas_n")) + int(_celula_faixa(quadro, "pagar", "baixas_n"))
    baixas_v = float(_celula_faixa(quadro, "receber", "baixas_v")) + float(_celula_faixa(quadro, "pagar", "baixas_v"))

    coluna_receber, coluna_pagar = st.columns(2, gap="medium")
    with coluna_receber:
        st.markdown(
            _cartao_caixa(
                "A receber em aberto",
                brl(receber_v),
                f"{inteiro(receber_n)} contas ainda não quitadas",
                "#fff6ed",
                "#c2410c",
                "#7c2d12",
            ),
            unsafe_allow_html=True,
        )
        st.button("Abrir contas a receber", type="primary", on_click=ir_contas_receber, width="stretch")
    with coluna_pagar:
        st.markdown(
            _cartao_caixa(
                "A pagar em aberto",
                brl(pagar_v),
                f"{inteiro(pagar_n)} contas ainda não quitadas",
                "#f4fbf7",
                "#0c6b4d",
                "#084a36",
            ),
            unsafe_allow_html=True,
        )
        st.button("Abrir contas a pagar", type="primary", on_click=ir_contas_pagar, width="stretch")

    st.subheader("Idade da dívida")
    faixas = [
        ("A vencer", "vencer_n", "vencer_v"),
        ("Vence hoje", "hoje_n", "hoje_v"),
        ("1 a 30 dias", "d30_n", "d30_v"),
        ("31 a 60 dias", "d60_n", "d60_v"),
        ("61 a 90 dias", "d90_n", "d90_v"),
        ("Mais de 90 dias", "d91_n", "d91_v"),
        ("Sem vencimento", "sem_n", "sem_v"),
    ]
    idade = pd.DataFrame(
        [
            {
                "faixa": nome,
                "receber_qtd": int(_celula_faixa(quadro, "receber", coluna_qtd)),
                "receber_valor": float(_celula_faixa(quadro, "receber", coluna_valor)),
                "pagar_qtd": int(_celula_faixa(quadro, "pagar", coluna_qtd)),
                "pagar_valor": float(_celula_faixa(quadro, "pagar", coluna_valor)),
            }
            for nome, coluna_qtd, coluna_valor in faixas
        ]
    )
    mostrar_planilha(
        idade,
        width="stretch",
        hide_index=True,
        column_config={
            "faixa": "Faixa",
            "receber_qtd": st.column_config.NumberColumn("Qtd a receber", format="%d"),
            "receber_valor": st.column_config.NumberColumn("A receber", format="R$ %.2f"),
            "pagar_qtd": st.column_config.NumberColumn("Qtd a pagar", format="%d"),
            "pagar_valor": st.column_config.NumberColumn("A pagar", format="R$ %.2f"),
        },
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Baixas feitas neste painel", inteiro(baixas_n), help="Não inclui o histórico antigo da planilha")
    m2.metric("Valor dessas baixas", brl(baixas_v))
    vencido = float(_celula_faixa(quadro, "receber", "d30_v")) + float(_celula_faixa(quadro, "receber", "d60_v"))
    vencido += float(_celula_faixa(quadro, "receber", "d90_v")) + float(_celula_faixa(quadro, "receber", "d91_v"))
    m3.metric("Receita vencida", brl(vencido))

    st.subheader("Últimos 12 meses")
    mensal = query(
        """
        SELECT substr(CAST(vencimento AS TEXT), 1, 7) AS mes,
               SUM(CASE WHEN tipo = 'receber' THEN COALESCE(valor_liquido, 0) ELSE 0 END) AS receitas,
               SUM(CASE WHEN tipo = 'pagar' THEN COALESCE(valor_liquido, 0) ELSE 0 END) AS despesas
        FROM next_lancamento
        WHERE vencimento IS NOT NULL
          AND vencimento >= CURRENT_DATE - 365
        GROUP BY mes
        ORDER BY mes
        """
    )
    if mensal.empty:
        st.caption("Sem vencimentos neste período.")
    else:
        st.line_chart(mensal.set_index("mes")[["receitas", "despesas"]], height=280)

    st.subheader("Maiores saldos a receber")
    top = query(
        """
        SELECT COALESCE(NULLIF(TRIM(nome), ''), NULLIF(TRIM(historico), ''), 'Sem identificação') AS cliente,
               COUNT(*) AS contas,
               ROUND(SUM(COALESCE(valor_liquido, 0) - COALESCE(valor_pago, 0)), 2) AS saldo
        FROM next_lancamento
        WHERE tipo = 'receber'
          AND lower(COALESCE(quitado, '')) <> 'sim'
        GROUP BY 1
        ORDER BY saldo DESC
        LIMIT 10
        """
    )
    if top.empty:
        st.caption("Nenhuma conta a receber em aberto.")
    else:
        mostrar_planilha(
            format_frame(top),
            width="stretch",
            hide_index=True,
            column_config={
                "cliente": "Cliente",
                "contas": st.column_config.NumberColumn("Contas", format="%d"),
                "saldo": st.column_config.NumberColumn("Saldo", format="R$ %.2f"),
            },
        )
    try:
        operacao = query(
            """
            SELECT
                (SELECT COUNT(*) FROM next_orcamento WHERE status = 'aberto') AS orcamentos,
                (SELECT COALESCE(SUM(valor), 0) FROM next_orcamento WHERE status = 'aberto') AS orcamento_valor,
                (SELECT COUNT(*) FROM next_os WHERE lower(COALESCE(status, '')) <> 'baixado') AS ordens,
                (SELECT COUNT(*) FROM next_produto WHERE COALESCE(estoque, 0) < COALESCE(estoque_minimo, 0)) AS abaixo
            """
        )
    except Exception:
        operacao = pd.DataFrame()
    if not operacao.empty:
        st.subheader("Operação ligada ao caixa")
        o1, o2, o3 = st.columns(3)
        o1.metric("Orçamentos em aberto", inteiro(operacao.iat[0, 0]), help=brl(operacao.iat[0, 1]))
        o2.metric("Ordens de serviço em aberto", inteiro(operacao.iat[0, 2]))
        o3.metric("Produtos abaixo do mínimo", inteiro(operacao.iat[0, 3]))
        st.caption("Pedido, nota e ordem de serviço ficam nos menus Vendas, Notas Fiscais e Ordem de Serviço.")
    origem_next()
    if mostrar_dialogo_baixa():
        pass
    elif str(st.session_state.get("ultimas_lista") or "").startswith("next"):
        dialogo_ultimas_baixas()


def contas_next_clientes() -> pd.DataFrame:
    frame = query(
        """
        SELECT id,
               COALESCE(NULLIF(TRIM(nome), ''), NULLIF(TRIM(historico), ''), 'Sem identificação') AS cliente,
               codigo,
               duplicata AS parcela,
               COALESCE(NULLIF(TRIM(historico), ''), NULLIF(TRIM(nome), '')) AS descricao,
               vencimento,
               quitado,
               ROUND(COALESCE(valor_liquido, 0), 2) AS valor,
               ROUND(COALESCE(valor_pago, 0), 2) AS valor_pago,
               COALESCE(juros, 0) AS juros,
               COALESCE(multa, 0) AS multa,
               ROUND(COALESCE(valor_liquido, 0) - COALESCE(valor_pago, 0), 2) AS saldo
        FROM next_lancamento
        WHERE tipo = 'receber'
        """
    )
    if frame.empty:
        return frame
    frame["cliente"] = frame["cliente"].map(lambda valor: texto_limpo(valor) or "Sem identificação")
    frame["chave"] = frame["cliente"].str.casefold()
    vencimento = pd.to_datetime(frame["vencimento"], errors="coerce")
    aberta = frame["quitado"].fillna("").astype(str).str.casefold().ne("sim")
    frame["vencida"] = (aberta & vencimento.notna() & (vencimento < pd.Timestamp(date.today()))).astype(int)
    return frame


def abrir_divida_next() -> None:
    click = st.session_state.get("nx_cli_click")
    if click is None:
        return
    ordem = list(st.session_state.get("nx_cli_ordem") or [])
    rotulos = list(st.session_state.get("nx_cli_rotulos") or [])
    nomes = list(st.session_state.get("nx_cli_nomes") or [])
    try:
        rotulo = click.label
        indice = click.row
    except AttributeError:
        rotulo = click["label"]
        indice = click["row"]
    escolhido = None
    if isinstance(rotulo, str) and rotulos.count(rotulo) == 1:
        escolhido = rotulos.index(rotulo)
    elif isinstance(indice, int) and 0 <= indice < len(ordem):
        escolhido = indice
    if escolhido is None:
        return
    st.session_state.nx_cli_cliente = ordem[escolhido]
    st.session_state.nx_cli_nome = nomes[escolhido] if escolhido < len(nomes) else ordem[escolhido]


def fechar_cliente_next() -> None:
    st.session_state.nx_cli_cliente = None
    st.session_state.nx_cli_nome = None


@st.dialog("Dívidas do cliente", width="large", on_dismiss=fechar_cliente_next)
def dialogo_dividas_next() -> None:
    base = contas_next_clientes()
    chave = st.session_state.get("nx_cli_cliente")
    if not chave:
        return
    nome = st.session_state.get("nx_cli_nome") or chave
    linhas = base[(base["chave"] == chave) & (base["vencida"] == 1)].copy()
    st.subheader(nome)
    if linhas.empty:
        st.success("Este cliente não tem dívida vencida. Ele está na lista de adimplentes.")
        return
    linhas["dias"] = [
        dias_em_atraso(vencimento, quitado)
        for vencimento, quitado in zip(linhas["vencimento"], linhas["quitado"], strict=True)
    ]
    linhas["vencimento"] = linhas["vencimento"].map(data_br)
    st.caption(f"Dívida vencida: {brl(linhas['saldo'].sum())}.")
    visivel = linhas[["codigo", "descricao", "vencimento", "dias", "parcela", "valor", "valor_pago", "saldo"]]
    mostrar_planilha(
        visivel,
        width="stretch",
        hide_index=True,
        height=360,
        column_config={
            "codigo": st.column_config.TextColumn("Código"),
            "descricao": st.column_config.TextColumn("Descrição"),
            "vencimento": st.column_config.TextColumn("Vencimento"),
            "dias": st.column_config.NumberColumn("Dias vencidos"),
            "parcela": st.column_config.TextColumn("Parcela"),
            "valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
            "valor_pago": st.column_config.NumberColumn("Valor pago", format="R$ %.2f"),
            "saldo": st.column_config.NumberColumn("Saldo", format="R$ %.2f"),
        },
        alt=f"Dívidas de {nome}",
    )


def clientes_next() -> None:
    base = contas_next_clientes()
    with st.form("busca_cli_next_form", border=True):
        st.text_input(
            "Pesquisar cliente",
            placeholder="Nome do cliente",
            key="busca_cli_next",
            persist_state="session",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_cli_next") or "")
    if termo.strip() and not base.empty:
        base = base[contem_termo(base["cliente"], termo)]
    if not base.empty:
        base = base[base["quitado"].fillna("").astype(str).str.casefold().ne("sim")]
    st.caption("O valor do cliente fica separado em contas vencidas e contas a vencer. O botão abre as notas em aberto.")
    mostrar_totais_cliente(base)
    if mostrar_dialogo_baixa():
        pass
    elif st.session_state.get("nx_os_da_conta") and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()
    elif st.session_state.get("nx_pedido_da_conta") and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()
    elif st.session_state.get("otop_numero") and not st.session_state.get("nx_cli_cliente"):
        dialogo_os_top()


DOC_CRUZ = (
    ("pedido", "Pedidos de venda"),
    ("orcamento", "Orçamentos"),
    ("saida", "Notas de saída"),
    ("entrada", "Notas de entrada"),
    ("os", "Ordens de serviço"),
)


def abrir_documento_cruz() -> None:
    click = st.session_state.get("cruz_click")
    ids = list(st.session_state.get("cruz_ids") or [])
    if click is None:
        return
    try:
        indice = click.row
        rotulo = str(click.label or "")
    except AttributeError:
        indice = click["row"]
        rotulo = str(click.get("label") or "")
    if isinstance(indice, int) and 0 <= indice < len(ids):
        codigo = str(ids[indice])
        tipo = st.session_state.get("cruz_lista") or "pedido"
        if "imprimir" in sem_acento(rotulo).casefold():
            st.session_state.cruz_print_id = codigo
            st.session_state.cruz_print_tipo = tipo
            return
        st.session_state.cruz_doc_id = codigo
        st.session_state.cruz_doc_tipo = tipo


def fechar_documento_cruz() -> None:
    st.session_state.cruz_doc_id = None
    st.session_state.nx_pedido_da_conta = False
    st.session_state.nx_os_da_conta = False
    st.session_state.otop_numero = None


def ir_documento_cruz(tipo: str, codigo: str) -> None:
    st.session_state.otop_numero = None
    st.session_state.cruz_lista = tipo
    st.session_state.cruz_doc_tipo = tipo
    st.session_state.cruz_doc_id = str(codigo)
    st.rerun()


def _e_numero_exato(where: str, params: list, coluna: str, numero: str) -> tuple[str, list]:
    if not numero:
        return where, params
    clausula = f"ltrim(COALESCE(CAST({coluna} AS TEXT), ''), '0') = ?"
    if where:
        miolo = where.removeprefix(" WHERE ")
        where = f" WHERE ({miolo}) AND {clausula}"
    else:
        where = f" WHERE {clausula}"
    params.append(numero)
    return where, params


def _where_doc(termo: str, codigo_sql: str, campos: list[str]) -> tuple[str, list]:
    if not termo:
        return "", []
    partes = [f"{codigo_sql} = ?"]
    params: list = [termo]
    if termo.isdigit():
        partes.append(f"ltrim(COALESCE(CAST({codigo_sql} AS TEXT), ''), '0') = ?")
        params.append(str(int(termo)))
    for campo in campos:
        partes.append(comparar_busca(campo))
        params.append(like(termo))
    return " WHERE " + " OR ".join(partes), params


def _condicoes_obs_detalhe(termo: str) -> tuple[str, list]:
    campos = ("d.observacoes", "d.nota_fiscal", "d.marca", "d.numero")
    partes = [comparar_busca(campo) for campo in campos]
    params = [like(termo)] * len(campos)
    compacto = _compacto_busca(termo)
    if len(compacto) >= 3:
        partes.append(comparar_compacto("d.observacoes"))
        params.append(like(compacto))
    return " OR ".join(partes), params


def _sql_obs_detalhe(liga: str, termo: str) -> tuple[str, list]:
    condicao, params = _condicoes_obs_detalhe(termo)
    return (
        "EXISTS (SELECT 1 FROM next_pedido_detalhe d WHERE "
        + liga
        + " AND ("
        + condicao
        + "))"
    ), params


def _liga_obs_orcamento() -> str:
    return (
        "("
        "ltrim(COALESCE(d.codorcamento, ''), '0') = ltrim(COALESCE(o.numero, ''), '0') "
        "OR EXISTS ("
        "SELECT 1 FROM next_venda_item v "
        "JOIN next_nf_saida n ON TRIM(COALESCE(n.nota, '')) <> '' AND n.nota = v.nota "
        "WHERE ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(d.codvenda, ''), '0') "
        "AND ltrim(COALESCE(n.orcamento, ''), '0') = ltrim(COALESCE(o.numero, ''), '0')"
        ")"
        ")"
    )


def _palavras_busca(termo: str) -> list[str]:
    texto = (termo or "").strip()
    if not texto:
        return []
    palavras = [parte for parte in texto.split() if len(_compacto_busca(parte)) >= 2]
    return palavras or [texto]


def _where_por_palavras(termo: str, montar) -> tuple[str, list]:
    palavras = _palavras_busca(termo)
    if not palavras:
        return "", []
    blocos = []
    params: list = []
    for palavra in palavras:
        sql, vals = montar(palavra)
        blocos.append(sql)
        params.extend(vals)
    return " WHERE " + " AND ".join(blocos), params


def _match_texto_os(alias: str, palavra: str) -> tuple[str, list]:
    partes = [comparar_busca(f"{alias}.veiculo"), comparar_busca(f"{alias}.observacoes")]
    params = [like(palavra), like(palavra)]
    compacto = _compacto_busca(palavra)
    if len(compacto) >= 3:
        partes.append(comparar_compacto(f"{alias}.veiculo"))
        params.append(like(compacto))
        partes.append(comparar_compacto(f"{alias}.observacoes"))
        params.append(like(compacto))
    return "(" + " OR ".join(partes) + ")", params


def _clausula_pedido(palavra: str) -> tuple[str, list]:
    partes = []
    params: list = []
    if palavra.isdigit():
        partes.append("ltrim(COALESCE(v.codvenda, ''), '0') = ?")
        params.append(str(int(palavra)))
    else:
        partes.append("v.codvenda = ?")
        params.append(palavra)
    for campo in ("v.cliente", "v.produto", "v.cod_fabricante", "v.cod_original"):
        partes.append(comparar_busca(campo))
        params.append(like(palavra))
    sql_obs, params_obs = _sql_obs_detalhe(
        "ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(d.codvenda, ''), '0')",
        palavra,
    )
    partes.append(sql_obs)
    params.extend(params_obs)
    anexar_busca_nota(partes, params, palavra, _sql_notas_pedido("v.codvenda"))
    veiculo, params_vei = _match_texto_os("osx", palavra)
    partes.append(
        "EXISTS (SELECT 1 FROM next_pedido_detalhe dpl "
        "JOIN next_os osx ON ltrim(COALESCE(dpl.codos, ''), '0') = ltrim(COALESCE(osx.codigo, ''), '0') "
        "WHERE ltrim(COALESCE(dpl.codvenda, ''), '0') = ltrim(COALESCE(v.codvenda, ''), '0') AND "
        + veiculo
        + ")"
    )
    params.extend(params_vei)
    return "(" + " OR ".join(partes) + ")", params


def _where_pedido(termo: str) -> tuple[str, list]:
    return _where_por_palavras(termo, _clausula_pedido)


def _where_pedidos_sem_item(termo: str, numero_exato: str) -> tuple[str, list]:
    params: list = []
    blocos = []
    for palavra in _palavras_busca(termo):
        condicao, vals = _condicoes_obs_detalhe(palavra)
        vals = list(vals)
        if palavra.isdigit():
            condicao += " OR ltrim(COALESCE(d.codvenda, ''), '0') = ?"
            vals.append(str(int(palavra)))
            sql_nota, qtd_nota = _sql_notas_detalhe("d")
            condicao += " OR " + sql_nota
            vals.extend([str(int(palavra))] * qtd_nota)
        else:
            condicao += " OR d.codvenda = ?"
            vals.append(palavra)
        veiculo, params_vei = _match_texto_os("osx", palavra)
        condicao += (
            " OR EXISTS (SELECT 1 FROM next_os osx "
            "WHERE ltrim(COALESCE(d.codos, ''), '0') = ltrim(COALESCE(osx.codigo, ''), '0') AND "
            + veiculo
            + ")"
        )
        vals.extend(params_vei)
        blocos.append("(" + condicao + ")")
        params.extend(vals)
    where = " AND " + " AND ".join(blocos) if blocos else ""
    if numero_exato:
        where += " AND ltrim(COALESCE(d.codvenda, ''), '0') = ?"
        params.append(numero_exato)
    return where, params


def _clausula_orcamento(palavra: str) -> tuple[str, list]:
    partes = []
    params: list = []
    if palavra.isdigit():
        partes.append("ltrim(COALESCE(CAST(o.numero AS TEXT), ''), '0') = ?")
        params.append(str(int(palavra)))
    else:
        partes.append("o.numero = ?")
        params.append(palavra)
    partes.append(comparar_busca("o.cliente"))
    params.append(like(palavra))
    partes.append(
        "EXISTS (SELECT 1 FROM next_orcamento_item i "
        "JOIN next_produto p ON p.codigo = i.codproduto "
        "WHERE i.codorcamento = o.numero AND ("
        + " OR ".join(
            comparar_busca(campo)
            for campo in ("p.descricao", "i.codproduto", "p.cod_fabricante", "p.cod_original")
        )
        + "))"
    )
    params.extend([like(palavra)] * 4)
    sql_obs, params_obs = _sql_obs_detalhe(_liga_obs_orcamento(), palavra)
    partes.append(sql_obs)
    params.extend(params_obs)
    anexar_busca_nota(partes, params, palavra, _sql_notas_orcamento("o.numero"))
    veiculo, params_vei = _match_texto_os("osx", palavra)
    partes.append(
        "EXISTS (SELECT 1 FROM next_pedido_detalhe dpl "
        "JOIN next_os osx ON ltrim(COALESCE(dpl.codos, ''), '0') = ltrim(COALESCE(osx.codigo, ''), '0') "
        "WHERE ltrim(COALESCE(dpl.codorcamento, ''), '0') = ltrim(COALESCE(o.numero, ''), '0') AND "
        + veiculo
        + ")"
    )
    params.extend(params_vei)
    return "(" + " OR ".join(partes) + ")", params


def _where_orcamento(termo: str) -> tuple[str, list]:
    return _where_por_palavras(termo, _clausula_orcamento)


def _clausula_os(palavra: str) -> tuple[str, list]:
    partes = []
    params: list = []
    if palavra.isdigit():
        partes.append("ltrim(COALESCE(CAST(o.codigo AS TEXT), ''), '0') = ?")
        params.append(str(int(palavra)))
    else:
        partes.append("o.codigo = ?")
        params.append(palavra)
    for campo in (
        "o.cliente",
        "o.veiculo",
        "o.funcionario",
        "o.observacoes",
        "o.problema",
        "o.entrada",
        "o.diagnostico",
    ):
        partes.append(comparar_busca(campo))
        params.append(like(palavra))
    compacto = _compacto_busca(palavra)
    if len(compacto) >= 3:
        for campo in ("o.veiculo", "o.observacoes", "o.problema"):
            partes.append(comparar_compacto(campo))
            params.append(like(compacto))
    partes.append(
        "EXISTS (SELECT 1 FROM next_os_item i "
        "LEFT JOIN next_produto p ON p.codigo = i.codproduto "
        "WHERE ltrim(COALESCE(i.codos, ''), '0') = ltrim(COALESCE(o.codigo, ''), '0') AND ("
        + " OR ".join(
            comparar_busca(campo)
            for campo in ("p.descricao", "i.codproduto", "p.cod_fabricante", "p.cod_original")
        )
        + "))"
    )
    params.extend([like(palavra)] * 4)
    partes.append(
        "EXISTS (SELECT 1 FROM next_os_servico s "
        "LEFT JOIN next_servico sv ON sv.codigo = s.codservico "
        "WHERE ltrim(COALESCE(s.codos, ''), '0') = ltrim(COALESCE(o.codigo, ''), '0') AND ("
        + comparar_busca("sv.descricao")
        + " OR "
        + comparar_busca("s.codservico")
        + "))"
    )
    params.extend([like(palavra)] * 2)
    partes.append(
        "EXISTS (SELECT 1 FROM next_pedido_detalhe dped "
        "JOIN next_venda_item v ON ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(dped.codvenda, ''), '0') "
        "WHERE ltrim(COALESCE(dped.codos, ''), '0') = ltrim(COALESCE(o.codigo, ''), '0') AND ("
        + " OR ".join(comparar_busca(campo) for campo in ("v.produto", "v.cod_fabricante", "v.cod_original"))
        + "))"
    )
    params.extend([like(palavra)] * 3)
    sql_obs, params_obs = _sql_obs_detalhe(
        "ltrim(COALESCE(d.codos, ''), '0') = ltrim(COALESCE(o.codigo, ''), '0')",
        palavra,
    )
    partes.append(sql_obs)
    params.extend(params_obs)
    anexar_busca_nota(partes, params, palavra, _sql_notas_os_next("o.codigo"))
    return "(" + " OR ".join(partes) + ")", params


def _where_os(termo: str) -> tuple[str, list]:
    palavras = _palavras_busca(termo)
    placas = [palavra for palavra in palavras if placas_no_texto(palavra)]
    outras = [palavra for palavra in palavras if palavra not in placas]
    geral, params = _where_por_palavras(termo, _clausula_os)
    if not placas or not outras:
        return geral, params
    sub, vals = _subquery_os_observacao(placas, outras, "codos")
    cruz = "ltrim(COALESCE(CAST(o.codigo AS TEXT), ''), '0') IN (" + sub + ")"
    if not geral:
        return " WHERE " + cruz, vals
    return " WHERE (" + geral.removeprefix(" WHERE ") + ") OR " + cruz, list(params) + vals


def _legenda_cruz(ativa: str) -> tuple[str, str]:
    if ativa == "os":
        return (
            "Placa e peça, cliente, veículo ou número",
            "Os mais recentes aparecem primeiro. "
            "A pesquisa combina as palavras: placa e nome da peça, em qualquer ordem, "
            "além de cliente, veículo, número da ordem e número da NF-e ou da NFS-e. "
            "Abrir entra na ordem. Imprimir gera a via da O.S.",
        )
    if ativa == "pedido":
        return (
            "Placa e peça, cliente, pedido ou observação",
            "Os mais recentes aparecem primeiro. "
            "A pesquisa combina as palavras: placa e nome da peça, em qualquer ordem, "
            "além de cliente, pedido, observação e número da NF-e ou da NFS-e. "
            "Abrir entra no pedido. Imprimir gera a via do pedido.",
        )
    if ativa == "orcamento":
        return (
            "Placa e peça, cliente, orçamento ou observação",
            "Os mais recentes aparecem primeiro. "
            "A pesquisa combina as palavras: placa e nome da peça, em qualquer ordem, "
            "além de cliente, orçamento, observação e número da NF-e ou da NFS-e. "
            "Abrir entra no orçamento. Imprimir gera a via do orçamento.",
        )
    return (
        "Número, cliente ou texto do documento",
        "Os mais recentes aparecem primeiro. Abrir entra no documento.",
    )


def _grade_documentos(lista: pd.DataFrame, pessoa: str) -> None:
    if lista.empty:
        st.info("Nenhum documento com esse filtro.")
        return
    st.session_state.cruz_ids = [str(valor) for valor in lista["codigo"].tolist()]
    ativa = st.session_state.get("cruz_lista") or "pedido"
    if ativa == "entrada":
        notas_grade = [f"NF-e {_chave_numero(valor) or texto_limpo(valor)}" for valor in lista["codigo"].tolist()]
    elif ativa == "saida":
        origem_nota = lista["nota_doc"] if "nota_doc" in lista.columns else lista["codigo"]
        notas_grade = [f"NF-e {_chave_numero(valor) or texto_limpo(valor)}" for valor in origem_nota.tolist()]
    else:
        codigos = [texto_limpo(valor) for valor in lista["codigo"].tolist()]
        if ativa == "pedido":
            mapa_notas = mapa_notas_pedido(codigos)
        elif ativa == "orcamento":
            mapa_notas = mapa_notas_orcamento(codigos)
        else:
            mapa_notas = mapa_notas_os_next(codigos)
        notas_grade = [mapa_notas.get(_chave_numero(codigo), "") or "—" for codigo in codigos]
    grade = pd.DataFrame(
        {
            "Abrir": [[":material/open_in_new: Abrir", ":material/print: Imprimir"]] * len(lista),
            "Número": lista["codigo"].map(lambda valor: texto_limpo(valor) or "—"),
            "Notas": notas_grade,
            "Data": lista["data"].map(lambda valor: data_br(valor) or "—"),
            pessoa: lista["pessoa"].map(lambda valor: texto_limpo(valor) or "—"),
            "Situação": lista["situacao"].map(lambda valor: texto_limpo(valor) or "—"),
            "Observação": lista["observacao"].map(lambda valor: texto_limpo(valor) or "—")
            if "observacao" in lista.columns
            else "—",
            "Peças": lista["itens"].map(lambda valor: int(valor or 0)),
            "Valor": lista["valor"].map(lambda valor: float(valor or 0)),
        }
    )
    if "observacao" not in lista.columns:
        grade = grade.drop(columns=["Observação"])
    if "protocolo" in lista.columns:
        grade.insert(5, "Protocolo", lista["protocolo"].map(lambda valor: texto_limpo(valor) or "—"))
    if "chave" in lista.columns:
        grade.insert(6 if "protocolo" in lista.columns else 5, "Chave", lista["chave"].map(lambda valor: texto_limpo(valor) or "—"))
    colunas = {
        "Abrir": st.column_config.ButtonColumn(
            "Abrir",
            type="primary",
            width="small",
            help="Abre o documento ou imprime pedido, orçamento e ordem de serviço",
            on_click=abrir_documento_cruz,
            key="cruz_click",
        ),
        "Número": st.column_config.TextColumn("Número", width="small"),
        "Notas": st.column_config.TextColumn(
            "Notas",
            width=180,
            help="NF-e de produto ou NFS-e de serviço vinculada ao documento.",
        ),
        "Data": st.column_config.TextColumn("Data", width="small"),
        pessoa: st.column_config.TextColumn(pessoa, width=160),
        "Situação": st.column_config.TextColumn("Situação", width="small"),
        "Observação": st.column_config.TextColumn("Observação", width=240),
        "Peças": st.column_config.NumberColumn("Peças", format="%d", width="small"),
        "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f", width="small"),
    }
    if "Observação" not in grade.columns:
        colunas.pop("Observação", None)
    if "Protocolo" in grade.columns:
        colunas["Protocolo"] = st.column_config.TextColumn("Protocolo")
    if "Chave" in grade.columns:
        colunas["Chave"] = st.column_config.TextColumn("Chave", width=160)
    mostrar_planilha(
        pintar_situacao_aberta(grade, {"Abrir"}),
        width="stretch",
        hide_index=True,
        height=min(560, max(180, 48 + len(grade) * 36)),
        column_config=colunas,
        alt="Documentos do cruzamento",
    )


def _tabela_pecas(itens: pd.DataFrame) -> None:
    if itens.empty:
        st.info("Este documento não trouxe a lista de peças.")
        return
    visivel = itens.copy()
    if "data" in visivel.columns:
        visivel["data"] = visivel["data"].map(lambda valor: data_br(valor) or "—")
    visivel["total"] = [
        round(float(qtd or 0) * float(preco or 0), 2)
        for qtd, preco in zip(visivel["quantidade"], visivel["preco"], strict=True)
    ]
    colunas = {
        "data": st.column_config.TextColumn("Data"),
        "produto": st.column_config.TextColumn("Peça"),
        "quantidade": st.column_config.NumberColumn("Qtd", format="%.2f"),
        "preco": st.column_config.NumberColumn("Preço", format="R$ %.2f"),
        "total": st.column_config.NumberColumn("Total", format="R$ %.2f"),
        "marca": st.column_config.TextColumn("Marca"),
        "cfop": st.column_config.TextColumn("CFOP"),
    }
    mostrar_planilha(
        visivel,
        width="stretch",
        hide_index=True,
        height=min(420, max(160, 48 + len(visivel) * 35)),
        column_config={nome: config for nome, config in colunas.items() if nome in visivel.columns},
        alt="Peças do documento",
    )
    st.caption(f"{inteiro(len(visivel))} peças. Total das linhas: {brl(visivel['total'].sum())}.")


def _tabela_eventos(eventos: pd.DataFrame) -> None:
    st.subheader("Eventos")
    if eventos.empty:
        st.caption("Nenhum outro evento ligado a este número.")
        return
    visivel = eventos.copy()
    visivel["data"] = visivel["data"].map(lambda valor: data_br(valor) or "—")
    mostrar_planilha(
        visivel,
        width="stretch",
        hide_index=True,
        column_config={
            "data": "Data",
            "evento": "Evento",
            "detalhe": "Detalhe",
            "valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
        },
        alt="Eventos do documento",
    )


def _contas_do_numero(numero: str, texto_pedido: bool) -> pd.DataFrame:
    if texto_pedido:
        filtro = "historico ILIKE ? OR duplicata ILIKE ? OR codigo = ?"
        params = (f"%PEDIDO {numero}%", f"{numero}/%", numero)
    else:
        if len(numero) < 4:
            return pd.DataFrame(columns=["data", "evento", "detalhe", "valor"])
        filtro = "historico ILIKE ?"
        params = (f"%{numero}%",)
    contas = query(
        f"""
        SELECT data_pagamento, vencimento, tipo, codigo, nome, historico,
               COALESCE(valor_pago, 0) AS valor_pago,
               COALESCE(valor_liquido, 0) AS valor_liquido, quitado
        FROM next_lancamento
        WHERE {filtro}
        ORDER BY COALESCE(data_pagamento, vencimento) DESC NULLS LAST
        LIMIT 30
        """,
        params,
    )
    linhas = []
    for conta in contas.itertuples(index=False):
        pago = str(conta.quitado or "").strip().casefold() == "sim"
        quando = conta.data_pagamento if pago and conta.data_pagamento is not None else conta.vencimento
        evento = "Conta paga" if pago else "Conta em aberto"
        if str(conta.tipo).strip().casefold() == "pagar":
            evento = "Pagamento" if pago else "Conta a pagar"
        else:
            evento = "Recebimento" if pago else "Conta a receber"
        detalhe = texto_limpo(conta.historico) or texto_limpo(conta.nome) or f"Código {conta.codigo}"
        linhas.append(
            {
                "data": quando,
                "evento": evento,
                "detalhe": detalhe,
                "valor": float(conta.valor_pago if pago else conta.valor_liquido or 0),
            }
        )
    return pd.DataFrame(linhas, columns=["data", "evento", "detalhe", "valor"])


def _valor_campo(valor) -> str:
    texto = texto_limpo(valor)
    return texto


def usuario_admin() -> bool:
    usuario = st.session_state.get("usuario") or {}
    return bool(usuario.get("administrador"))


def usuario_financeiro() -> bool:
    if usuario_admin():
        return True
    usuario = st.session_state.get("usuario") or {}
    texto = sem_acento(f"{usuario.get('nome') or ''} {usuario.get('login') or ''}")
    return "maria" in texto


def _chave_widget(texto: str) -> str:
    return "".join(caractere if caractere.isalnum() else "_" for caractere in str(texto))


def garantir_painel_campo() -> None:
    if st.session_state.get("painel_campo_ok"):
        return
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS painel_campo (
                    escopo text NOT NULL,
                    registro text NOT NULL,
                    campo text NOT NULL,
                    valor text,
                    atualizado_em timestamptz NOT NULL DEFAULT now(),
                    PRIMARY KEY (escopo, registro, campo)
                )
                """
            )
        )
    st.session_state.painel_campo_ok = True


def campos_salvos(escopo: str, registro: str) -> dict[str, str]:
    garantir_painel_campo()
    frame = query(
        "SELECT campo, valor FROM painel_campo WHERE escopo = ? AND registro = ?",
        (escopo, str(registro)),
    )
    if frame.empty:
        return {}
    saida = {}
    for campo, valor in zip(frame["campo"], frame["valor"], strict=True):
        saida[str(campo)] = "" if valor is None or (isinstance(valor, float) and pd.isna(valor)) else str(valor)
    return saida


def gravar_campos(escopo: str, registro: str, valores: dict[str, str]) -> None:
    garantir_painel_campo()
    with engine().begin() as conn:
        for campo, valor in valores.items():
            conn.execute(
                text(
                    """
                    INSERT INTO painel_campo (escopo, registro, campo, valor, atualizado_em)
                    VALUES (:escopo, :registro, :campo, :valor, now())
                    ON CONFLICT (escopo, registro, campo)
                    DO UPDATE SET valor = EXCLUDED.valor, atualizado_em = now()
                    """
                ),
                {"escopo": escopo, "registro": str(registro), "campo": campo, "valor": valor},
            )
        mudancas = registrar_alteracoes(
            escopo,
            registro,
            dict(st.session_state.get("nx_antes") or {}),
            valores,
            conn,
        )
        registrar_log(
            "Edição",
            f"Alterou {escopo} {registro}: {mudancas} campo(s).",
            modulo="NeXT",
            conn=conn,
        )
    st.cache_data.clear()


_ESCOPOS_BAIXA = {"baixa_oficina", "baixa_next", "editor_baixa"}


def indagar_edicao(escopo: str, registro: str, titulo: str) -> bool:
    marca = f"{escopo}:{registro}"
    seguro = _chave_widget(marca)
    if escopo in _ESCOPOS_BAIXA and usuario_financeiro() and not usuario_admin():
        return True
    if not usuario_admin() and escopo not in _ESCOPOS_BAIXA:
        st.caption("Somente o administrador pode editar os campos deste painel.")
        return False
    liberadas = dict(st.session_state.get("edicao_ok") or {})
    if liberadas.get(marca):
        if st.button("Concluir edição", key=f"fim_ed_{seguro}"):
            liberadas.pop(marca, None)
            st.session_state.edicao_ok = liberadas
            st.rerun()
        return True
    st.info(
        "A gravação fica neste painel e só começa depois desta confirmação.",
        title=f"Editar {titulo}?",
    )
    sim, nao = st.columns(2)
    if sim.button("Sim, editar", type="primary", key=f"sim_ed_{seguro}", width="stretch"):
        liberadas[marca] = True
        st.session_state.edicao_ok = liberadas
        st.rerun()
    nao.button("Não", key=f"nao_ed_{seguro}", width="stretch")
    return False


def _preparar_campos(escopo: str, registro: str, liberado: bool) -> None:
    st.session_state.nx_overlay = campos_salvos(escopo, registro)
    st.session_state.nx_editavel = liberado
    st.session_state.nx_mapa_campos = {}
    st.session_state.nx_antes = {}


def _valores_editados() -> dict[str, str]:
    mapa = dict(st.session_state.get("nx_mapa_campos") or {})
    valores = {}
    for widget, campo in mapa.items():
        bruto = st.session_state.get(widget)
        if isinstance(bruto, str):
            valores[campo] = texto_banco(sem_cruzamento(bruto))
    return valores


def _campo_pedido(
    rotulo: str,
    valor,
    chave: str,
    travado: bool = False,
    campo: str | None = None,
    extra: str = "",
    refs: list | None = None,
    multilinha: bool = False,
) -> None:
    nome = campo or chave
    texto = sem_cruzamento(_valor_campo(valor))
    overlay = st.session_state.get("nx_overlay") or {}
    if nome in overlay:
        texto = sem_cruzamento(overlay[nome])
    mapa = dict(st.session_state.get("nx_mapa_campos") or {})
    mapa[chave] = nome
    st.session_state.nx_mapa_campos = mapa
    antes = dict(st.session_state.get("nx_antes") or {})
    antes[nome] = texto
    st.session_state.nx_antes = antes
    editavel = (not travado) and bool(st.session_state.get("nx_editavel"))
    visivel = juntar_obs_cruzamento(texto, extra)
    usar_area = multilinha or bool(extra)
    documentos = list(refs or [])

    def desenhar() -> None:
        if not editavel:
            if usar_area:
                st.text_area(rotulo, value=visivel, disabled=True, key=chave, height=140)
            else:
                st.text_input(rotulo, value=texto, disabled=True, key=chave)
            return
        if chave not in st.session_state:
            st.session_state[chave] = visivel if usar_area else texto
        if usar_area:
            st.text_area(rotulo, key=chave, height=140)
        else:
            st.text_input(rotulo, key=chave)

    if not documentos:
        desenhar()
        return
    esquerda, direita = st.columns([3, 1.4], vertical_alignment="top")
    with esquerda:
        desenhar()
    with direita:
        st.markdown("**Documentos**")
        mostrar_botoes_cruzamento(documentos, chave)


def _data_informada(texto: str) -> date | None:
    limpo = (texto or "").strip()
    if not limpo:
        return None
    return data_iso(limpo)


def aplicar_pedido(codigo: str, valores: dict[str, str]) -> None:
    texto_data = (valores.get("emissao") or "").strip()
    emissao = _data_informada(texto_data)
    with engine().begin() as conn:
        if "obs" in valores:
            conn.execute(
                text(
                    """
                    UPDATE next_pedido_detalhe
                    SET observacoes = :obs
                    WHERE ltrim(COALESCE(codvenda, ''), '0') = ltrim(:codvenda, '0')
                    """
                ),
                {
                    "obs": (valores.get("obs") or "").strip() or None,
                    "codvenda": _chave_numero(codigo),
                },
            )
        if texto_data and emissao is None:
            conn.execute(
                text(
                    """
                    UPDATE next_venda_item
                    SET status = :status,
                        cliente = :cliente,
                        vendedor = :vendedor,
                        condicao = :condicao
                    WHERE codvenda = :codvenda
                    """
                ),
                {
                    "status": valores.get("status") or None,
                    "cliente": valores.get("cliente") or None,
                    "vendedor": valores.get("vendedor") or None,
                    "condicao": valores.get("condicao") or None,
                    "codvenda": codigo,
                },
            )
            return
        conn.execute(
            text(
                """
                UPDATE next_venda_item
                SET status = :status,
                    cliente = :cliente,
                    vendedor = :vendedor,
                    condicao = :condicao,
                    data = :data
                WHERE codvenda = :codvenda
                """
            ),
            {
                "status": valores.get("status") or None,
                "cliente": valores.get("cliente") or None,
                "vendedor": valores.get("vendedor") or None,
                "condicao": valores.get("condicao") or None,
                "data": emissao,
                "codvenda": codigo,
            },
        )


def aplicar_os(codigo: str, valores: dict[str, str]) -> None:
    texto_emissao = (valores.get("emissao") or "").strip()
    texto_baixa = (valores.get("baixa") or "").strip()
    emissao = _data_informada(texto_emissao)
    baixa = _data_informada(texto_baixa)
    campos = {
        "status": valores.get("status") or None,
        "tipo": valores.get("tipo") or None,
        "cliente": valores.get("cliente") or None,
        "funcionario": valores.get("funcionario") or None,
        "veiculo": valores.get("veiculo") or None,
        "chassi": valores.get("chassi") or None,
        "codcli": valores.get("codcli") or None,
        "hora_emissao": valores.get("hora_emissao") or None,
        "hora_baixa": valores.get("hora_baixa") or None,
        "problema": valores.get("problema") or None,
        "entrada": valores.get("entrada") or None,
        "observacoes": valores.get("observacoes") or None,
        "codigo": codigo,
    }
    atribuicoes = [
        "status = :status",
        "tipo = :tipo",
        "cliente = :cliente",
        "funcionario = :funcionario",
        "veiculo = :veiculo",
        "chassi = :chassi",
        "codcli = :codcli",
        "hora_emissao = :hora_emissao",
        "hora_baixa = :hora_baixa",
        "problema = :problema",
        "entrada = :entrada",
        "observacoes = :observacoes",
    ]
    if not texto_emissao or emissao is not None:
        atribuicoes.append("emissao = :emissao")
        campos["emissao"] = emissao
    if not texto_baixa or baixa is not None:
        atribuicoes.append("baixa = :baixa")
        campos["baixa"] = baixa
    texto_aprovacao = (valores.get("aprovacao") or "").strip()
    aprovacao = _data_informada(texto_aprovacao)
    if not texto_aprovacao or aprovacao is not None:
        atribuicoes.append("aprovacao = :aprovacao")
        campos["aprovacao"] = aprovacao
    with engine().begin() as conn:
        conn.execute(
            text(f"UPDATE next_os SET {', '.join(atribuicoes)} WHERE codigo = :codigo"),
            campos,
        )


def aplicar_cadastro(papel: str, codigo: str, nome_antigo: str, valores: dict[str, str]) -> None:
    nome = valores.get("nome") or None
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                UPDATE next_cadastro
                SET nome = :nome,
                    fantasia = :fantasia,
                    documento = :documento,
                    ie = :ie,
                    telefone = :telefone,
                    email = :email,
                    endereco = :endereco,
                    bairro = :bairro,
                    cep = :cep,
                    cidade = :cidade,
                    uf = :uf,
                    extra = :extra
                WHERE papel = :papel AND codigo = :codigo
                """
            ),
            {
                "nome": nome,
                "fantasia": valores.get("fantasia") or None,
                "documento": valores.get("documento") or None,
                "ie": valores.get("ie") or None,
                "telefone": valores.get("telefone") or None,
                "email": valores.get("email") or None,
                "endereco": valores.get("endereco") or None,
                "bairro": valores.get("bairro") or None,
                "cep": valores.get("cep") or None,
                "cidade": valores.get("cidade") or None,
                "uf": valores.get("uf") or None,
                "extra": valores.get("extra") or None,
                "papel": papel,
                "codigo": codigo,
            },
        )
        if nome and nome_antigo and nome.casefold() != nome_antigo.casefold():
            troca = {"novo": nome, "antigo": nome_antigo}
            if papel == "fornecedor":
                conn.execute(
                    text(
                        """
                        UPDATE next_compra_item
                        SET fornecedor = :novo
                        WHERE upper(trim(fornecedor)) = upper(trim(:antigo))
                        """
                    ),
                    troca,
                )
            else:
                for tabela, coluna in (
                    ("next_venda_item", "cliente"),
                    ("next_os", "cliente"),
                    ("next_orcamento", "cliente"),
                    ("next_nf_saida", "cliente"),
                    ("next_lancamento", "nome"),
                ):
                    conn.execute(
                        text(
                            f"""
                            UPDATE {tabela}
                            SET {coluna} = :novo
                            WHERE upper(trim({coluna})) = upper(trim(:antigo))
                            """
                        ),
                        troca,
                    )


def _codigo_cliente(nome: str) -> str:
    if not nome:
        return ""
    achado = query(
        """
        SELECT codigo
        FROM next_cadastro
        WHERE papel = 'cliente'
          AND upper(trim(nome)) = upper(trim(?))
        ORDER BY codigo
        LIMIT 1
        """,
        (nome,),
    )
    if achado.empty:
        return ""
    return texto_limpo(achado.iat[0, 0])


def botao_cliente(nome: str, chave: str) -> None:
    if not nome:
        return
    marca = f"{chave}:{nome}"
    aberto = st.session_state.get("cruz_ver_cliente") == marca
    if st.button(
        "Fechar cliente" if aberto else "Abrir cliente",
        key=f"cli_{chave}",
        help="Cadastro, pedidos, ordens de serviço e contas deste cliente",
        width="stretch",
    ):
        st.session_state.cruz_ver_cliente = "" if aberto else marca
        st.rerun()


def painel_do_cliente(nome: str, chave: str, papel: str = "cliente") -> None:
    if not nome or st.session_state.get("cruz_ver_cliente") != f"{chave}:{nome}":
        return
    cad = query(
        """
        SELECT codigo, nome, fantasia, documento, ie, telefone, email,
               endereco, bairro, cep, cidade, uf, extra
        FROM next_cadastro
        WHERE papel = ?
          AND upper(trim(nome)) = upper(trim(?))
        ORDER BY codigo
        LIMIT 1
        """,
        (papel, nome),
    )
    with st.container(border=True):
        st.markdown("**Cliente**" if papel == "cliente" else "**Fornecedor**")
        if cad.empty:
            st.info("Este nome não está no cadastro.")
            return
        linha = cad.iloc[0]
        codigo_cad = texto_limpo(linha["codigo"])
        liberado = indagar_edicao(f"cadastro_{papel}", codigo_cad, "este cadastro")
        _preparar_campos(f"cadastro_{papel}", codigo_cad, liberado)
        c1, c2, c3 = st.columns([1, 3, 2])
        with c1:
            _campo_pedido("Código", linha["codigo"], f"cli_{chave}_cod", travado=True, campo="codigo")
        with c2:
            _campo_pedido("Nome", linha["nome"], f"cli_{chave}_nome", campo="nome")
        with c3:
            _campo_pedido("Fantasia", linha["fantasia"], f"cli_{chave}_fant", campo="fantasia")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            _campo_pedido("Documento", linha["documento"], f"cli_{chave}_doc", campo="documento")
        with c2:
            _campo_pedido("Inscrição estadual", linha["ie"], f"cli_{chave}_ie", campo="ie")
        with c3:
            _campo_pedido("Telefone", linha["telefone"], f"cli_{chave}_tel", campo="telefone")
        with c4:
            _campo_pedido("E-mail", linha["email"], f"cli_{chave}_mail", campo="email")
        _campo_pedido("Endereço", linha["endereco"], f"cli_{chave}_end", campo="endereco")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            _campo_pedido("Bairro", linha["bairro"], f"cli_{chave}_bairro", campo="bairro")
        with c2:
            _campo_pedido("CEP", linha["cep"], f"cli_{chave}_cep", campo="cep")
        with c3:
            _campo_pedido("Cidade", linha["cidade"], f"cli_{chave}_cid", campo="cidade")
        with c4:
            _campo_pedido("UF", linha["uf"], f"cli_{chave}_uf", campo="uf")
        _campo_pedido("Observação", linha["extra"], f"cli_{chave}_extra", campo="extra")
        if liberado and st.button("Gravar alterações", type="primary", key=f"gravar_cad_{papel}_{_chave_widget(codigo_cad)}"):
            valores = _valores_editados()
            gravar_campos(f"cadastro_{papel}", codigo_cad, valores)
            aplicar_cadastro(papel, codigo_cad, texto_limpo(linha["nome"]), valores)
            st.session_state.nx_editavel = False
            st.success("Cadastro gravado.")
            st.rerun()
        st.session_state.nx_editavel = False
        mostrar_historico_alteracao(f"cadastro_{papel}", codigo_cad)
    if papel != "cliente":
        compras = query(
            """
            SELECT nota, MIN(data) AS data,
                   ROUND(SUM(COALESCE(quantidade, 0) * COALESCE(preco, 0))::numeric, 2) AS valor
            FROM next_compra_item
            WHERE upper(trim(fornecedor)) = upper(trim(?))
            GROUP BY nota
            ORDER BY MIN(data) DESC NULLS LAST
            LIMIT 15
            """,
            (nome,),
        )
        if not compras.empty:
            st.markdown("**Compras deste fornecedor**")
            compras = compras.rename(columns={"nota": "Nota", "data": "Data", "valor": "Valor"})
            compras["Data"] = compras["Data"].map(data_br)
            mostrar_planilha(
                compras,
                width="stretch",
                hide_index=True,
                height=220,
                column_config={"Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f")},
                alt="Compras deste fornecedor",
            )
        return
    pedidos = query(
        """
        SELECT codvenda AS numero, MIN(data) AS data,
               ROUND(SUM(COALESCE(quantidade, 0) * COALESCE(preco, 0))::numeric, 2) AS valor
        FROM next_venda_item
        WHERE upper(trim(cliente)) = upper(trim(?))
        GROUP BY codvenda
        ORDER BY MIN(data) DESC NULLS LAST
        LIMIT 15
        """,
        (nome,),
    )
    ordens = query(
        """
        SELECT codigo, emissao, veiculo, status, total
        FROM next_os
        WHERE upper(trim(cliente)) = upper(trim(?))
        ORDER BY emissao DESC NULLS LAST
        LIMIT 15
        """,
        (nome,),
    )
    contas = query(
        """
        SELECT COUNT(*) AS qtd,
               SUM(COALESCE(valor_liquido, 0) - COALESCE(valor_pago, 0)) AS aberto
        FROM next_lancamento
        WHERE tipo = 'receber'
          AND upper(trim(nome)) = upper(trim(?))
          AND lower(COALESCE(quitado, '')) <> 'sim'
        """,
        (nome,),
    )
    totais_cli = query(
        """
        SELECT
            (SELECT COUNT(DISTINCT codvenda) FROM next_venda_item
              WHERE upper(trim(cliente)) = upper(trim(?))) AS pedidos,
            (SELECT COUNT(*) FROM next_os
              WHERE upper(trim(cliente)) = upper(trim(?))) AS ordens
        """,
        (nome, nome),
    )
    m1, m2, m3 = st.columns(3)
    m1.metric("Pedidos", inteiro(0 if totais_cli.empty else totais_cli.iat[0, 0]))
    m2.metric("Ordens de serviço", inteiro(0 if totais_cli.empty else totais_cli.iat[0, 1]))
    aberto_valor = 0 if contas.empty or contas.iat[0, 1] is None else contas.iat[0, 1]
    m3.metric("A receber em aberto", brl(aberto_valor))
    if not pedidos.empty:
        st.markdown("**Pedidos deste cliente**")
        pedidos = pedidos.rename(columns={"numero": "Pedido", "data": "Data", "valor": "Valor"})
        pedidos["Data"] = pedidos["Data"].map(data_br)
        mostrar_planilha(
            pedidos,
            width="stretch",
            hide_index=True,
            height=220,
            column_config={"Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f")},
            alt="Pedidos deste cliente",
        )
    if not ordens.empty:
        st.markdown("**Ordens de serviço deste cliente**")
        ordens = ordens.rename(
            columns={"codigo": "OS", "emissao": "Emissão", "veiculo": "Veículo", "status": "Status", "total": "Total"}
        )
        ordens["Emissão"] = ordens["Emissão"].map(data_br)
        mostrar_planilha(
            ordens,
            width="stretch",
            hide_index=True,
            height=220,
            column_config={"Total": st.column_config.NumberColumn("Total", format="R$ %.2f")},
            alt="Ordens de serviço deste cliente",
        )


def _sql_lateral_produto(alias: str = "v") -> str:
    return f"""
        LEFT JOIN LATERAL (
            SELECT p.codigo, p.descricao, p.estoque, p.local_estoque, p.preco_compra
            FROM next_produto p
            WHERE TRIM(COALESCE(p.descricao, '')) <> ''
              AND (
                    (
                        TRIM(COALESCE({alias}.cod_fabricante, '')) <> ''
                        AND (
                            p.cod_fabricante = {alias}.cod_fabricante
                            OR (
                                TRIM(COALESCE(p.cod_fabricante, '')) <> ''
                                AND ltrim(p.cod_fabricante, '0') = ltrim({alias}.cod_fabricante, '0')
                            )
                            OR p.codigo = {alias}.cod_fabricante
                            OR (
                                {alias}.cod_fabricante ~ '^[0-9]+$'
                                AND p.codigo ~ '^[0-9]+$'
                                AND ltrim(p.codigo, '0') = ltrim({alias}.cod_fabricante, '0')
                            )
                        )
                    )
                    OR (
                        TRIM(COALESCE({alias}.cod_original, '')) <> ''
                        AND (
                            p.cod_original = {alias}.cod_original
                            OR p.cod_fabricante = {alias}.cod_original
                            OR p.codigo = {alias}.cod_original
                            OR (
                                TRIM(COALESCE(p.cod_fabricante, '')) <> ''
                                AND ltrim(p.cod_fabricante, '0') = ltrim({alias}.cod_original, '0')
                            )
                        )
                    )
              )
            ORDER BY
              CASE
                WHEN p.cod_fabricante = {alias}.cod_fabricante THEN 0
                WHEN TRIM(COALESCE(p.cod_fabricante, '')) <> ''
                 AND TRIM(COALESCE({alias}.cod_fabricante, '')) <> ''
                 AND ltrim(p.cod_fabricante, '0') = ltrim({alias}.cod_fabricante, '0') THEN 1
                WHEN p.codigo = {alias}.cod_fabricante THEN 2
                ELSE 3
              END,
              p.codigo
            LIMIT 1
        ) prod ON TRUE
    """


def _pecas_pedido(codigo: str) -> pd.DataFrame:
    chave = _chave_numero(codigo)
    pecas = query(
        f"""
        SELECT v.produto, v.unidade, v.quantidade, v.preco, v.marca, v.grupo,
               v.cod_original, v.cod_fabricante, v.nota, v.data, v.cliente,
               v.vendedor, v.condicao, v.status,
               prod.codigo AS codigo_produto,
               prod.descricao AS descricao_produto,
               prod.descricao AS descricao_original,
               prod.estoque AS estoque,
               prod.local_estoque AS local_estoque,
               prod.preco_compra AS preco_compra
        FROM next_venda_item v
        {_sql_lateral_produto("v")}
        WHERE ltrim(COALESCE(v.codvenda, ''), '0') = ?
        ORDER BY v.id
        """,
        (chave,),
    )
    return _completar_pecas_orcamento(chave, pecas)


def _numero_linha(valor) -> float:
    if valor is None:
        return 0.0
    try:
        if pd.isna(valor):
            return 0.0
    except TypeError:
        pass
    try:
        return float(valor)
    except (TypeError, ValueError):
        return 0.0


def _chaves_peca(codigo, fabricante, original, descricao) -> set[str]:
    chaves = set()
    for valor in (codigo, fabricante, original):
        texto = texto_limpo(valor)
        if not texto:
            continue
        chaves.add(texto.casefold())
        if texto.isdigit():
            chaves.add(str(int(texto)))
    nome = re.sub(r"[^a-z0-9]+", "", sem_acento(texto_limpo(descricao)).casefold())
    if len(nome) >= 8:
        chaves.add("n:" + nome)
    return chaves


def _completar_pecas_orcamento(chave: str, pecas: pd.DataFrame) -> pd.DataFrame:
    """A carga de vendas às vezes traz só o óleo. O orçamento vinculado tem os filtros."""
    detalhe = detalhe_do_pedido(chave)
    orcamento = _chave_numero(detalhe.get("codorcamento"))
    total = detalhe.get("valor_total")
    if not orcamento or total is None or pd.isna(total):
        return pecas
    total = round(float(total), 2)
    itens = query(
        """
        SELECT i.codproduto, i.quantidade, i.preco, i.desconto,
               p.descricao, p.unidade, p.marca, p.grupo, p.cod_original, p.cod_fabricante,
               p.local_estoque, p.estoque, p.preco_compra
        FROM next_orcamento_item i
        LEFT JOIN next_produto p ON p.codigo = i.codproduto
        WHERE ltrim(trim(COALESCE(i.codorcamento, '')), '0') = ?
        ORDER BY i.id
        """,
        (orcamento,),
    )
    if itens.empty:
        return pecas
    vendas = []
    venda_soma = 0.0
    for item in pecas.itertuples(index=False):
        qtd = _numero_linha(item.quantidade)
        preco = _numero_linha(item.preco)
        venda_soma += qtd * preco
        vendas.append(
            {
                "chaves": _chaves_peca(
                    item.codigo_produto,
                    item.cod_fabricante,
                    item.cod_original,
                    texto_limpo(item.produto) or texto_limpo(item.descricao_produto),
                ),
                "qtd": round(qtd, 3),
                "preco": round(preco, 2),
                "usado": False,
            }
        )
    venda_soma = round(venda_soma, 2)
    if abs(venda_soma - total) <= 0.05:
        return pecas
    modelo = _modelo_pecas_orcamento(pecas, orcamento, detalhe)
    faltantes = []
    falta = 0.0
    soma_orc = 0.0
    for item in itens.itertuples(index=False):
        qtd = _numero_linha(item.quantidade)
        preco = _numero_linha(item.preco)
        desconto = _numero_linha(item.desconto)
        valor = round(qtd * preco - desconto, 2)
        soma_orc = round(soma_orc + valor, 2)
        chaves = _chaves_peca(item.codproduto, item.cod_fabricante, item.cod_original, item.descricao)
        casou = False
        for venda in vendas:
            if venda["usado"]:
                continue
            if abs(venda["qtd"] - round(qtd, 3)) > 0.001 or abs(venda["preco"] - round(preco, 2)) > 0.02:
                continue
            if chaves & venda["chaves"]:
                venda["usado"] = True
                casou = True
                break
        if casou:
            continue
        falta = round(falta + valor, 2)
        faltantes.append(item)
    if faltantes and abs(venda_soma + falta - total) <= 0.05:
        extra = pd.DataFrame([_linha_peca_orcamento(item, modelo) for item in faltantes])
        completo = extra if pecas.empty else pd.concat([pecas, extra], ignore_index=True)
        completo.attrs["pecas_do_orcamento"] = True
        return completo
    if abs(soma_orc - total) <= 0.05 and len(itens) > len(pecas) and abs(venda_soma - total) > 0.5:
        completo = pd.DataFrame([_linha_peca_orcamento(item, modelo) for item in itens.itertuples(index=False)])
        completo.attrs["pecas_do_orcamento"] = True
        return completo
    return pecas


def _modelo_pecas_orcamento(pecas: pd.DataFrame, orcamento: str, detalhe: dict) -> dict:
    if not pecas.empty:
        return pecas.iloc[0].to_dict()
    cab = query(
        """
        SELECT cliente, condicao_pagto, status
        FROM next_orcamento
        WHERE ltrim(trim(COALESCE(numero, '')), '0') = ?
        LIMIT 1
        """,
        (orcamento,),
    )
    if cab.empty:
        return {
            "data": detalhe.get("data"),
            "nota": detalhe.get("nota_fiscal"),
            "vendedor": None,
        }
    return {
        "cliente": cab.iat[0, 0],
        "condicao": cab.iat[0, 1],
        "status": cab.iat[0, 2],
        "data": detalhe.get("data"),
        "nota": detalhe.get("nota_fiscal"),
        "vendedor": None,
    }


def _linha_peca_orcamento(item, modelo: dict) -> dict:
    linha = dict(modelo)
    descricao = texto_limpo(item.descricao) or texto_limpo(item.codproduto)
    linha.update(
        {
            "produto": descricao,
            "unidade": texto_limpo(item.unidade),
            "quantidade": _numero_linha(item.quantidade),
            "preco": _numero_linha(item.preco),
            "desconto_linha": _numero_linha(item.desconto),
            "marca": texto_limpo(item.marca),
            "grupo": texto_limpo(item.grupo),
            "cod_original": texto_limpo(item.cod_original),
            "cod_fabricante": texto_limpo(item.cod_fabricante),
            "codigo_produto": texto_limpo(item.codproduto),
            "descricao_produto": descricao,
            "descricao_original": descricao,
            "estoque": item.estoque,
            "local_estoque": texto_limpo(item.local_estoque),
            "preco_compra": item.preco_compra,
        }
    )
    return linha


def _grade_produtos_pedido(pecas: pd.DataFrame) -> tuple[pd.DataFrame, float, bool]:
    linhas = []
    custo = 0.0
    tem_custo = False
    for item in pecas.itertuples(index=False):
        qtd = 0.0 if item.quantidade is None or pd.isna(item.quantidade) else float(item.quantidade)
        preco = 0.0 if item.preco is None or pd.isna(item.preco) else float(item.preco)
        desconto = _numero_linha(getattr(item, "desconto_linha", 0))
        codigo_item = (
            texto_limpo(item.codigo_produto)
            or texto_limpo(item.cod_fabricante)
            or texto_limpo(item.cod_original)
        )
        if item.preco_compra is not None and not pd.isna(item.preco_compra):
            tem_custo = True
            custo += qtd * float(item.preco_compra)
        linhas.append(
            {
                "Código": codigo_item,
                "Descrição do produto": (
                    texto_limpo(item.descricao_produto)
                    or texto_limpo(item.descricao_original)
                    or texto_limpo(item.produto)
                ),
                "UN": texto_limpo(item.unidade),
                "Qtde.": qtd,
                "Preço unitário": preco,
                "ICMS (%)": None,
                "IPI (%)": None,
                "ICMSST (%)": None,
                "Tp. desc.": "Valor" if abs(desconto) >= 0.005 else None,
                "Desc.": desconto if abs(desconto) >= 0.005 else None,
                "Valor": round(qtd * preco - desconto, 2),
                "Marca": texto_limpo(item.marca),
                "Grupo": texto_limpo(item.grupo),
                "Local": texto_limpo(item.local_estoque),
                "Qtde. atual": None if item.estoque is None or pd.isna(item.estoque) else float(item.estoque),
                "Cód. original": texto_limpo(item.cod_original),
                "Cód. fabricante": texto_limpo(item.cod_fabricante),
            }
        )
    return pd.DataFrame(linhas), custo, tem_custo


def _descricao_cadastro(codigo: str) -> str:
    texto = texto_limpo(codigo)
    if not texto:
        return ""
    achado = query(
        """
        SELECT descricao
        FROM next_produto
        WHERE TRIM(COALESCE(descricao, '')) <> ''
          AND (
            codigo = ?
            OR cod_fabricante = ?
            OR (
                TRIM(COALESCE(cod_fabricante, '')) <> ''
                AND ltrim(cod_fabricante, '0') = ltrim(?, '0')
            )
            OR (
                ? ~ '^[0-9]+$'
                AND codigo ~ '^[0-9]+$'
                AND ltrim(codigo, '0') = ltrim(?, '0')
            )
          )
        ORDER BY
          CASE
            WHEN codigo = ? THEN 0
            WHEN cod_fabricante = ? THEN 1
            ELSE 2
          END,
          codigo
        LIMIT 1
        """,
        (texto, texto, texto, texto, texto, texto, texto),
    )
    if achado.empty:
        return ""
    return texto_limpo(achado.iat[0, 0])


def _botao_imprimir(tipo: str, codigo: str, chave: str) -> None:
    if st.button("Imprimir", icon=":material/print:", key=f"imp_{chave}"):
        disparar_impressao(html_documento_next(tipo, codigo))


def _executar_impressao_cruz() -> None:
    codigo = st.session_state.pop("cruz_print_id", None)
    tipo = st.session_state.pop("cruz_print_tipo", None)
    if codigo and tipo:
        disparar_impressao(html_documento_next(str(tipo), str(codigo)))


def _html_tabela_servicos(grade: pd.DataFrame) -> str:
    if grade is None or grade.empty:
        return ""
    linhas = [
        "<table class='itens'><thead><tr>",
        "<th>Código</th><th>Serviço</th><th>UN</th><th>Qtde.</th>",
        "<th>Preço unitário</th><th>Desc.</th><th>Valor</th></tr></thead><tbody>",
    ]
    for _, row in grade.iterrows():
        linhas.append(
            "<tr>"
            f"<td>{html.escape(texto_limpo(row.get('Código')))}</td>"
            f"<td>{html.escape(texto_limpo(row.get('Descrição do serviço')))}</td>"
            f"<td>{html.escape(texto_limpo(row.get('UN')))}</td>"
            f"<td class='num'>{html.escape(qtd_txt(row.get('Qtde.')))}</td>"
            f"<td class='num'>{html.escape(brl(row.get('Preço unitário')))}</td>"
            f"<td class='num'>{html.escape(texto_limpo(row.get('Desc.')))}</td>"
            f"<td class='num'>{html.escape(brl(row.get('Valor')))}</td>"
            "</tr>"
        )
    total = float(grade["Valor"].sum()) if "Valor" in grade.columns else 0.0
    linhas.append(
        "<tr><td colspan='6' class='total'>Total dos serviços</td>"
        f"<td class='num total'>{html.escape(brl(total))}</td></tr>"
    )
    linhas.append("</tbody></table>")
    return "".join(linhas)


def _html_tabela_itens(grade: pd.DataFrame) -> str:
    if grade is None or grade.empty:
        return "<p class='texto'>Sem peças neste documento.</p>"
    linhas = [
        "<table class='itens'><thead><tr>",
        "<th>Código</th><th>Descrição</th><th>UN</th><th>Qtde.</th>",
        "<th>Preço unitário</th><th>Valor</th></tr></thead><tbody>",
    ]
    for _, row in grade.iterrows():
        linhas.append(
            "<tr>"
            f"<td>{html.escape(texto_limpo(row.get('Código')))}</td>"
            f"<td>{html.escape(texto_limpo(row.get('Descrição do produto')))}</td>"
            f"<td>{html.escape(texto_limpo(row.get('UN')))}</td>"
            f"<td class='num'>{html.escape(qtd_txt(row.get('Qtde.')))}</td>"
            f"<td class='num'>{html.escape(brl(row.get('Preço unitário')))}</td>"
            f"<td class='num'>{html.escape(brl(row.get('Valor')))}</td>"
            "</tr>"
        )
    total = float(grade["Valor"].sum()) if "Valor" in grade.columns else 0.0
    linhas.append(
        f"<tr><td colspan='5' class='total'>Total dos produtos</td>"
        f"<td class='num total'>{html.escape(brl(total))}</td></tr>"
    )
    linhas.append("</tbody></table>")
    return "".join(linhas)


def html_documento_next(tipo: str, codigo: str) -> str:
    titulos = {
        "pedido": "PEDIDO DE VENDA",
        "orcamento": "ORÇAMENTO",
        "os": "ORDEM DE SERVIÇO",
    }
    titulo = titulos.get(tipo, "DOCUMENTO")
    numero = _chave_numero(codigo)
    campos: list[tuple[str, str]] = []
    obs = ""
    grade = pd.DataFrame()
    servicos_html = ""
    total_txt = "—"
    if tipo == "pedido":
        garantir_pedido_detalhe()
        pecas = _pecas_pedido(codigo)
        detalhe = detalhe_do_pedido(codigo)
        cab = pecas.iloc[0] if not pecas.empty else None
        cliente = texto_limpo(cab["cliente"]) if cab is not None else ""
        campos = [
            ("Pedido", numero),
            ("Data de emissão", data_br(detalhe.get("data")) or (data_br(cab["data"]) if cab is not None else "")),
            ("Data de entrega", data_br(detalhe.get("data_saida"))),
            ("Hora", _texto_detalhe(detalhe.get("hora"))),
            ("Cliente", cliente),
            ("Vendedor", texto_limpo(cab["vendedor"]) if cab is not None else ""),
            ("Condição de pagamento", texto_limpo(cab["condicao"]) if cab is not None else ""),
            ("Nota fiscal", _texto_detalhe(detalhe.get("nota_fiscal"))),
            ("Orçamento", _texto_detalhe(detalhe.get("codorcamento"))),
            ("O.S. NeXT", _texto_detalhe(detalhe.get("codos"))),
            ("O.S. Oficina", _texto_detalhe(detalhe.get("os_oficina"))),
            ("Status", texto_limpo(cab["status"]) if cab is not None else ""),
        ]
        obs = _texto_detalhe(detalhe.get("observacoes"))
        grade, _custo, _tem = _grade_produtos_pedido(pecas) if not pecas.empty else (pd.DataFrame(), 0.0, False)
        total_planilha = detalhe.get("valor_total")
        if total_planilha is not None and not pd.isna(total_planilha):
            total_txt = brl(total_planilha)
        elif not grade.empty:
            total_txt = brl(grade["Valor"].sum())
    elif tipo == "orcamento":
        garantir_orcamento_item()
        cab = query(
            """
            SELECT numero, emissao, cliente, status, condicao_pagto, condicao_entrega, valor
            FROM next_orcamento
            WHERE numero = ?
            """,
            (codigo,),
        )
        linha = cab.iloc[0] if not cab.empty else None
        campos = [
            ("Orçamento", numero),
            ("Data de emissão", data_br(linha["emissao"]) if linha is not None else ""),
            ("Cliente", texto_limpo(linha["cliente"]) if linha is not None else ""),
            ("Status", texto_limpo(linha["status"]) if linha is not None else ""),
            ("Condição de pagamento", texto_limpo(linha["condicao_pagto"]) if linha is not None else ""),
            ("Condição de entrega", texto_limpo(linha["condicao_entrega"]) if linha is not None else ""),
        ]
        vinculos = codigos_do_vinculo(pedidos_ligados("codorcamento", codigo))
        campos.extend(
            [
                ("Pedido", vinculos.get("pedido") or ""),
                ("O.S. NeXT", vinculos.get("os_next") or ""),
                ("O.S. Oficina", vinculos.get("os_oficina") or ""),
            ]
        )
        obs_frame = query(
            """
            SELECT observacoes
            FROM next_pedido_detalhe
            WHERE codorcamento = ?
              AND TRIM(COALESCE(observacoes, '')) <> ''
            ORDER BY codvenda
            LIMIT 1
            """,
            (_chave_numero(codigo),),
        )
        if not obs_frame.empty:
            obs = _texto_detalhe(obs_frame.iat[0, 0])
        grade = _grade_produtos_orcamento(codigo)
        if linha is not None and linha["valor"] is not None and not pd.isna(linha["valor"]):
            total_txt = brl(linha["valor"])
        elif not grade.empty:
            total_txt = brl(grade["Valor"].sum())
    else:
        garantir_os_detalhe()
        cab = query(
            """
            SELECT codigo, emissao, cliente, tipo, funcionario, veiculo, chassi, status, baixa,
                   total_produtos, total_servicos, total, problema, observacoes, diagnostico
            FROM next_os
            WHERE codigo = ?
            """,
            (codigo,),
        )
        linha = cab.iloc[0] if not cab.empty else None
        campos = [
            ("O.S. NeXT", numero),
            ("Data de emissão", data_br(linha["emissao"]) if linha is not None else ""),
            ("Data da baixa", data_br(linha["baixa"]) if linha is not None else ""),
            ("Cliente", texto_limpo(linha["cliente"]) if linha is not None else ""),
            ("Funcionário", texto_limpo(linha["funcionario"]) if linha is not None else ""),
            ("Veículo", texto_limpo(linha["veiculo"]) if linha is not None else ""),
            ("Chassi", texto_limpo(linha["chassi"]) if linha is not None else ""),
            ("Tipo", texto_limpo(linha["tipo"]) if linha is not None else ""),
            ("Status", texto_limpo(linha["status"]) if linha is not None else ""),
            ("Problema", texto_limpo(linha["problema"]) if linha is not None else ""),
            ("Diagnóstico", texto_limpo(linha["diagnostico"]) if linha is not None else ""),
        ]
        obs = texto_limpo(linha["observacoes"]) if linha is not None else ""
        grade = _grade_produtos_os(codigo)
        servicos_html = _html_tabela_servicos(_grade_servicos_os(codigo))
        if linha is not None and linha["total"] is not None and not pd.isna(linha["total"]):
            total_txt = brl(linha["total"])
        elif not grade.empty:
            total_txt = brl(grade["Valor"].sum())
    if tipo == "pedido":
        notas_imp = mapa_notas_pedido([numero]).get(numero, "")
    elif tipo == "orcamento":
        notas_imp = mapa_notas_orcamento([numero]).get(numero, "")
    else:
        notas_imp = mapa_notas_os_next([numero]).get(numero, "")
    if notas_imp:
        campos.append(("Notas fiscais", notas_imp))
    corpo_campos = "".join(_linha_doc(rotulo, valor) for rotulo, valor in campos if texto_limpo(valor))
    obs_html = _linha_doc("Observações", obs) if obs else ""
    estilo = _estilo_documento() + """
    table.itens th { width: auto; }
    table.itens td.num, table.itens td.total { text-align: right; }
    """
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{html.escape(titulo)} {html.escape(numero)} — {html.escape(TITULO)}</title>
<style>{estilo}</style>
</head>
<body>
{_cabecalho_documento(f"{titulo} Nº {numero}")}
<table>
{corpo_campos}
{obs_html}
{_linha_doc("Total", total_txt)}
</table>
{_html_tabela_itens(grade)}
{servicos_html}
<p class="texto">{html.escape(ENDERECO_EMPRESA)}, {html.escape(date.today().strftime("%d/%m/%Y"))}.</p>
<div class="assinatura">{html.escape(TITULO)}<br>CNPJ {html.escape(documento_empresa(CNPJ_NUMERO))}</div>
</body>
</html>"""


def ficha_pedido(codigo: str) -> None:
    pecas = _pecas_pedido(codigo)
    st.subheader(f"Pedido {_chave_numero(codigo)}")
    destaque_pedido(codigo)
    detalhe = detalhe_do_pedido(codigo)
    if detalhe or not pecas.empty:
        _botao_imprimir("pedido", codigo, f"ped_{_chave_numero(codigo)}")
        mostrar_cartao_pedido(codigo, detalhe)
    if pecas.empty:
        if not detalhe:
            st.info("Pedido não encontrado.")
            return
        orcamento_numero = _texto_detalhe(detalhe.get("codorcamento"))
        cliente = ""
        condicao = ""
        entrega = ""
        if orcamento_numero:
            quote = query(
                """
                SELECT cliente, condicao_pagto, condicao_entrega
                FROM next_orcamento
                WHERE numero = ?
                """,
                (orcamento_numero,),
            )
            if not quote.empty:
                cliente = texto_limpo(quote.iat[0, 0])
                condicao = texto_limpo(quote.iat[0, 1])
                entrega = texto_limpo(quote.iat[0, 2])
        chave = sem_acento(codigo).replace(" ", "_")
        st.caption(
            f"{cliente or 'Sem cliente'} · {data_br(detalhe.get('data')) or 'sem data'} · "
            f"{condicao or 'sem condição de pagamento'} · {entrega or 'sem condição de entrega'}"
        )
        texto_cruz, refs_cruz = cruzamento_grupo(pedido=_chave_numero(codigo))
        nota_pedido = juntar_obs_cruzamento(_texto_detalhe(detalhe.get("observacoes")), texto_cruz)
        if nota_pedido or refs_cruz:
            if refs_cruz:
                esquerda, direita = st.columns([3, 1.4], vertical_alignment="top")
                with esquerda:
                    st.text_area(
                        "Observações do pedido",
                        value=nota_pedido or "Sem observações.",
                        height=140,
                        disabled=True,
                        key=f"ped_vazio_{chave}_obs",
                    )
                with direita:
                    st.markdown("**Documentos**")
                    mostrar_botoes_cruzamento(refs_cruz, f"ped_vazio_{chave}")
            else:
                st.caption(nota_pedido)
        botao_financeiro_vinculado(_chave_numero(codigo), f"fin_ped_vazio_{chave}")
        st.info("Este pedido não tem a lista de peças na carga de vendas.")
        return
    cab = pecas.iloc[0]
    cliente = texto_limpo(cab["cliente"])
    codigo_cliente = ""
    if cliente:
        achado = query(
            """
            SELECT codigo
            FROM next_cadastro
            WHERE papel = 'cliente'
              AND upper(trim(nome)) = upper(trim(?))
            ORDER BY codigo
            LIMIT 1
            """,
            (cliente,),
        )
        if not achado.empty:
            codigo_cliente = texto_limpo(achado.iat[0, 0])
    notas = query(
        """
        SELECT DISTINCT n.codigo, n.nota, n.data, n.valor, n.status, n.orcamento,
               o.emissao AS orcamento_data, o.status AS orcamento_status, o.valor AS orcamento_valor
        FROM next_venda_item v
        JOIN next_nf_saida n ON n.nota = v.nota
        LEFT JOIN next_orcamento o ON o.numero = n.orcamento
        WHERE v.codvenda = ?
          AND TRIM(COALESCE(v.nota, '')) <> ''
          AND TRIM(COALESCE(n.nota, '')) <> ''
        ORDER BY n.data
        """,
        (codigo,),
    )
    nota_numero = ""
    orcamento_numero = ""
    if not notas.empty:
        nota_numero = texto_limpo(notas.iloc[0]["nota"])
        orcamento_numero = texto_limpo(notas.iloc[0]["orcamento"])
    if _texto_detalhe(detalhe.get("codorcamento")):
        orcamento_numero = _texto_detalhe(detalhe.get("codorcamento"))
    if _texto_detalhe(detalhe.get("nota_fiscal")):
        nota_numero = _texto_detalhe(detalhe.get("nota_fiscal"))
    os_next = _texto_detalhe(detalhe.get("codos"))
    os_oficina = _texto_detalhe(detalhe.get("os_oficina"))
    data_emissao = data_br(detalhe.get("data")) or data_br(cab["data"])
    data_entrega = data_br(detalhe.get("data_saida"))
    hora_pedido = _texto_detalhe(detalhe.get("hora"))
    observacao = _texto_detalhe(detalhe.get("observacoes"))
    condicao_pagto = texto_limpo(cab["condicao"])
    condicao_entrega = ""
    if orcamento_numero:
        condicoes = query(
            """
            SELECT condicao_pagto, condicao_entrega
            FROM next_orcamento
            WHERE numero = ?
            """,
            (orcamento_numero,),
        )
        if not condicoes.empty:
            if not condicao_pagto:
                condicao_pagto = texto_limpo(condicoes.iat[0, 0])
            condicao_entrega = texto_limpo(condicoes.iat[0, 1])
    chave = sem_acento(codigo).replace(" ", "_")
    liberado = indagar_edicao("pedido", codigo, f"o pedido {codigo}")
    _preparar_campos("pedido", codigo, liberado)
    with st.container(border=True):
        st.markdown("**Dados do pedido**")
        botao_financeiro_vinculado(_chave_numero(codigo), f"fin_ped_{chave}")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            _campo_pedido("Data emissão", data_emissao, f"ped_{chave}_emissao", campo="emissao")
        with c2:
            _campo_pedido("Data entrega", data_entrega, f"ped_{chave}_entrega", campo="entrega")
        with c3:
            _campo_pedido("Hora", hora_pedido, f"ped_{chave}_hora", campo="hora")
        with c4:
            _campo_pedido("Status do pedido", cab["status"], f"ped_{chave}_status", campo="status")
        c1, c2, c3, c4 = st.columns([1, 3, 1.2, 2], vertical_alignment="bottom")
        with c1:
            _campo_pedido("Código do cliente", codigo_cliente, f"ped_{chave}_codcli", campo="codcli")
        with c2:
            _campo_pedido("Razão social/nome do cliente", cliente, f"ped_{chave}_nome", campo="cliente")
        with c3:
            botao_cliente(cliente, f"ped_{chave}")
        with c4:
            _campo_pedido("Tabela de preços", "", f"ped_{chave}_tabela", campo="tabela")
        c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
        with c1:
            _campo_pedido("Contato", "", f"ped_{chave}_contato", campo="contato")
        with c2:
            _campo_pedido("Vendedor", cab["vendedor"], f"ped_{chave}_vend", campo="vendedor")
        with c3:
            _campo_pedido("Condições de pagamento", condicao_pagto, f"ped_{chave}_pagto", campo="condicao")
        with c4:
            _campo_pedido("Nota fiscal", nota_numero, f"ped_{chave}_nf", campo="nota")
        c1, c2, c3, c4 = st.columns([2, 1, 3, 1])
        with c1:
            _campo_pedido("Condições de entrega", condicao_entrega, f"ped_{chave}_ent", campo="cond_entrega")
        with c2:
            _campo_pedido("Cód. transportador", "", f"ped_{chave}_codtr", campo="cod_transp")
        with c3:
            _campo_pedido("Nome/razão social do transportador", "", f"ped_{chave}_transp", campo="transportador")
        with c4:
            _campo_pedido("Valor do frete", "", f"ped_{chave}_frete", campo="frete")
        texto_cruz, refs_cruz = cruzamento_grupo(pedido=_chave_numero(codigo))
        _campo_pedido(
            "Observações do pedido",
            observacao,
            f"ped_{chave}_obs",
            campo="obs",
            extra=texto_cruz,
            refs=refs_cruz,
            multilinha=True,
        )
        extras = [
            ("CPF", detalhe.get("cpf"), "cpf"),
            ("Quantidade", detalhe.get("quantidade"), "quantidade_detalhe"),
            ("Marca", detalhe.get("marca"), "marca_detalhe"),
            ("Número", detalhe.get("numero"), "numero_detalhe"),
        ]
        extras = [item for item in extras if _texto_detalhe(item[1])]
        if extras:
            colunas_extra = st.columns(len(extras))
            for coluna, (rotulo, valor, campo) in zip(colunas_extra, extras, strict=True):
                with coluna:
                    _campo_pedido(rotulo, _texto_detalhe(valor), f"ped_{chave}_{campo}", campo=campo)
        if liberado and st.button("Gravar alterações", type="primary", key=f"gravar_ped_{chave}"):
            valores = _valores_editados()
            gravar_campos("pedido", codigo, valores)
            aplicar_pedido(codigo, valores)
            st.session_state.nx_editavel = False
            st.success("Pedido gravado.")
            st.rerun()
    st.session_state.nx_editavel = False
    painel_do_cliente(cliente, f"ped_{chave}")
    if pecas.attrs.get("pecas_do_orcamento"):
        st.caption(
            "A carga de vendas deste pedido não trouxe todas as peças. "
            "Os itens que faltavam foram completados pelo orçamento vinculado, que fecha o total."
        )
    grade, custo, tem_custo = _grade_produtos_pedido(pecas)
    total_produtos = round(float(grade["Valor"].sum()), 2) if not grade.empty else 0.0
    produtos, servicos = st.tabs(["Dados dos produtos", "Dados de serviços"])
    with produtos:
        mostrar_planilha(
            grade,
            width="stretch",
            hide_index=True,
            height=min(420, max(180, 48 + len(grade) * 36)),
            column_config={
                "Código": st.column_config.TextColumn("Código", width="small"),
                "Descrição do produto": st.column_config.TextColumn("Descrição do produto", width=170),
                "UN": st.column_config.TextColumn("UN", width="small"),
                "Qtde.": st.column_config.NumberColumn("Qtde.", format="%.3f", width="small"),
                "Preço unitário": st.column_config.NumberColumn("Preço unitário", format="R$ %.2f"),
                "ICMS (%)": st.column_config.NumberColumn("ICMS (%)", format="%.2f"),
                "IPI (%)": st.column_config.NumberColumn("IPI (%)", format="%.2f"),
                "ICMSST (%)": st.column_config.NumberColumn("ICMSST (%)", format="%.2f"),
                "Tp. desc.": st.column_config.TextColumn("Tp. desc.", width="small"),
                "Desc.": st.column_config.NumberColumn("Desc.", format="R$ %.2f"),
                "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
                "Marca": st.column_config.TextColumn("Marca"),
                "Grupo": st.column_config.TextColumn("Grupo"),
                "Local": st.column_config.TextColumn("Local", width="small"),
                "Qtde. atual": st.column_config.NumberColumn("Qtde. atual", format="%.3f"),
                "Cód. original": st.column_config.TextColumn("Cód. original"),
                "Cód. fabricante": st.column_config.TextColumn("Cód. fabricante"),
            },
            alt=f"Produtos do pedido {codigo}",
        )
    with servicos:
        st.info("Este pedido não tem linhas de serviço na carga. Os itens exportados são produtos.")
    with st.container(border=True):
        st.markdown("**Totais**")
        t1, t2, t3, t4, t5 = st.columns(5)
        t1.metric("Itens", f"{float(grade['Qtde.'].sum()):,.3f}".replace(",", "X").replace(".", ",").replace("X", "."))
        t2.metric("Total produtos", brl(total_produtos))
        desconto_total = detalhe.get("valor_desconto_total")
        total_planilha = detalhe.get("valor_total")
        desconto_vazio = desconto_total is None or pd.isna(desconto_total)
        total_vazio = total_planilha is None or pd.isna(total_planilha)
        t3.metric("Total serviços", "—")
        t4.metric("Desconto", "—" if desconto_vazio else brl(desconto_total))
        t5.metric("Total do pedido", brl(total_produtos if total_vazio else total_planilha))
        mostrar_pago_em_aberto(
            f"Pedido {_chave_numero(codigo)}",
            pedido=_chave_numero(codigo),
            os_oficina=_texto_detalhe(detalhe.get("os_oficina")),
            os_next=_texto_detalhe(detalhe.get("codos")),
            os_top=texto_os_top(_texto_detalhe(detalhe.get("observacoes"))),
        )
        if tem_custo and custo:
            lucro = round(total_produtos - custo, 2)
            margem = round(lucro / custo * 100, 2)
            m1, m2 = st.columns(2)
            m1.metric("Margem sobre o custo atual (%)", f"{margem:.2f}".replace(".", ","))
            m2.metric("Margem sobre o custo atual (R$)", brl(lucro))
            st.caption("A margem usa o custo de compra gravado hoje no cadastro do produto, não o custo do dia da venda.")
        st.caption(
            "Hora, entrega, observação, desconto, nota e total do pedido vêm da planilha de detalhes quando ela traz o campo. "
            "As linhas de serviço e os impostos não vieram nessa planilha. Estoque e local são os do cadastro atual. "
            "Quando a linha da venda não trouxe o nome da peça, a descrição é a do cadastro, inclusive se o código do fabricante vier com zeros à esquerda. "
        )
    if not notas.empty:
        for nota in notas.itertuples(index=False):
            if st.button(f"Abrir nota de saída {nota.nota}", key=f"cruz_ir_nfs_{nota.codigo}"):
                ir_documento_cruz("saida", str(nota.codigo))
            if texto_limpo(nota.orcamento) and st.button(
                f"Abrir orçamento {nota.orcamento}", key=f"cruz_ir_orc_{nota.codigo}"
            ):
                ir_documento_cruz("orcamento", str(nota.orcamento))
    mostrar_historico_alteracao("pedido", codigo)


def _texto_desconto_os(tipo, valor) -> tuple[str, str]:
    numero = 0.0 if valor is None or pd.isna(valor) else float(valor)
    if abs(numero) < 0.005:
        return "", ""
    if str(tipo or "") == "2":
        return "Percentual", f"{numero:.2f}".replace(".", ",") + "%"
    return "Valor", brl(numero)


def _descricao_peca_os(cadastro: str, fabricante: str, pedidos: list[tuple[str, str]]) -> str:
    alvo = sem_acento(cadastro).casefold()
    fab = sem_acento(fabricante).casefold()
    for produto, codigo_fab in pedidos:
        if alvo and sem_acento(produto).casefold() == alvo:
            return texto_limpo(produto)
        if fab and sem_acento(codigo_fab).casefold() == fab:
            return texto_limpo(produto)
    return texto_limpo(cadastro)


def _grade_servicos_os(codigo: str) -> pd.DataFrame:
    garantir_os_detalhe()
    itens = query(
        """
        SELECT i.codservico, i.quantidade, i.preco, i.tipo_desconto, i.desconto,
               s.descricao, s.unidade
        FROM next_os_servico i
        LEFT JOIN next_servico s ON s.codigo = i.codservico
        WHERE i.codos = ?
        ORDER BY i.id
        """,
        (codigo,),
    )
    linhas = []
    for item in itens.itertuples(index=False):
        qtd = 0.0 if item.quantidade is None or pd.isna(item.quantidade) else float(item.quantidade)
        preco = 0.0 if item.preco is None or pd.isna(item.preco) else float(item.preco)
        tipo, desconto = _texto_desconto_os(item.tipo_desconto, item.desconto)
        linhas.append(
            {
                "Código": texto_limpo(item.codservico),
                "Descrição do serviço": texto_limpo(item.descricao),
                "UN": texto_limpo(item.unidade),
                "Qtde.": qtd,
                "Preço unitário": preco,
                "Tp. desc.": tipo,
                "Desc.": desconto,
                "Valor": round(qtd * preco, 2),
            }
        )
    return pd.DataFrame(linhas)


def _grade_produtos_os(codigo: str) -> pd.DataFrame:
    pecas = query(
        """
        SELECT i.codproduto, i.quantidade, i.preco, i.tipo_desconto, i.desconto,
               p.descricao, p.unidade, p.marca, p.grupo, p.cod_original, p.cod_fabricante,
               p.local_estoque, p.estoque
        FROM next_os_item i
        LEFT JOIN next_produto p ON p.codigo = i.codproduto
        WHERE i.codos = ?
        ORDER BY i.id
        """,
        (codigo,),
    )
    pedidos = query(
        """
        SELECT v.produto, v.cod_fabricante
        FROM next_venda_item v
        JOIN next_pedido_detalhe d ON ltrim(COALESCE(v.codvenda, ''), '0') = d.codvenda
        WHERE d.codos = ?
        """,
        (codigo,),
    )
    pares = [
        (texto_limpo(item.produto), texto_limpo(item.cod_fabricante))
        for item in pedidos.itertuples(index=False)
    ]
    linhas = []
    for item in pecas.itertuples(index=False):
        qtd = 0.0 if item.quantidade is None or pd.isna(item.quantidade) else float(item.quantidade)
        preco = 0.0 if item.preco is None or pd.isna(item.preco) else float(item.preco)
        tipo, desconto = _texto_desconto_os(item.tipo_desconto, item.desconto)
        linhas.append(
            {
                "Código": texto_limpo(item.codproduto),
                "Descrição do produto": _descricao_peca_os(
                    texto_limpo(item.descricao) or _descricao_cadastro(texto_limpo(item.codproduto)),
                    texto_limpo(item.cod_fabricante),
                    pares,
                ),
                "UN": texto_limpo(item.unidade),
                "Qtde.": qtd,
                "Preço unitário": preco,
                "Tp. desc.": tipo,
                "Desc.": desconto,
                "Valor": round(qtd * preco, 2),
                "Marca": texto_limpo(item.marca),
                "Grupo": texto_limpo(item.grupo),
                "Local": texto_limpo(item.local_estoque),
                "Qtde. atual": None if item.estoque is None or pd.isna(item.estoque) else float(item.estoque),
                "Cód. original": texto_limpo(item.cod_original),
                "Cód. fabricante": texto_limpo(item.cod_fabricante),
            }
        )
    return pd.DataFrame(linhas)


def _grade_produtos_orcamento(codigo: str) -> pd.DataFrame:
    pecas = query(
        """
        SELECT i.codproduto, i.quantidade, i.preco, i.desconto,
               p.descricao, p.unidade, p.marca, p.grupo, p.cod_original, p.cod_fabricante,
               p.local_estoque, p.estoque
        FROM next_orcamento_item i
        LEFT JOIN next_produto p ON p.codigo = i.codproduto
        WHERE i.codorcamento = ?
        ORDER BY i.id
        """,
        (codigo,),
    )
    pedidos = query(
        """
        SELECT v.produto, v.cod_fabricante
        FROM next_venda_item v
        JOIN next_pedido_detalhe d ON ltrim(COALESCE(v.codvenda, ''), '0') = d.codvenda
        WHERE d.codorcamento = ?
        """,
        (codigo,),
    )
    pares = [
        (texto_limpo(item.produto), texto_limpo(item.cod_fabricante))
        for item in pedidos.itertuples(index=False)
    ]
    linhas = []
    for item in pecas.itertuples(index=False):
        qtd = 0.0 if item.quantidade is None or pd.isna(item.quantidade) else float(item.quantidade)
        preco = 0.0 if item.preco is None or pd.isna(item.preco) else float(item.preco)
        desconto = 0.0 if item.desconto is None or pd.isna(item.desconto) else float(item.desconto)
        linhas.append(
            {
                "Código": texto_limpo(item.codproduto),
                "Descrição do produto": _descricao_peca_os(
                    texto_limpo(item.descricao) or _descricao_cadastro(texto_limpo(item.codproduto)),
                    texto_limpo(item.cod_fabricante),
                    pares,
                ),
                "UN": texto_limpo(item.unidade),
                "Qtde.": qtd,
                "Preço unitário": preco,
                "Desc.": desconto,
                "Valor": round(qtd * preco - desconto, 2),
                "Marca": texto_limpo(item.marca),
                "Grupo": texto_limpo(item.grupo),
                "Local": texto_limpo(item.local_estoque),
                "Qtde. atual": None if item.estoque is None or pd.isna(item.estoque) else float(item.estoque),
                "Cód. original": texto_limpo(item.cod_original),
                "Cód. fabricante": texto_limpo(item.cod_fabricante),
            }
        )
    return pd.DataFrame(linhas)


def ficha_os(codigo: str) -> None:
    garantir_os_detalhe()
    cab = query(
        """
        SELECT codigo, emissao, cliente, tipo, funcionario, veiculo, chassi, status, baixa,
               total_produtos, total_servicos, total, codcli, hora_emissao, hora_baixa,
               problema, entrada, aprovacao, observacoes, diagnostico
        FROM next_os
        WHERE codigo = ?
        """,
        (codigo,),
    )
    st.subheader("Ordem de serviço NeXT")
    if cab.empty:
        st.info("Ordem de serviço não encontrada.")
        return
    _botao_imprimir("os", codigo, f"os_{_chave_numero(codigo)}")
    linha = cab.iloc[0]
    mostrar_destaque_documento(
        f"O.S. NeXT {_chave_numero(codigo)}",
        _numero_documento(linha["total"]),
        None,
        "",
    )
    mostrar_pedidos_da_os("next", codigo)
    cliente = texto_limpo(linha["cliente"])
    codigo_cliente = _texto_detalhe(linha["codcli"]) or _codigo_cliente(cliente)
    grade_produtos = _grade_produtos_os(codigo)
    chave = sem_acento(codigo).replace(" ", "_")
    liberado = indagar_edicao("os", codigo, f"a ordem {codigo}")
    _preparar_campos("os", codigo, liberado)
    with st.container(border=True):
        st.markdown("**Dados da ordem**")
        vinculos = codigos_do_vinculo(pedidos_ligados("codos", codigo))
        mostrar_codigos_vinculados(
            f"os_{chave}",
            vinculos["pedido"],
            vinculos["orcamento"],
            _juntar_codigos([codigo, vinculos["os_next"]]),
            vinculos["os_oficina"],
            juntar_numeros(texto_os_top(_texto_detalhe(linha["observacoes"])), vinculos.get("os_top")),
        )
        mostrar_bloco_notas(mapa_notas_os_next([_chave_numero(codigo)]).get(_chave_numero(codigo), ""))
        botao_financeiro_vinculado(_chave_numero(codigo), f"fin_os_{chave}")
        mostrar_baixas_pedidos(vinculos["pedido"], f"baixa_osnext_{chave}")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            _campo_pedido("O.S. NeXT", linha["codigo"], f"os_{chave}_num", travado=True, campo="numero")
        with c2:
            _campo_pedido("Data de emissão", data_br(linha["emissao"]), f"os_{chave}_emissao", campo="emissao")
        with c3:
            _campo_pedido("Data da baixa", data_br(linha["baixa"]), f"os_{chave}_baixa", campo="baixa")
        with c4:
            _campo_pedido("Status", linha["status"], f"os_{chave}_status", campo="status")
        with c5:
            _campo_pedido("Tipo", linha["tipo"], f"os_{chave}_tipo", campo="tipo")
        c1, c2, c3 = st.columns([1, 3, 1.2], vertical_alignment="bottom")
        with c1:
            _campo_pedido("Código do cliente", codigo_cliente, f"os_{chave}_codcli", campo="codcli")
        with c2:
            _campo_pedido("Cliente", cliente, f"os_{chave}_nome", campo="cliente")
        with c3:
            botao_cliente(cliente, f"os_{chave}")
        _campo_pedido("Funcionário", linha["funcionario"], f"os_{chave}_func", campo="funcionario")
        c1, c2 = st.columns(2)
        with c1:
            _campo_pedido("Veículo", linha["veiculo"], f"os_{chave}_veic", campo="veiculo")
        with c2:
            _campo_pedido("Chassi", linha["chassi"], f"os_{chave}_chassi", campo="chassi")
        c1, c2, c3 = st.columns(3)
        with c1:
            _campo_pedido("Hora de emissão", linha["hora_emissao"], f"os_{chave}_hora", campo="hora_emissao")
        with c2:
            _campo_pedido("Hora da baixa", linha["hora_baixa"], f"os_{chave}_hrbaixa", campo="hora_baixa")
        with c3:
            _campo_pedido("Data de aprovação", data_br(linha["aprovacao"]), f"os_{chave}_aprov", campo="aprovacao")
        _campo_pedido("Problema", linha["problema"], f"os_{chave}_prob", campo="problema")
        _campo_pedido("Entrada", linha["entrada"], f"os_{chave}_entrada", campo="entrada")
        texto_cruz, refs_cruz = cruzamento_grupo(os_next=_chave_numero(codigo))
        _campo_pedido(
            "Observações",
            linha["observacoes"],
            f"os_{chave}_obs",
            campo="observacoes",
            extra=texto_cruz,
            refs=refs_cruz,
            multilinha=True,
        )
        if liberado and st.button("Gravar alterações", type="primary", key=f"gravar_os_{chave}"):
            valores = _valores_editados()
            gravar_campos("os", codigo, valores)
            aplicar_os(codigo, valores)
            st.session_state.nx_editavel = False
            st.success("Ordem de serviço gravada.")
            st.rerun()
    st.session_state.nx_editavel = False
    painel_do_cliente(cliente, f"os_{chave}")
    produtos, servicos = st.tabs(["Dados dos produtos", "Dados de serviços"])
    with produtos:
        st.metric("Total de produtos", brl(linha["total_produtos"]))
        if grade_produtos.empty:
            st.info("Esta ordem não tem peças na planilha de produtos.", title="Peças")
        else:
            mostrar_planilha(
                grade_produtos,
                width="stretch",
                hide_index=True,
                height=min(420, max(180, 48 + len(grade_produtos) * 36)),
                column_config={
                    "Código": st.column_config.TextColumn("Código", width="small"),
                    "Descrição do produto": st.column_config.TextColumn("Descrição do produto", width=170),
                    "UN": st.column_config.TextColumn("UN", width="small"),
                    "Qtde.": st.column_config.NumberColumn("Qtde.", format="%.3f", width="small"),
                    "Preço unitário": st.column_config.NumberColumn("Preço unitário", format="R$ %.2f"),
                    "Tp. desc.": st.column_config.TextColumn("Tp. desc.", width="small"),
                    "Desc.": st.column_config.TextColumn("Desc.", width="small"),
                    "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
                    "Marca": st.column_config.TextColumn("Marca"),
                    "Grupo": st.column_config.TextColumn("Grupo"),
                    "Local": st.column_config.TextColumn("Local", width="small"),
                    "Qtde. atual": st.column_config.NumberColumn("Qtde. atual", format="%.3f"),
                    "Cód. original": st.column_config.TextColumn("Cód. original"),
                    "Cód. fabricante": st.column_config.TextColumn("Cód. fabricante"),
                },
                alt=f"Produtos da ordem {codigo}",
            )
            st.caption(
                "As peças vêm da planilha de produtos da O.S. A descrição é a do pedido vinculado quando a peça é a mesma. "
                "O total de produtos é a soma de quantidade vezes preço unitário. O desconto fica na linha: "
                "tipo 1 é valor e tipo 2 é percentual."
            )
    with servicos:
        st.metric("Total de serviços", brl(linha["total_servicos"]))
        grade_servicos = _grade_servicos_os(codigo)
        if grade_servicos.empty:
            valor_servico = linha["total_servicos"]
            tem_valor = valor_servico is not None and not pd.isna(valor_servico) and float(valor_servico) != 0
            st.info(
                "Esta ordem tem o total de serviços, sem linhas na tabela de serviços cobrados."
                if tem_valor
                else "Esta ordem não tem serviço cobrado.",
                title="Serviços",
            )
        else:
            mostrar_planilha(
                grade_servicos,
                width="stretch",
                hide_index=True,
                height=min(420, max(180, 48 + len(grade_servicos) * 36)),
                column_config={
                    "Código": st.column_config.TextColumn("Código", width="small"),
                    "Descrição do serviço": st.column_config.TextColumn("Descrição do serviço", width=280),
                    "UN": st.column_config.TextColumn("UN", width="small"),
                    "Qtde.": st.column_config.NumberColumn("Qtde.", format="%.3f", width="small"),
                    "Preço unitário": st.column_config.NumberColumn("Preço unitário", format="R$ %.2f"),
                    "Tp. desc.": st.column_config.TextColumn("Tp. desc.", width="small"),
                    "Desc.": st.column_config.TextColumn("Desc.", width="small"),
                    "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
                },
                alt=f"Serviços da ordem {codigo}",
            )
            st.caption(
                "O código do serviço cobrado cruza com o cadastro de serviços. "
                "O total de serviços da ordem é a soma de quantidade vezes preço unitário. "
                "O desconto fica na linha: tipo 1 é valor e tipo 2 é percentual."
            )
        diagnostico = texto_limpo(linha["diagnostico"])
        if diagnostico:
            st.text_area(
                "Diagnóstico",
                value=diagnostico,
                height=120,
                disabled=True,
                key=f"os_{chave}_diag",
            )
    with st.container(border=True):
        st.markdown("**Totais**")
        t1, t2, t3 = st.columns(3)
        t1.metric("Total produtos", brl(linha["total_produtos"]))
        t2.metric("Total serviços", brl(linha["total_servicos"]))
        t3.metric("Total da ordem", brl(linha["total"]))
        mostrar_pago_em_aberto(
            f"O.S. NeXT {_chave_numero(codigo)}",
            pedido=vinculos["pedido"],
            os_oficina=vinculos["os_oficina"],
            os_next=_juntar_codigos([codigo, vinculos["os_next"]]),
            os_top=juntar_numeros(texto_os_top(_texto_detalhe(linha["observacoes"])), vinculos.get("os_top")),
        )
    mostrar_historico_alteracao("os", codigo)


@st.dialog("Documento", width=1100, on_dismiss=fechar_documento_cruz)
def dialogo_documento_cruz() -> None:
    tipo = st.session_state.get("cruz_doc_tipo") or "pedido"
    codigo = str(st.session_state.get("cruz_doc_id") or "").strip()
    if not codigo:
        return
    if tipo == "pedido":
        ficha_pedido(codigo)
        return
    if tipo == "orcamento":
        cab = query(
            """
            SELECT numero, emissao, cliente, status, condicao_pagto, condicao_entrega, valor
            FROM next_orcamento
            WHERE numero = ?
            """,
            (codigo,),
        )
        st.subheader(f"Orçamento {codigo}")
        if cab.empty:
            st.info("Orçamento não encontrado.")
            return
        _botao_imprimir("orcamento", codigo, f"orc_{_chave_numero(codigo)}")
        vinculos = codigos_do_vinculo(pedidos_ligados("codorcamento", codigo))
        with st.container(border=True):
            st.markdown("**Vínculos**")
            mostrar_codigos_vinculados(
                f"orc_{_chave_numero(codigo)}",
                vinculos["pedido"],
                _juntar_codigos([codigo, vinculos["orcamento"]]),
                vinculos["os_next"],
                vinculos["os_oficina"],
                vinculos.get("os_top") or "",
            )
            mostrar_bloco_notas(mapa_notas_orcamento([_chave_numero(codigo)]).get(_chave_numero(codigo), ""))
            mostrar_baixas_pedidos(vinculos["pedido"], f"baixa_orc_{_chave_numero(codigo)}")
        st.caption(
            f"{texto_limpo(cab.iat[0, 2]) or 'Sem cliente'} · {data_br(cab.iat[0, 1]) or 'sem data'} · "
            f"{texto_limpo(cab.iat[0, 3]) or 'sem status'} · {texto_limpo(cab.iat[0, 4]) or 'sem condição'}"
        )
        st.metric("Valor do orçamento", brl(cab.iat[0, 6]))
        garantir_orcamento_item()
        grade_produtos = _grade_produtos_orcamento(codigo)
        st.subheader("Peças")
        if grade_produtos.empty:
            st.info("Este orçamento não tem peças na planilha de produtos.", title="Peças")
        else:
            mostrar_planilha(
                grade_produtos,
                width="stretch",
                hide_index=True,
                height=min(420, max(180, 48 + len(grade_produtos) * 36)),
                column_config={
                    "Código": st.column_config.TextColumn("Código", width="small"),
                    "Descrição do produto": st.column_config.TextColumn("Descrição do produto", width=170),
                    "UN": st.column_config.TextColumn("UN", width="small"),
                    "Qtde.": st.column_config.NumberColumn("Qtde.", format="%.3f", width="small"),
                    "Preço unitário": st.column_config.NumberColumn("Preço unitário", format="R$ %.2f"),
                    "Desc.": st.column_config.NumberColumn("Desc.", format="R$ %.2f", width="small"),
                    "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
                    "Marca": st.column_config.TextColumn("Marca"),
                    "Grupo": st.column_config.TextColumn("Grupo"),
                    "Local": st.column_config.TextColumn("Local", width="small"),
                    "Qtde. atual": st.column_config.NumberColumn("Qtde. atual", format="%.3f"),
                    "Cód. original": st.column_config.TextColumn("Cód. original"),
                    "Cód. fabricante": st.column_config.TextColumn("Cód. fabricante"),
                },
                alt=f"Produtos do orçamento {codigo}",
            )
            st.caption(
                "As peças vêm da planilha de produtos do orçamento. A descrição é a do pedido vinculado quando a peça é a mesma. "
                "O valor da linha é quantidade vezes preço, menos o desconto. O valor do orçamento continua o do relatório."
            )
        notas = query(
            """
            SELECT codigo, data, nota, valor, status
            FROM next_nf_saida
            WHERE orcamento = ?
            ORDER BY data
            """,
            (codigo,),
        )
        pedidos = query(
            """
            SELECT DISTINCT v.codvenda
            FROM next_venda_item v
            JOIN next_nf_saida n ON n.nota = v.nota
            WHERE n.orcamento = ?
              AND TRIM(COALESCE(v.nota, '')) <> ''
            ORDER BY v.codvenda
            """,
            (codigo,),
        )
        eventos = pd.DataFrame(columns=["data", "evento", "detalhe", "valor"])
        for pedido in pedidos["codvenda"].tolist():
            eventos = pd.concat([eventos, _contas_do_numero(str(pedido), True)], ignore_index=True)
        extras = []
        for nota in notas.itertuples(index=False):
            extras.append(
                {
                    "data": nota.data,
                    "evento": "NF-e de saída",
                    "detalhe": f"Nota {nota.nota or nota.codigo} · {nota.status or ''}".strip(),
                    "valor": float(nota.valor or 0),
                }
            )
            eventos = pd.concat([eventos, _contas_do_numero(str(nota.nota or ""), False)], ignore_index=True)
        if extras:
            eventos = pd.concat([pd.DataFrame(extras), eventos], ignore_index=True)
        if not eventos.empty:
            eventos = eventos.drop_duplicates()
        _tabela_eventos(eventos)
        for pedido in pedidos["codvenda"].tolist():
            if st.button(f"Abrir pedido {pedido}", key=f"cruz_ir_ped_{pedido}"):
                ir_documento_cruz("pedido", str(pedido))
        for nota in notas.itertuples(index=False):
            if st.button(f"Abrir nota {nota.nota or nota.codigo}", key=f"cruz_ir_nf_{nota.codigo}"):
                ir_documento_cruz("saida", str(nota.codigo))
        ligados = pedidos_ligados("codorcamento", codigo)
        if any(item["os_next"] or item["os_oficina"] or item.get("os_top") for item in ligados):
            st.caption(f"Pedido e ordem vinculados ao orçamento {codigo}.")
        for item in ligados:
            with st.container(horizontal=True, gap="small"):
                if item["os_next"] and st.button(
                    f"Ver O.S. NeXT {item['os_next']}",
                    key=f"vinc_orc_osnext_{codigo}_{item['pedido']}",
                ):
                    ir_documento_cruz("os", codigo_registrado("next_os", "codigo", item["os_next"]))
                if item["os_oficina"] and st.button(
                    f"Ver O.S. Oficina Integrada {item['os_oficina']}",
                    key=f"vinc_orc_osofi_{codigo}_{item['pedido']}",
                ):
                    abrir_os_oficina(item["os_oficina"])
                    st.rerun()
                if item.get("os_top"):
                    st.link_button(
                        f"Ver O.S. O. TOP {item['os_top']}",
                        URL_OFICINA_TOP,
                        icon=":material/open_in_new:",
                        help="Abre o painel da Oficina Top",
                        key=f"vinc_orc_ostop_{codigo}_{item['pedido']}",
                    )
        return
    if tipo == "saida":
        garantir_nf_fiscal()
        cab = query(
            """
            SELECT codigo, data, cliente, valor, nota, orcamento, status, vendedor, condicao, chave, protocolo
            FROM next_nf_saida
            WHERE codigo = ?
            """,
            (codigo,),
        )
        st.subheader(f"NF-e de saída {codigo}")
        if cab.empty:
            st.info("Nota não encontrada.")
            return
        nota = texto_limpo(cab.iat[0, 4])
        orcamento = texto_limpo(cab.iat[0, 5])
        st.caption(
            f"NF-e {nota or 'sem número'} · {texto_limpo(cab.iat[0, 2]) or 'Sem cliente'} · "
            f"{data_br(cab.iat[0, 1]) or 'sem data'} · {texto_limpo(cab.iat[0, 6]) or 'sem status'} · "
            f"{texto_limpo(cab.iat[0, 7]) or 'sem vendedor'}"
        )
        chave_acesso = texto_limpo(cab.iat[0, 9])
        protocolo = texto_limpo(cab.iat[0, 10])
        st.caption("Chave de acesso " + (chave_acesso or "sem chave no XML"))
        if chave_acesso:
            st.code(chave_acesso, language=None)
        st.caption("Protocolo " + (protocolo or "sem protocolo"))
        st.metric("Valor da nota", brl(cab.iat[0, 3]))
        pecas = query(
            """
            SELECT data, produto, quantidade, preco, marca
            FROM next_venda_item
            WHERE TRIM(COALESCE(nota, '')) <> '' AND nota = ?
            ORDER BY produto
            """,
            (nota,),
        )
        st.subheader("Peças")
        st.caption("Peças dos pedidos que usam o mesmo número desta nota fiscal.")
        _tabela_pecas(pecas)
        pedidos = query(
            """
            SELECT DISTINCT codvenda
            FROM next_venda_item
            WHERE TRIM(COALESCE(nota, '')) <> '' AND nota = ?
            ORDER BY codvenda
            """,
            (nota,),
        )
        eventos = _contas_do_numero(nota, False) if nota else pd.DataFrame(columns=["data", "evento", "detalhe", "valor"])
        for pedido in pedidos["codvenda"].tolist():
            eventos = pd.concat([eventos, _contas_do_numero(str(pedido), True)], ignore_index=True)
        if orcamento:
            eventos = pd.concat(
                [
                    pd.DataFrame(
                        [
                            {
                                "data": cab.iat[0, 1],
                                "evento": "Orçamento da nota",
                                "detalhe": f"Orçamento {orcamento}",
                                "valor": float(cab.iat[0, 3] or 0),
                            }
                        ]
                    ),
                    eventos,
                ],
                ignore_index=True,
            )
        if not eventos.empty:
            eventos = eventos.drop_duplicates()
        _tabela_eventos(eventos)
        if orcamento and st.button(f"Abrir orçamento {orcamento}", key="cruz_nf_orc"):
            ir_documento_cruz("orcamento", orcamento)
        for pedido in pedidos["codvenda"].tolist():
            if st.button(f"Abrir pedido {pedido}", key=f"cruz_nf_ped_{pedido}"):
                ir_documento_cruz("pedido", str(pedido))
        return
    if tipo == "entrada":
        cab = query(
            """
            SELECT MIN(data) AS data, MAX(fornecedor) AS fornecedor, MAX(condicao) AS condicao,
                   COUNT(*) AS itens,
                   SUM(COALESCE(quantidade, 0) * COALESCE(preco, 0)) AS valor
            FROM next_compra_item
            WHERE nota = ?
            """,
            (codigo,),
        )
        oficial = query(
            """
            SELECT data, fornecedor, total, serie, condicao
            FROM next_nf_entrada
            WHERE nota = ?
            ORDER BY data DESC NULLS LAST
            LIMIT 1
            """,
            (codigo,),
        )
        st.subheader(f"NF-e de entrada {codigo}")
        if (cab.empty or int(cab.iat[0, 3] or 0) == 0) and oficial.empty:
            st.info("Nota de entrada não encontrada.")
            return
        fornecedor = texto_limpo(cab.iat[0, 1]) if not cab.empty else ""
        quando = cab.iat[0, 0] if not cab.empty else None
        if not oficial.empty:
            fornecedor = texto_limpo(oficial.iat[0, 1]) or fornecedor
            quando = oficial.iat[0, 0] or quando
        st.caption(f"NF-e {codigo} · {fornecedor or 'Sem fornecedor'} · {data_br(quando) or 'sem data'}")
        valor_nota = oficial.iat[0, 2] if not oficial.empty and oficial.iat[0, 2] is not None else (cab.iat[0, 4] if not cab.empty else 0)
        st.metric("Valor da nota", brl(valor_nota))
        pecas = query(
            """
            SELECT data, produto, quantidade, preco, cfop
            FROM next_compra_item
            WHERE nota = ?
            ORDER BY data, produto
            """,
            (codigo,),
        )
        st.subheader("Peças")
        _tabela_pecas(pecas)
        _tabela_eventos(_contas_do_numero(codigo, False))
        return
    ficha_os(codigo)


def painel_cruzamento(mostrar_menu: bool = True) -> None:
    st.caption(
        "Cada linha é um documento. Abrir mostra as peças, o cliente e os eventos com data. "
        "As baixas feitas neste painel não são alteradas."
    )
    st.session_state.setdefault("cruz_lista", "pedido")
    ativa = st.session_state.cruz_lista
    if ativa not in {chave for chave, _rotulo in DOC_CRUZ}:
        ativa = "pedido"
        st.session_state.cruz_lista = ativa
    if mostrar_menu:
        with st.container(horizontal=True, gap="small"):
            for chave, rotulo in DOC_CRUZ:
                if st.button(rotulo, key=f"cruz_menu_{chave}", type="primary" if chave == ativa else "secondary"):
                    if chave != ativa:
                        st.session_state.cruz_lista = chave
                        st.rerun()
    placeholder, legenda = _legenda_cruz(ativa)
    with st.form("busca_cruzamento_form", border=True):
        st.text_input(
            "Pesquisar documento",
            placeholder=placeholder,
            key="busca_cruzamento",
        )
        if ativa == "os":
            card_numero_exato(
                "Número exato da O.S. NeXT",
                "cruz_num_os",
                "Acha só essa ordem. O campo de pesquisa continua valendo ao mesmo tempo.",
            )
        elif ativa == "pedido":
            card_numero_exato(
                "Número exato do pedido",
                "cruz_num_pedido",
                "Acha só esse pedido. O campo de pesquisa continua valendo ao mesmo tempo.",
            )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_cruzamento") or "").strip()
    numero_exato = ""
    if ativa == "os":
        numero_exato = numero_exato_busca(st.session_state.get("cruz_num_os"))
    elif ativa == "pedido":
        numero_exato = numero_exato_busca(st.session_state.get("cruz_num_pedido"))
    limite = 80
    try:
        if ativa == "pedido":
            garantir_pedido_detalhe()
            where, params = _where_pedido(termo)
            where, params = _e_numero_exato(where, params, "v.codvenda", numero_exato)
            sql_pedidos = f"""
                SELECT v.codvenda AS codigo, MIN(v.data) AS data, MAX(v.cliente) AS pessoa,
                       MAX(v.status) AS situacao, COUNT(*) AS itens,
                       SUM(COALESCE(v.quantidade, 0) * COALESCE(v.preco, 0)) AS valor,
                       MAX(dobs.observacoes) AS observacao
                FROM next_venda_item v
                LEFT JOIN next_pedido_detalhe dobs
                  ON ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(dobs.codvenda, ''), '0')
                {where}
                GROUP BY v.codvenda
            """
            params_lista = list(params)
            if termo or numero_exato:
                where_det, params_det = _where_pedidos_sem_item(termo, numero_exato)
                sql_pedidos = f"""
                    SELECT codigo, data, pessoa, situacao, itens, valor, observacao FROM (
                        {sql_pedidos}
                        UNION ALL
                        SELECT d.codvenda, d.data,
                               COALESCE((SELECT o.cliente FROM next_orcamento o WHERE o.numero = d.codorcamento LIMIT 1), ''),
                               '', 0, d.valor_total, d.observacoes
                        FROM next_pedido_detalhe d
                        WHERE NOT EXISTS (
                            SELECT 1 FROM next_venda_item v
                            WHERE ltrim(COALESCE(v.codvenda, ''), '0') = ltrim(COALESCE(d.codvenda, ''), '0')
                        )
                        {where_det}
                    ) docs
                """
                params_lista.extend(params_det)
            lista = query(
                f"""
                {sql_pedidos}
                ORDER BY data DESC NULLS LAST, codigo DESC
                LIMIT {limite}
                """,
                tuple(params_lista),
            )
            pessoa = "Cliente"
        elif ativa == "orcamento":
            garantir_orcamento_item()
            garantir_pedido_detalhe()
            where, params = _where_orcamento(termo)
            lista = query(
                f"""
                SELECT o.numero AS codigo, o.emissao AS data, o.cliente AS pessoa, o.status AS situacao,
                       (SELECT COUNT(*) FROM next_orcamento_item i WHERE i.codorcamento = o.numero) AS itens,
                       o.valor AS valor,
                       (SELECT d.observacoes
                        FROM next_pedido_detalhe d
                        WHERE {_liga_obs_orcamento()}
                        ORDER BY CASE WHEN TRIM(COALESCE(d.observacoes, '')) <> '' THEN 0 ELSE 1 END, d.codvenda
                        LIMIT 1) AS observacao
                FROM next_orcamento o
                {where}
                ORDER BY o.emissao DESC NULLS LAST, o.numero DESC
                LIMIT {limite}
                """,
                tuple(params),
            )
            pessoa = "Cliente"
        elif ativa == "saida":
            garantir_nf_fiscal()
            where, params = _where_doc(termo, "n.codigo", ["n.cliente", "n.nota", "n.orcamento", "n.chave", "n.protocolo"])
            lista = query(
                f"""
                SELECT n.codigo AS codigo, n.data AS data, n.cliente AS pessoa, n.status AS situacao,
                       n.nota AS nota_doc,
                       (SELECT COUNT(*) FROM next_venda_item v
                        WHERE TRIM(COALESCE(n.nota, '')) <> '' AND v.nota = n.nota) AS itens,
                       n.valor AS valor, n.protocolo, n.chave
                FROM next_nf_saida n
                {where}
                ORDER BY n.data DESC NULLS LAST, n.codigo DESC
                LIMIT {limite}
                """,
                tuple(params),
            )
            pessoa = "Cliente"
        elif ativa == "entrada":
            where, params = _where_doc(termo, "i.nota", ["i.fornecedor", "i.produto"])
            lista = query(
                f"""
                SELECT i.nota AS codigo, MIN(i.data) AS data, MAX(i.fornecedor) AS pessoa,
                       'Entrada' AS situacao, COUNT(*) AS itens,
                       SUM(COALESCE(i.quantidade, 0) * COALESCE(i.preco, 0)) AS valor
                FROM next_compra_item i
                WHERE i.nota IS NOT NULL AND TRIM(i.nota) <> ''
                {("AND (" + where.removeprefix(" WHERE ") + ")") if where else ""}
                GROUP BY i.nota
                ORDER BY MIN(i.data) DESC NULLS LAST, i.nota DESC
                LIMIT {limite}
                """,
                tuple(params),
            )
            pessoa = "Fornecedor"
        else:
            garantir_os_detalhe()
            garantir_pedido_detalhe()
            where, params = _where_os(termo)
            where, params = _e_numero_exato(where, params, "o.codigo", numero_exato)
            lista = query(
                f"""
                SELECT o.codigo AS codigo, o.emissao AS data, o.cliente AS pessoa, o.status AS situacao,
                       CASE WHEN COALESCE(o.total_produtos, 0) > 0 THEN 1 ELSE 0 END AS itens,
                       o.total AS valor, o.observacoes AS observacao
                FROM next_os o
                {where}
                ORDER BY o.emissao DESC NULLS LAST, o.codigo DESC
                LIMIT {limite}
                """,
                tuple(params),
            )
            pessoa = "Cliente"
    except Exception:
        st.info("Os documentos do cruzamento ainda não estão disponíveis. Atualize a aba daqui a pouco.")
        return
    if lista.empty and ativa == "pedido" and (numero_exato or termo.isdigit()):
        st.info(f"Não há pedido {numero_exato or str(int(termo))} na carga de vendas do NeXT.")
        return
    st.caption(legenda)
    _grade_documentos(lista, pessoa)
    _executar_impressao_cruz()
    if mostrar_dialogo_baixa():
        pass
    elif st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()


_RE_PEDIDO_TEXTO = re.compile(r"(?i)(?<![a-z0-9])pedido\s*(\d+)")
_RE_OS_TEXTO = re.compile(r"(?i)(?<![a-z0-9])o\.?\s*s\.?\s*#?\s*(\d+)")
_RE_ORCAMENTO_TEXTO = re.compile(r"(?i)(?<![a-z0-9])orcamento\s*(\d+)")
_RE_NF_TEXTO = re.compile(r"(?i)(?:nro\.?|nf)\s*(\d{4,})")


def _numeros_no_texto(texto: str, padrao: re.Pattern) -> list[str]:
    vistos = []
    for achado in padrao.finditer(sem_acento(texto or "")):
        numero = str(int(achado.group(1)))
        if numero not in vistos:
            vistos.append(numero)
    return vistos


def _codigo_caixa(valor: str) -> str:
    texto = (valor or "").strip()
    if texto.endswith(".0") and texto[:-2].replace("-", "").isdigit():
        texto = texto[:-2]
    if texto.isdigit():
        return str(int(texto))
    return texto


def sincronizar_caixa() -> None:
    if st.session_state.get("caixa_ok"):
        return
    arquivo = PASTA_PLANILHAS_NEXT / "livro caixa débito x crédito.xlsx"
    marca = ""
    try:
        if arquivo.is_file():
            estado = arquivo.stat()
            marca = f"{estado.st_mtime_ns}:{estado.st_size}"
    except OSError:
        marca = ""
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_caixa (
                    codigo text PRIMARY KEY,
                    data date,
                    cheque text,
                    historico text,
                    documento text,
                    valor double precision,
                    plano text,
                    tipo text NOT NULL
                )
                """
            )
        )
        conn.execute(text("CREATE INDEX IF NOT EXISTS next_caixa_tipo_data ON next_caixa (tipo, data DESC)"))
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_carga (
                    nome text PRIMARY KEY,
                    marca text NOT NULL,
                    quando timestamptz NOT NULL DEFAULT now()
                )
                """
            )
        )
        gravada = conn.execute(text("SELECT marca FROM next_carga WHERE nome = 'livro_caixa'")).scalar()
        if not marca or gravada == marca:
            st.session_state.caixa_ok = True
            st.session_state.caixa_erro = not marca and not gravada
            return
    try:
        linhas = ler_primeira_aba(arquivo.read_bytes())
    except OSError:
        st.session_state.caixa_erro = True
        st.session_state.caixa_ok = True
        return
    registros: list[dict] = []
    vistos: set[str] = set()
    for indice, linha in enumerate(linhas[1:], start=2):
        def celula(posicao: int, linha=linha) -> str:
            return (linha[posicao] if posicao < len(linha) else "").strip()

        codigo = _codigo_caixa(celula(0))
        historico = celula(3)
        if not codigo or historico.casefold() in {"total do dia", "saldo inicial"}:
            continue
        debito = _numero_planilha(celula(5))
        credito = _numero_planilha(celula(6))
        if abs(debito) >= 0.005:
            tipo, valor = "despesa", abs(debito)
        elif abs(credito) >= 0.005:
            tipo, valor = "receita", abs(credito)
        else:
            continue
        if codigo in vistos:
            codigo = f"{codigo}-{indice}"
        vistos.add(codigo)
        quando = _data_planilha(celula(1))
        registros.append(
            {
                "codigo": codigo,
                "data": quando.isoformat() if quando else None,
                "cheque": celula(2),
                "historico": historico,
                "documento": _codigo_caixa(celula(4)),
                "valor": valor,
                "plano": celula(8),
                "tipo": tipo,
            }
        )
    if not registros:
        st.session_state.caixa_erro = True
        st.session_state.caixa_ok = True
        return
    with engine().begin() as conn:
        conn.execute(text("DELETE FROM next_caixa"))
        comando = text(
            """
            INSERT INTO next_caixa (codigo, data, cheque, historico, documento, valor, plano, tipo)
            VALUES (:codigo, :data, :cheque, :historico, :documento, :valor, :plano, :tipo)
            """
        )
        for inicio in range(0, len(registros), 400):
            conn.execute(comando, registros[inicio : inicio + 400])
        conn.execute(
            text(
                """
                INSERT INTO next_carga (nome, marca)
                VALUES ('livro_caixa', :marca)
                ON CONFLICT (nome) DO UPDATE
                SET marca = EXCLUDED.marca, quando = now()
                """
            ),
            {"marca": marca},
        )
    st.cache_data.clear()
    st.session_state.caixa_ok = True
    st.session_state.caixa_erro = False


def fechar_caixa() -> None:
    st.session_state.nx_caixa_id = None
    if st.session_state.get("nx_caixa_conta"):
        st.session_state.nx_caixa_conta = False
        st.session_state.next_baixa_id = None
        st.session_state.next_baixa_reabrir = False
        st.session_state.next_baixa_ver = False


def click_abrir_caixa() -> None:
    click = st.session_state.get("nx_click_caixa")
    ids = list(st.session_state.get("nx_ids_caixa") or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int) and 0 <= indice < len(ids):
        st.session_state.nx_caixa_id = ids[indice]


def _mapa_existentes(sql: str, numeros: list[str]) -> dict[str, str]:
    if not numeros:
        return {}
    marcas = ", ".join("?" for _ in numeros)
    try:
        frame = query(sql.format(marcas=marcas), tuple(numeros))
    except Exception:
        return {}
    mapa = {}
    for linha in frame.itertuples(index=False):
        chave = _chave_numero(linha[0])
        if chave and chave not in mapa:
            mapa[chave] = texto_limpo(linha[1]) or chave
    return mapa


def _consultar_vinculos_caixa(historico: str) -> dict[str, list[str]]:
    texto = historico or ""
    pedidos_citados = _numeros_no_texto(texto, _RE_PEDIDO_TEXTO)
    os_citadas = _numeros_no_texto(texto, _RE_OS_TEXTO)
    orcamentos_citados = _numeros_no_texto(texto, _RE_ORCAMENTO_TEXTO)
    pedidos = _mapa_existentes(
        """
        SELECT numero, codigo FROM (
            SELECT ltrim(trim(codvenda), '0') AS numero, MAX(codvenda) AS codigo
            FROM next_venda_item
            WHERE ltrim(trim(COALESCE(codvenda, '')), '0') IN ({marcas})
            GROUP BY 1
            UNION
            SELECT ltrim(trim(codvenda), '0'), MAX(codvenda)
            FROM next_pedido_detalhe
            WHERE ltrim(trim(COALESCE(codvenda, '')), '0') IN ({marcas})
            GROUP BY 1
        ) docs
        """,
        pedidos_citados + pedidos_citados,
    ) if pedidos_citados else {}
    oficinas = _mapa_existentes(
        """
        SELECT id_os::text, id_os::text
        FROM oficina_os
        WHERE id_os::text IN ({marcas})
        GROUP BY id_os
        """,
        os_citadas,
    ) if os_citadas else {}
    ordens = _mapa_existentes(
        """
        SELECT ltrim(trim(codigo), '0'), MAX(codigo)
        FROM next_os
        WHERE ltrim(trim(COALESCE(codigo, '')), '0') IN ({marcas})
        GROUP BY 1
        """,
        os_citadas,
    ) if os_citadas else {}
    orcamentos = _mapa_existentes(
        """
        SELECT ltrim(trim(numero), '0'), MAX(numero)
        FROM next_orcamento
        WHERE ltrim(trim(COALESCE(numero, '')), '0') IN ({marcas})
        GROUP BY 1
        """,
        orcamentos_citados,
    ) if orcamentos_citados else {}
    for numero in orcamentos:
        for ligado in pedidos_ligados("codorcamento", numero):
            pedido = _chave_numero(ligado.get("pedido"))
            if pedido:
                pedidos.setdefault(pedido, pedido)
            oficina = _chave_numero(ligado.get("os_oficina"))
            if oficina:
                oficinas.setdefault(oficina, oficina)
            os_next = _chave_numero(ligado.get("os_next"))
            if os_next:
                ordens.setdefault(os_next, os_next)
    for placa in placas_no_texto(texto):
        marca = like(_compacto_busca(placa))
        try:
            achadas = query(
                f"""
                SELECT id_os::text
                FROM oficina_os
                WHERE {comparar_compacto("placa")}
                   OR {comparar_compacto("placa_veiculo")}
                GROUP BY id_os
                ORDER BY MAX(data_entrada) DESC NULLS LAST
                LIMIT 6
                """,
                (marca, marca),
            )
        except Exception:
            achadas = pd.DataFrame()
        for linha in achadas.itertuples(index=False):
            numero = _chave_numero(linha[0])
            if numero:
                oficinas.setdefault(numero, numero)
        try:
            achadas = query(
                f"""
                SELECT codigo
                FROM next_os
                WHERE {comparar_compacto("veiculo")}
                ORDER BY emissao DESC NULLS LAST
                LIMIT 6
                """,
                (marca,),
            )
        except Exception:
            achadas = pd.DataFrame()
        for linha in achadas.itertuples(index=False):
            numero = _chave_numero(linha[0])
            if numero:
                ordens.setdefault(numero, texto_limpo(linha[0]) or numero)
        try:
            garantir_pedido_detalhe()
            achadas = query(
                f"""
                SELECT ltrim(trim(codvenda), '0')
                FROM next_pedido_detalhe
                WHERE {comparar_compacto("observacoes")}
                ORDER BY data DESC NULLS LAST
                LIMIT 6
                """,
                (marca,),
            )
        except Exception:
            achadas = pd.DataFrame()
        for linha in achadas.itertuples(index=False):
            numero = _chave_numero(linha[0])
            if numero:
                pedidos.setdefault(numero, numero)
    return {
        "pedido": list(pedidos.values()),
        "os_oficina": list(oficinas.values()),
        "os_next": list(ordens.values()),
        "orcamento": list(orcamentos.values()),
    }


def _notas_no_historico(texto: str) -> list[str]:
    vistos = []
    for achado in _RE_NF_TEXTO.finditer(sem_acento(texto or "")):
        numero = str(int(achado.group(1)))
        if numero not in vistos:
            vistos.append(numero)
    return vistos


def _contas_do_caixa(historico: str) -> list[dict]:
    """Contas a pagar ou a receber citadas neste histórico. Só o card Caixa usa isto."""
    pedidos = _numeros_no_texto(historico, _RE_PEDIDO_TEXTO)
    notas = _notas_no_historico(historico)
    if not pedidos and not notas:
        return []
    partes: list[str] = []
    params: list = []
    if pedidos:
        marcas = ", ".join("?" for _ in pedidos)
        partes.append(f"{_PEDIDO_NO_HISTORICO} IN ({marcas})")
        params.extend(pedidos)
    if notas:
        marcas = ", ".join("?" for _ in notas)
        partes.append(
            "ltrim(substring(COALESCE(duplicata, '') from '^([0-9]+)'), '0') IN (" + marcas + ")"
        )
        params.extend(notas)
        for nota in notas:
            partes.append("COALESCE(historico, '') ~ ?")
            params.append(rf"(^|[^0-9]){nota}([^0-9]|$)")
    try:
        frame = query(
            f"""
            SELECT id, tipo, codigo, nome, COALESCE(valor_liquido, 0) AS valor, quitado
            FROM next_lancamento
            WHERE {" OR ".join(partes)}
            ORDER BY vencimento DESC NULLS LAST, id DESC
            LIMIT 12
            """,
            tuple(params),
        )
    except Exception:
        return []
    contas = []
    for linha in frame.itertuples(index=False):
        contas.append(
            {
                "id": int(linha.id),
                "tipo": texto_limpo(linha.tipo),
                "codigo": texto_limpo(linha.codigo) or str(int(linha.id)),
                "nome": texto_limpo(linha.nome),
                "valor": float(linha.valor or 0),
                "quitado": str(linha.quitado or "").strip().casefold() == "sim",
            }
        )
    return contas


def _abrir_conta_caixa(conta_id: int, quitado: bool) -> None:
    st.session_state.nx_caixa_conta = True
    abrir_baixa_next(conta_id, False, quitado)


def _mostrar_vinculos_caixa(historico: str, chave: str) -> None:
    vinculos = _consultar_vinculos_caixa(historico)
    contas = _contas_do_caixa(historico)
    if not any(vinculos.values()) and not contas:
        return
    with st.container(border=True):
        st.markdown("**Vínculos**")
        st.caption("Pedido, ordem de serviço ou conta citados neste histórico.")
        if any(vinculos.values()):
            mostrar_codigos_vinculados(
                chave,
                ", ".join(vinculos["pedido"]),
                ", ".join(vinculos["orcamento"]),
                ", ".join(vinculos["os_next"]),
                ", ".join(vinculos["os_oficina"]),
            )
            textos_nota = []
            for origem, mapa in (
                (vinculos["pedido"], mapa_notas_pedido(vinculos["pedido"])),
                (vinculos["orcamento"], mapa_notas_orcamento(vinculos["orcamento"])),
                (vinculos["os_next"], mapa_notas_os_next(vinculos["os_next"])),
                (vinculos["os_oficina"], mapa_notas_os_oficina(vinculos["os_oficina"])),
            ):
                for numero in origem:
                    texto = mapa.get(_chave_numero(numero), "")
                    if texto and texto not in textos_nota:
                        textos_nota.append(texto)
            mostrar_bloco_notas(" · ".join(textos_nota))
        if contas:
            st.markdown("**Contas**")
            with st.container(horizontal=True, gap="small"):
                for conta in contas:
                    rotulo = "Receber" if conta["tipo"] == "receber" else "Pagar"
                    st.button(
                        f"{rotulo} {conta['codigo']}",
                        key=f"{chave}_conta_{conta['id']}",
                        help=f"{conta['nome'] or rotulo} · {brl(conta['valor'])}",
                        on_click=_abrir_conta_caixa,
                        args=(conta["id"], conta["quitado"]),
                    )


def fechar_documento_caixa() -> None:
    st.session_state.nx_caixa_id = None


@st.dialog("Documento do caixa", width="large", on_dismiss=fechar_documento_caixa)
def dialogo_caixa() -> None:
    codigo = str(st.session_state.get("nx_caixa_id") or "").strip()
    if not codigo:
        return
    frame = query(
        """
        SELECT data, cheque, historico, documento, valor, plano, tipo
        FROM next_caixa
        WHERE codigo = ?
        """,
        (codigo,),
    )
    if frame.empty:
        st.info("Documento não encontrado.")
        return
    linha = frame.iloc[0]
    tipo = "Despesa" if texto_limpo(linha.tipo) == "despesa" else "Receita"
    st.subheader(f"{tipo} {codigo}")
    st.metric("Valor", brl(linha.valor))
    c1, c2, c3 = st.columns(3)
    c1.text(f"Data: {data_br(linha.data) or '—'}")
    c2.text(f"Documento: {texto_limpo(linha.documento) or '—'}")
    c3.text(f"Cheque: {texto_limpo(linha.cheque) or '—'}")
    st.text(f"Plano de contas: {texto_limpo(linha.plano) or '—'}")
    st.markdown("**Histórico**")
    st.text_area(
        "Histórico",
        value=texto_limpo(linha.historico) or "Sem histórico.",
        height=140,
        disabled=True,
        label_visibility="collapsed",
        key=f"hist_caixa_{codigo}",
    )
    _mostrar_vinculos_caixa(texto_limpo(linha.historico), f"caixa_{codigo}")


def _totais_caixa() -> dict[str, tuple[int, float]]:
    try:
        frame = query(
            """
            SELECT tipo, COUNT(*) AS quantidade, COALESCE(SUM(valor), 0) AS total
            FROM next_caixa
            GROUP BY tipo
            """
        )
    except Exception:
        return {}
    totais = {}
    for linha in frame.itertuples(index=False):
        totais[texto_limpo(linha.tipo)] = (int(linha.quantidade or 0), float(linha.total or 0))
    return totais


def tela_caixa(tipo: str) -> None:
    if tipo not in {"despesa", "receita"}:
        tipo = "despesa"
    titulo = "Despesa" if tipo == "despesa" else "Receita"
    st.subheader(titulo)
    if not st.session_state.get("caixa_ok"):
        with st.spinner("Carregando o livro caixa..."):
            sincronizar_caixa()
    if st.session_state.get("caixa_erro"):
        st.caption("A planilha do livro caixa está aberta em outro programa ou ainda não foi lida. Feche o arquivo e tente de novo.")
        if st.button("Tentar de novo", key=f"retry_caixa_{tipo}"):
            st.session_state.caixa_ok = False
            st.session_state.caixa_erro = False
            st.rerun()
    with st.form(f"busca_caixa_{tipo}", border=True):
        st.markdown("**Pesquisar documentos**")
        busca, inicio_col, fim_col = st.columns([2, 1, 1], vertical_alignment="bottom")
        busca.text_input(
            "Pesquisar documentos",
            placeholder="Histórico, nota fiscal ou plano de contas",
            key=f"busca_caixa_{tipo}",
            label_visibility="collapsed",
        )
        inicio_col.date_input("De", value=None, key=f"caixa_de_{tipo}", format="DD/MM/YYYY")
        fim_col.date_input("Até", value=None, key=f"caixa_ate_{tipo}", format="DD/MM/YYYY")
        st.form_submit_button("Buscar", type="primary")
    texto = str(st.session_state.get(f"busca_caixa_{tipo}") or "")
    inicio = st.session_state.get(f"caixa_de_{tipo}")
    fim = st.session_state.get(f"caixa_ate_{tipo}")
    clausula, params_busca = _clausula_em_texto(
        "concat_ws(' ', COALESCE(historico, ''), COALESCE(documento, ''), COALESCE(plano, ''))",
        texto,
    )
    where = f"tipo = '{tipo}'"
    params: list = []
    if clausula:
        where += " AND " + clausula
        params.extend(params_busca)
    where += date_clause("data", inicio, fim, params)
    geral = _totais_caixa()
    qtd_receita, valor_receita = geral.get("receita", (0, 0.0))
    qtd_despesa, valor_despesa = geral.get("despesa", (0, 0.0))
    with st.container(border=True):
        coluna_receita, coluna_despesa = st.columns(2)
        with coluna_receita:
            st.metric("Total da receita", brl(valor_receita))
            st.caption(f"{inteiro(qtd_receita)} documentos")
        with coluna_despesa:
            st.metric("Total da despesa", brl(valor_despesa))
            st.caption(f"{inteiro(qtd_despesa)} documentos")
    try:
        filtrado = query(
            f"SELECT COUNT(*) AS quantidade, COALESCE(SUM(valor), 0) AS total FROM next_caixa WHERE {where}",
            tuple(params),
        )
    except Exception:
        filtrado = pd.DataFrame()
    quantidade = int(filtrado.iat[0, 0] or 0) if not filtrado.empty else 0
    total_filtro = float(filtrado.iat[0, 1] or 0) if not filtrado.empty else 0.0
    if texto.strip() or inicio is not None or fim is not None:
        st.caption(f"Nesta pesquisa de {titulo.lower()}: {brl(total_filtro)} em {inteiro(quantidade)} documentos")
    try:
        frame = query(
            f"""
            SELECT codigo, data, documento, historico, plano, valor
            FROM next_caixa
            WHERE {where}
            ORDER BY data DESC NULLS LAST, codigo DESC
            LIMIT 200
            """,
            tuple(params),
        )
    except Exception:
        frame = pd.DataFrame()
    if frame.empty:
        st.info("Nenhum documento encontrado com esses filtros.")
    else:
        if quantidade > len(frame):
            st.caption(f"Mostrando os {inteiro(len(frame))} mais recentes.")
        st.session_state.nx_ids_caixa = frame["codigo"].map(lambda valor: texto_limpo(valor)).tolist()
        visivel = pd.DataFrame(
            {
                "Abrir": ["Abrir"] * len(frame),
                "Data": frame["data"].map(data_br),
                "Documento": frame["documento"].map(lambda valor: texto_limpo(valor) or "—"),
                "Notas": [
                    " · ".join(f"NF-e {numero}" for numero in _numeros_nota_historico(texto_limpo(valor))) or "—"
                    for valor in frame["historico"].tolist()
                ],
                "Histórico": frame["historico"].map(
                    lambda valor: (texto := texto_limpo(valor) or "—")[:180] + ("…" if len(texto_limpo(valor)) > 180 else "")
                ),
                "Plano de contas": frame["plano"].map(lambda valor: texto_limpo(valor) or "—"),
                "Valor": frame["valor"],
            }
        )
        mostrar_planilha(
            visivel,
            width="stretch",
            hide_index=True,
            height=560,
            column_config={
                "Abrir": st.column_config.ButtonColumn(
                    "Abrir",
                    type="primary",
                    width="small",
                    on_click=click_abrir_caixa,
                    key="nx_click_caixa",
                ),
                "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
            },
            alt=f"Livro caixa {titulo.lower()}",
        )
    if (
        st.session_state.get("nx_caixa_id")
        and st.session_state.get("nx_caixa_conta")
        and st.session_state.get("next_baixa_id")
    ):
        dialogo_baixa_next()
    elif st.session_state.get("nx_caixa_id") and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()
    elif st.session_state.get("nx_caixa_id"):
        dialogo_caixa()


def _chave_menu(nome: str) -> str:
    return "menu_nx_" + "".join(caractere if caractere.isalnum() else "_" for caractere in sem_acento(nome))


def menus_next(administrador: bool) -> list[tuple[str, list[tuple[str, str]]]]:
    menus = [
        (
            "Cadastros",
            [
                ("clientes_cad", "Clientes"),
                ("fornecedores", "Fornecedores"),
                ("produtos", "Produtos"),
                ("servicos", "Serviços"),
            ],
        ),
        (
            "Estoque/Suprimentos",
            [
                ("estoque", "Posição de estoque"),
                ("reposicao", "Produtos para reposição"),
            ],
        ),
        (
            "Ordem de Serviço",
            [
                ("os", "Ordens de serviço"),
                ("os_abertas", "Ordens em aberto"),
                ("os", "Impressão de ordens de serviço"),
            ],
        ),
        (
            "Vendas/Faturamento",
            [
                ("orcamento", "Orçamento"),
                ("orcamento", "Consulta Orçamentos / Relatórios"),
                ("orcamento", "Impressão de orçamentos"),
                ("pedido", "Pedido de venda"),
                ("pedido", "Consulta Pedidos / Relatórios"),
                ("pedido", "Impressão de pedidos"),
                ("receber", "Faturamento (Contas a receber)"),
                ("vendas_cliente", "Vendas por cliente"),
                ("vendas_qtde", "Vendas por cliente (qtde)"),
                ("vendas_valor", "Vendas por cliente ($)"),
                ("vendas_produto", "Produtos vendidos por cliente"),
                ("vendidos_produto", "Produtos vendidos por produto"),
                ("ranking_qtd", "Ranking de produtos (qtde)"),
                ("ranking_valor", "Ranking de produtos ($)"),
                ("pedido", "Pedidos de venda"),
            ],
        ),
        (
            "Notas Fiscais",
            [
                ("saida", "Notas de saída"),
                ("entrada", "Notas de entrada"),
            ],
        ),
        (
            "Caixa",
            [
                ("caixa_despesa", "Despesa"),
                ("caixa_receita", "Receita"),
            ],
        ),
        (
            "Financeiro",
            [
                ("visao", "Posição de caixa"),
                ("receber", "Contas a receber"),
                ("pagar", "Contas a pagar"),
            ],
        ),
        (
            "Cobrança",
            [
                ("cobranca", "Contas vencidas"),
            ],
        ),
        (
            "Relatórios",
            [
                ("clientes_cad", "Clientes"),
                ("fornecedores", "Fornecedores"),
                ("produtos", "Produtos"),
                ("entrada", "Compras"),
                ("estoque", "Estoque"),
                ("receber", "Contas a receber"),
                ("pagar", "Contas a pagar"),
                ("os", "Ordem de serviço"),
                ("orcamento", "Orçamentos"),
                ("vendas_cliente", "Vendas por cliente"),
                ("vendas_produto", "Produtos vendidos por cliente"),
                ("vendidos_produto", "Produtos vendidos por produto"),
                ("ranking_qtd", "Ranking de produtos (qtde)"),
                ("ranking_valor", "Ranking de produtos ($)"),
                ("visao", "Gráficos"),
            ],
        ),
    ]
    if administrador:
        menus.append(
            (
                "Administrar",
                [
                    ("usuarios", "Usuários"),
                    ("log", "Log"),
                ],
            )
        )
    menus.append(("Utilitários", [("origem", "Origem da importação")]))
    return menus


def preparar_tela_next(codigo: str) -> None:
    if codigo in {"receber", "cobranca"}:
        st.session_state.next_fin_lista = "receber"
        st.session_state.nx_visualizar = "Contas a receber"
    elif codigo == "pagar":
        st.session_state.next_fin_lista = "pagar"
        st.session_state.nx_visualizar = "Contas a pagar"
    elif codigo in {chave for chave, _rotulo in DOC_CRUZ}:
        st.session_state.cruz_lista = codigo


def menu_next(usuario: dict) -> None:
    st.session_state.setdefault("tela_next", "visao")
    st.session_state.setdefault("menu_next_aberto", "Início")
    st.session_state.setdefault("tela_next_rotulo", "Início")
    st.html(
        """
        <style>
        .st-key-menu_next {
          position: sticky;
          top: 0.35rem;
          z-index: 999;
          background: #f3f6f4;
          border: 1px solid #c5d7ce;
          border-radius: 10px;
          padding: 0.2rem 0.45rem 0.35rem;
        }
        </style>
        """
    )
    with st.container(key="menu_next", horizontal=True, gap="small", vertical_alignment="center"):
        inicio_ativo = st.session_state.tela_next == "visao" and st.session_state.menu_next_aberto == "Início"
        if st.button("Início", key="menu_nx_inicio", type="primary" if inicio_ativo else "tertiary"):
            if st.session_state.tela_next != "visao" or st.session_state.menu_next_aberto != "Início":
                fechar_produto()
                fechar_caixa()
                st.session_state.tela_next = "visao"
                st.session_state.menu_next_aberto = "Início"
                st.session_state.tela_next_rotulo = "Início"
                st.rerun()
        produtos_ativo = (
            st.session_state.tela_next == "produtos" and st.session_state.menu_next_aberto == "Produtos"
        )
        if st.button("Produtos", key="menu_nx_produtos", type="primary" if produtos_ativo else "tertiary"):
            if not produtos_ativo:
                fechar_caixa()
                st.session_state.tela_next = "produtos"
                st.session_state.menu_next_aberto = "Produtos"
                st.session_state.tela_next_rotulo = "Produtos"
                st.rerun()
        for nome, itens in menus_next(bool(usuario.get("administrador"))):
            escolhido = st.menu_button(
                nome,
                [rotulo for _codigo, rotulo in itens],
                key=_chave_menu(nome),
                type="primary" if st.session_state.menu_next_aberto == nome else "tertiary",
            )
            if escolhido:
                codigo = next(codigo for codigo, rotulo in itens if rotulo == escolhido)
                if codigo != "produtos":
                    fechar_produto()
                if not str(codigo).startswith("caixa_"):
                    fechar_caixa()
                st.session_state.tela_next = codigo
                st.session_state.menu_next_aberto = nome
                st.session_state.tela_next_rotulo = f"{nome} · {escolhido}"
                preparar_tela_next(codigo)
                st.rerun()
        if st.button("Sair", key="menu_nx_sair", type="tertiary"):
            encerrar_sessao()
    st.caption(st.session_state.tela_next_rotulo)


def grade_next(frame: pd.DataFrame, alt: str, moedas: set[str] | None = None) -> None:
    if frame.empty:
        st.info("Nenhum registro encontrado.")
        return
    config = {
        coluna: st.column_config.NumberColumn(coluna, format="R$ %.2f")
        for coluna in (moedas or set())
        if coluna in frame.columns
    }
    st.caption(f"{inteiro(len(frame))} registros.")
    chave = re.sub(r"[^a-z0-9]+", "_", alt.casefold()).strip("_")
    pagina = pagina_tabela(frame, f"next_{chave}")
    mostrar_planilha(pagina, width="stretch", hide_index=True, height=560, column_config=config, alt=alt)


def _filtrar_grade(frame: pd.DataFrame, termo: str) -> pd.DataFrame:
    if frame.empty or not termo.strip():
        return frame
    mascara = pd.Series(False, index=frame.index)
    for coluna in frame.columns:
        mascara = mascara | contem_termo(frame[coluna].astype(str), termo)
    return frame.loc[mascara]


def tela_pessoas(papel: str) -> None:
    titulo = "Clientes" if papel == "cliente" else "Fornecedores"
    st.subheader(titulo)
    with st.form(f"busca_cad_{papel}", border=True):
        st.text_input(
            f"Pesquisar {titulo.lower()}",
            placeholder="Nome, código, documento ou cidade",
            key=f"busca_cad_{papel}",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get(f"busca_cad_{papel}") or "")
    params: list = [papel]
    filtro = ""
    if termo.strip():
        campos = ["codigo", "nome", "fantasia", "documento", "cidade"]
        filtro = " AND (" + " OR ".join(comparar_busca(campo) for campo in campos) + ")"
        params.extend([like(termo)] * len(campos))
    frame = query(
        f"""
        SELECT codigo, nome, fantasia, documento, telefone, email, cidade, uf
        FROM next_cadastro
        WHERE papel = ?
        {filtro}
        ORDER BY nome
        LIMIT 1000
        """,
        tuple(params),
    )
    st.session_state.nx_pessoa_papel = papel
    frame = frame.rename(
        columns={
            "codigo": "Código",
            "nome": "Nome",
            "fantasia": "Fantasia",
            "documento": "Documento",
            "telefone": "Telefone",
            "email": "E-mail",
            "cidade": "Cidade",
            "uf": "UF",
        }
    )
    frame.insert(0, "Abrir", "Abrir")
    pagina = pagina_tabela(frame, f"cadastro_{papel}")
    st.session_state[f"nx_nomes_pessoa_{papel}"] = (
        pagina["Nome"].map(lambda valor: texto_limpo(valor)).tolist()
    )
    mostrar_planilha(
        pagina,
        width="stretch",
        hide_index=True,
        height=560,
        column_config={
            "Abrir": st.column_config.ButtonColumn(
                "Abrir",
                type="primary",
                width="small",
                on_click=click_abrir_pessoa,
                key=f"nx_click_pessoa_{papel}",
            )
        },
        alt=titulo,
    )
    if (
        st.session_state.get("nx_pessoa_papel_aberta") == papel
        and st.session_state.get("nx_pessoa_aberta")
    ):
        painel_do_cliente(st.session_state.nx_pessoa_aberta, "cad", papel)


_CAMPOS_BUSCA_PRODUTO = (
    "codigo",
    "descricao",
    "cod_original",
    "cod_fabricante",
    "grupo",
    "subgrupo",
    "unidade",
    "marca",
    "ncm",
    "local_estoque",
)


def _estrutura_produto() -> str:
    partes = ", ".join(f"COALESCE(CAST(p.{campo} AS TEXT), '')" for campo in _CAMPOS_BUSCA_PRODUTO)
    return f"concat_ws(' ', {partes}, COALESCE(a.aplicacao, ''), COALESCE(c.cest, ''))"


_LIGA_APLICACAO_PRODUTO = """
LEFT JOIN next_produto_aplicacao a
  ON a.codigo = COALESCE(NULLIF(ltrim(trim(p.codigo), '0'), ''), trim(p.codigo))
LEFT JOIN next_produto_cest c
  ON c.codigo = COALESCE(NULLIF(ltrim(trim(p.codigo), '0'), ''), trim(p.codigo))
"""


def _codigo_aplicacao(valor: str) -> str:
    texto = (valor or "").strip()
    if not texto or texto.casefold() == "codproduto":
        return ""
    if texto.endswith(".0") and texto[:-2].isdigit():
        texto = texto[:-2]
    if texto.isdigit():
        return texto.lstrip("0") or "0"
    return texto


def sincronizar_aplicacao_produto() -> None:
    if st.session_state.get("aplicacao_produto_ok"):
        return
    arquivo = PASTA_PLANILHAS_NEXT / "produtos - aplicação detalhada.xlsx"
    marca = ""
    if arquivo.is_file():
        estado = arquivo.stat()
        marca = f"{estado.st_mtime_ns}:{estado.st_size}"
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_produto_aplicacao (
                    codigo text PRIMARY KEY,
                    aplicacao text NOT NULL
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_carga (
                    nome text PRIMARY KEY,
                    marca text NOT NULL,
                    quando timestamptz NOT NULL DEFAULT now()
                )
                """
            )
        )
        gravada = conn.execute(
            text("SELECT marca FROM next_carga WHERE nome = 'aplicacao_produto'")
        ).scalar()
        if gravada == marca or not marca:
            st.session_state.aplicacao_produto_ok = True
            st.session_state.aplicacao_produto_erro = False
            return
    try:
        linhas = ler_primeira_aba(arquivo.read_bytes())
    except OSError:
        st.session_state.aplicacao_produto_erro = True
        st.session_state.aplicacao_produto_ok = True
        return
    registros: list[dict] = []
    vistos: set[str] = set()
    for linha in linhas[1:]:
        if not linha:
            continue
        codigo = _codigo_aplicacao(linha[0] if linha else "")
        texto = (linha[1] if len(linha) > 1 else "").strip()
        if not codigo or not texto or codigo in vistos:
            continue
        vistos.add(codigo)
        registros.append({"codigo": codigo, "aplicacao": texto})
    if not registros:
        st.session_state.aplicacao_produto_erro = True
        st.session_state.aplicacao_produto_ok = True
        return
    with engine().begin() as conn:
        conn.execute(text("DELETE FROM next_produto_aplicacao"))
        comando = text(
            """
            INSERT INTO next_produto_aplicacao (codigo, aplicacao)
            VALUES (:codigo, :aplicacao)
            """
        )
        for inicio in range(0, len(registros), 400):
            conn.execute(comando, registros[inicio : inicio + 400])
        conn.execute(
            text(
                """
                INSERT INTO next_carga (nome, marca)
                VALUES ('aplicacao_produto', :marca)
                ON CONFLICT (nome) DO UPDATE
                SET marca = EXCLUDED.marca, quando = now()
                """
            ),
            {"marca": marca},
        )
    st.session_state.aplicacao_produto_ok = True
    st.session_state.aplicacao_produto_erro = False


def _cest_digitos(valor: str) -> str:
    texto = (valor or "").strip()
    if texto.endswith(".0") and texto[:-2].isdigit():
        texto = texto[:-2]
    digitos = re.sub(r"\D", "", texto)
    return digitos if len(digitos) == 7 else ""


def _formatar_cest(valor) -> str:
    digitos = _cest_digitos(texto_limpo(valor))
    if len(digitos) == 7:
        return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:]}"
    return "—"


def sincronizar_cest_produto() -> None:
    if st.session_state.get("cest_produto_ok"):
        return
    arquivo = PASTA_PLANILHAS_NEXT / "Código CEST dos produtos.xlsx"
    marca = ""
    if arquivo.is_file():
        try:
            estado = arquivo.stat()
            marca = f"{estado.st_mtime_ns}:{estado.st_size}"
        except OSError:
            marca = ""
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_produto_cest (
                    codigo text PRIMARY KEY,
                    cest text NOT NULL
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS next_carga (
                    nome text PRIMARY KEY,
                    marca text NOT NULL,
                    quando timestamptz NOT NULL DEFAULT now()
                )
                """
            )
        )
        gravada = conn.execute(
            text("SELECT marca FROM next_carga WHERE nome = 'cest_produto'")
        ).scalar()
        if gravada == marca or not marca:
            st.session_state.cest_produto_ok = True
            st.session_state.cest_produto_erro = not bool(gravada)
            return
    try:
        linhas = ler_primeira_aba(arquivo.read_bytes())
    except OSError:
        st.session_state.cest_produto_erro = True
        st.session_state.cest_produto_ok = True
        return
    registros: list[dict] = []
    vistos: set[str] = set()
    for linha in linhas[1:]:
        if not linha:
            continue
        codigo = _codigo_aplicacao((linha[0] if linha else "").replace("*", ""))
        cest = _cest_digitos(linha[2] if len(linha) > 2 else "")
        if not codigo or not cest or codigo in vistos:
            continue
        vistos.add(codigo)
        registros.append({"codigo": codigo, "cest": cest})
    if not registros:
        st.session_state.cest_produto_erro = True
        st.session_state.cest_produto_ok = True
        return
    with engine().begin() as conn:
        conn.execute(text("DELETE FROM next_produto_cest"))
        comando = text(
            """
            INSERT INTO next_produto_cest (codigo, cest)
            VALUES (:codigo, :cest)
            """
        )
        for inicio in range(0, len(registros), 400):
            conn.execute(comando, registros[inicio : inicio + 400])
        conn.execute(
            text(
                """
                INSERT INTO next_carga (nome, marca)
                VALUES ('cest_produto', :marca)
                ON CONFLICT (nome) DO UPDATE
                SET marca = EXCLUDED.marca, quando = now()
                """
            ),
            {"marca": marca},
        )
    st.cache_data.clear()
    st.session_state.cest_produto_ok = True
    st.session_state.cest_produto_erro = False


def _texto_ficha(valor) -> str:
    return texto_limpo(valor) or "—"


def _formatar_aplicacao(texto: str, descricao: str = "") -> str:
    bruto = (texto or "").strip()
    if not bruto or "\n" in bruto:
        return bruto
    bruto = re.sub(r"\s+(SUBSTITUIR\b)", r"\n\1", bruto, count=1)
    nome = (descricao or "").strip()
    if len(nome) >= 20:
        marca = nome[:40]
        posicao = bruto.rfind(marca)
        if posicao > 0:
            bruto = bruto[:posicao].rstrip() + "\n" + bruto[posicao:]
    return bruto


def _qtd_ficha(valor) -> str:
    try:
        if valor is None or pd.isna(valor):
            return "—"
        numero = float(valor)
    except (TypeError, ValueError):
        return "—"
    texto = f"{numero:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return texto


def _mostrar_ficha(itens: list[tuple[str, str]]) -> None:
    for inicio in range(0, len(itens), 4):
        fatia = itens[inicio : inicio + 4]
        colunas = st.columns(4)
        for coluna, (rotulo, valor) in zip(colunas, fatia):
            coluna.caption(rotulo)
            coluna.text(valor or "—")


def fechar_produto() -> None:
    st.session_state.nx_produto_aberto = ""
    st.session_state.nx_produto_editar = False
    st.session_state.cruz_doc_id = None
    st.session_state.cruz_doc_tipo = None


def click_abrir_produto() -> None:
    lista = st.session_state.get("nx_lista_produto") or "catalogo"
    click = st.session_state.get(f"nx_click_produto_{lista}")
    ids = list(st.session_state.get(f"nx_ids_produto_{lista}") or [])
    if click is None:
        return
    try:
        indice = click.row
    except AttributeError:
        indice = click["row"]
    if isinstance(indice, int) and 0 <= indice < len(ids):
        st.session_state.nx_produto_aberto = ids[indice]
        st.session_state.nx_produto_editar = False


def _produto_aberto() -> pd.DataFrame:
    return query(
        f"""
        SELECT p.codigo, p.cod_original, p.cod_fabricante, p.descricao, p.marca, p.grupo,
               p.subgrupo, p.ncm, c.cest, p.unidade, p.local_estoque, p.estoque, p.estoque_minimo,
               p.preco_compra, p.preco_venda, a.aplicacao
        FROM next_produto p
        {_LIGA_APLICACAO_PRODUTO}
        WHERE p.codigo = ?
        """,
        (st.session_state.get("nx_produto_aberto") or "",),
    )


def _gravar_produto_aberto(item, descricao, marca, grupo, unidade, local, estoque, minimo, preco) -> None:
    codigo = texto_banco(item.codigo)
    with engine().begin() as conn:
        conn.execute(
            text(
                """
                UPDATE next_produto
                SET descricao = :descricao,
                    marca = :marca,
                    grupo = :grupo,
                    unidade = :unidade,
                    local_estoque = :local,
                    estoque = :estoque,
                    estoque_minimo = :minimo,
                    preco_venda = :preco
                WHERE codigo = :codigo
                """
            ),
            {
                "descricao": texto_banco(descricao) or None,
                "marca": texto_banco(marca) or None,
                "grupo": texto_banco(grupo) or None,
                "unidade": texto_banco(unidade) or None,
                "local": texto_banco(local) or None,
                "estoque": estoque,
                "minimo": minimo,
                "preco": preco,
                "codigo": codigo,
            },
        )
        registrar_alteracoes(
            "produto",
            codigo,
            {
                "descricao": item.descricao,
                "marca": item.marca,
                "grupo": item.grupo,
                "unidade": item.unidade,
                "local_estoque": item.local_estoque,
                "estoque": item.estoque,
                "estoque_minimo": item.estoque_minimo,
                "preco_venda": item.preco_venda,
            },
            {
                "descricao": descricao,
                "marca": marca,
                "grupo": grupo,
                "unidade": unidade,
                "local_estoque": local,
                "estoque": estoque,
                "estoque_minimo": minimo,
                "preco_venda": preco,
            },
            conn,
        )
        registrar_log("Edição", f"Alterou o produto {codigo}.", modulo="NeXT", conn=conn)
    st.cache_data.clear()
    st.session_state.nx_produto_editar = False
    st.toast("Produto gravado.")


@st.dialog("Produto", width="large", on_dismiss=fechar_produto)
def dialogo_produto() -> None:
    frame = _produto_aberto()
    if frame.empty:
        st.warning("Este produto não está no cadastro.")
        return
    item = frame.iloc[0]
    editando = bool(st.session_state.get("nx_produto_editar")) and usuario_admin()
    descricao = texto_limpo(item.descricao) or "Produto sem descrição"
    cabeca, acao = st.columns([5, 1], vertical_alignment="center")
    cabeca.subheader(descricao)
    if usuario_admin():
        if editando:
            if acao.button("Cancelar", key="cancelar_produto", width="stretch"):
                st.session_state.nx_produto_editar = False
                st.rerun()
        elif acao.button("Editar", key="editar_produto", width="stretch"):
            st.session_state.nx_produto_editar = True
            st.rerun()
    partes = [f"Código {_texto_ficha(item.codigo)}"]
    if texto_limpo(item.marca):
        partes.append(texto_limpo(item.marca))
    if texto_limpo(item.grupo):
        partes.append(texto_limpo(item.grupo))
    st.caption(" · ".join(partes))
    _mostrar_totais_produto(item)
    with st.container(border=True):
        st.markdown("**Dados do produto**")
        if editando:
            nova_descricao = st.text_area(
                "Descrição",
                value=texto_limpo(item.descricao),
                key="prod_descricao",
                height=90,
            )
            marca_col, grupo_col, unidade_col, local_col = st.columns(4)
            nova_marca = marca_col.text_input("Marca", value=texto_limpo(item.marca), key="prod_marca")
            novo_grupo = grupo_col.text_input("Grupo", value=texto_limpo(item.grupo), key="prod_grupo")
            nova_unidade = unidade_col.text_input("Unidade", value=texto_limpo(item.unidade), key="prod_unidade")
            novo_local = local_col.text_input(
                "Localização", value=texto_limpo(item.local_estoque), key="prod_local"
            )
            _mostrar_ficha(
                [
                    ("Código", _texto_ficha(item.codigo)),
                    ("Código original", _texto_ficha(item.cod_original)),
                    ("Código do fabricante", _texto_ficha(item.cod_fabricante)),
                    ("Subgrupo", _texto_ficha(item.subgrupo)),
                    ("NCM", _texto_ficha(item.ncm)),
                    ("CEST", _formatar_cest(item.cest)),
                ]
            )
        else:
            _mostrar_ficha(
                [
                    ("Código", _texto_ficha(item.codigo)),
                    ("Código original", _texto_ficha(item.cod_original)),
                    ("Código do fabricante", _texto_ficha(item.cod_fabricante)),
                    ("Localização", _texto_ficha(item.local_estoque)),
                    ("Marca", _texto_ficha(item.marca)),
                    ("Grupo", _texto_ficha(item.grupo)),
                    ("Subgrupo", _texto_ficha(item.subgrupo)),
                    ("Unidade", _texto_ficha(item.unidade)),
                    ("NCM", _texto_ficha(item.ncm)),
                    ("CEST", _formatar_cest(item.cest)),
                ]
            )
    compra = item.preco_compra
    venda = item.preco_venda
    margem = "—"
    try:
        if compra is not None and venda is not None and not pd.isna(compra) and not pd.isna(venda) and float(compra) > 0:
            margem = f"{(float(venda) - float(compra)) / float(compra) * 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + "%"
    except (TypeError, ValueError):
        margem = "—"
    with st.container(border=True):
        st.markdown("**Estoque e preço**")
        if editando:
            est_col, min_col, preco_col = st.columns(3)
            novo_estoque = est_col.number_input(
                "Estoque",
                value=None if item.estoque is None or pd.isna(item.estoque) else float(item.estoque),
                format="%.3f",
                key="prod_estoque",
            )
            novo_minimo = min_col.number_input(
                "Estoque mínimo",
                value=None if item.estoque_minimo is None or pd.isna(item.estoque_minimo) else float(item.estoque_minimo),
                format="%.3f",
                key="prod_minimo",
            )
            novo_preco = preco_col.number_input(
                "Preço de venda",
                value=None if item.preco_venda is None or pd.isna(item.preco_venda) else float(item.preco_venda),
                format="%.2f",
                step=0.01,
                key="prod_preco",
            )
            _mostrar_ficha([("Preço de compra", brl(compra) if compra is not None and not pd.isna(compra) else "—"), ("Margem", margem)])
            if st.button("Gravar", type="primary", key="gravar_produto_aberto"):
                _gravar_produto_aberto(
                    item,
                    nova_descricao,
                    nova_marca,
                    novo_grupo,
                    nova_unidade,
                    novo_local,
                    novo_estoque,
                    novo_minimo,
                    novo_preco,
                )
                st.rerun()
        else:
            _mostrar_ficha(
                [
                    ("Estoque", _qtd_ficha(item.estoque)),
                    ("Estoque mínimo", _qtd_ficha(item.estoque_minimo)),
                    ("Preço de compra", brl(compra) if compra is not None and not pd.isna(compra) else "—"),
                    ("Preço de venda", brl(venda) if venda is not None and not pd.isna(venda) else "—"),
                    ("Margem", margem),
                ]
            )
    aplicacao = _formatar_aplicacao(
        texto_limpo(item.aplicacao) if "aplicacao" in frame.columns else "",
        texto_limpo(item.descricao),
    )
    with st.container(border=True):
        st.markdown("**Aplicação / descrição detalhada**")
        if aplicacao:
            linhas = max(aplicacao.count("\n") + 1, len(aplicacao) // 90 + 1)
            st.text_area(
                "Aplicação / descrição detalhada",
                value=aplicacao,
                height=min(420, max(120, 28 + linhas * 24)),
                disabled=True,
                label_visibility="collapsed",
                key=f"prod_aplicacao_{_chave_widget(item.codigo)}",
            )
        else:
            st.caption("Não há aplicação detalhada para este código.")
    _mostrar_historico_produto(item)


def _norm_doc(valor) -> str:
    texto = texto_limpo(valor)
    if texto.isdigit():
        return texto.lstrip("0") or "0"
    return texto


def _codigos_do_produto(item) -> list[str]:
    codigos: list[str] = []
    for campo in ("codigo", "cod_original", "cod_fabricante"):
        texto = texto_limpo(getattr(item, campo, ""))
        if texto and texto not in codigos:
            codigos.append(texto)
    return codigos


def _codigo_item(valor) -> str:
    texto = texto_limpo(valor).strip()
    if texto.endswith(".0") and texto[:-2].isdigit():
        texto = texto[:-2]
    return texto


def _igual_codigo(campo: str, codigo: str) -> tuple[str, list]:
    if codigo.isdigit():
        return (
            f"(trim(COALESCE({campo}, '')) = ? OR ltrim(trim(COALESCE({campo}, '')), '0') = ?)",
            [codigo, codigo.lstrip("0") or "0"],
        )
    return (f"upper(trim(COALESCE({campo}, ''))) = ?", [codigo.upper()])


def _filtro_codigos(campos: list[str], codigos: list[str]) -> tuple[str, list]:
    if not codigos:
        return "FALSE", []
    partes: list[str] = []
    params: list = []
    for campo in campos:
        for codigo in codigos:
            clausula, valores = _igual_codigo(campo, codigo)
            partes.append(clausula)
            params.extend(valores)
    return "(" + " OR ".join(partes) + ")", params


def _filtro_movimento_produto(alias: str, item) -> tuple[str, list]:
    """Venda ou compra deste produto. O código original sozinho não puxa outra marca."""
    fabricante = _codigo_item(getattr(item, "cod_fabricante", ""))
    original = _codigo_item(getattr(item, "cod_original", ""))
    fabricante_col = f"{alias}.cod_fabricante"
    original_col = f"{alias}.cod_original"
    partes: list[str] = []
    params: list = []
    if fabricante:
        clausula, valores = _igual_codigo(fabricante_col, fabricante)
        partes.append(clausula)
        params.extend(valores)
    if original:
        clausula_original, valores_original = _igual_codigo(original_col, original)
        if fabricante:
            clausula_fabricante, valores_fabricante = _igual_codigo(fabricante_col, fabricante)
            partes.append(
                f"({clausula_original} AND (trim(COALESCE({fabricante_col}, '')) = '' OR {clausula_fabricante}))"
            )
            params.extend(valores_original + valores_fabricante)
        else:
            partes.append(f"({clausula_original} AND trim(COALESCE({fabricante_col}, '')) = '')")
            params.extend(valores_original)
    if not partes:
        return "FALSE", []
    return "(" + " OR ".join(partes) + ")", params


def _consultar_movimento(sql: str, params: list) -> pd.DataFrame:
    try:
        return query(sql, tuple(params))
    except Exception:
        return pd.DataFrame()


def _qtd_movimento(valor) -> str:
    try:
        numero = float(valor or 0)
    except (TypeError, ValueError):
        return "0 un"
    if abs(numero - round(numero)) < 0.0005:
        return f"{inteiro(round(numero))} un"
    texto = f"{numero:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{texto} un"


def _totais_produto(item) -> tuple[float, float, float, float]:
    filtro_venda, params_venda = _filtro_movimento_produto("v", item)
    vendas = _consultar_movimento(
        f"""
        SELECT COALESCE(SUM(COALESCE(v.quantidade, 0)), 0) AS quantidade,
               COALESCE(SUM(COALESCE(v.quantidade, 0) * COALESCE(v.preco, 0)), 0) AS valor
        FROM next_venda_item v
        WHERE {filtro_venda}
        """,
        params_venda,
    )
    filtro_compra, params_compra = _filtro_movimento_produto("c", item)
    compras = _consultar_movimento(
        f"""
        SELECT COALESCE(SUM(COALESCE(c.quantidade, 0)), 0) AS quantidade,
               COALESCE(SUM(COALESCE(c.quantidade, 0) * COALESCE(c.preco, 0)), 0) AS valor
        FROM next_compra_item c
        WHERE {filtro_compra}
        """,
        params_compra,
    )

    def ler(frame: pd.DataFrame) -> tuple[float, float]:
        if frame.empty:
            return 0.0, 0.0
        return float(frame.iat[0, 0] or 0), float(frame.iat[0, 1] or 0)

    qtd_venda, valor_venda = ler(vendas)
    qtd_compra, valor_compra = ler(compras)
    return qtd_venda, valor_venda, qtd_compra, valor_compra


def _mostrar_totais_produto(item) -> None:
    qtd_venda, valor_venda, qtd_compra, valor_compra = _totais_produto(item)
    with st.container(border=True):
        st.markdown("**Vendas e compras**")
        st.caption("Unidades deste código de fabricante. Outra marca com o mesmo código original não entra aqui.")
        vendido, valor_v, comprado, valor_c = st.columns(4)
        vendido.metric("Vendido", _qtd_movimento(qtd_venda))
        valor_v.metric("Valor de venda", brl(valor_venda))
        comprado.metric("Comprado", _qtd_movimento(qtd_compra))
        valor_c.metric("Valor de compra", brl(valor_compra))


def _linha_movimento(data, movimento, quantidade, quem, os="", os_id="", pedido="", pedido_id="", orcamento="", orcamento_id="", nf="", nf_id="", nf_tipo="") -> dict:
    return {
        "data": data,
        "movimento": movimento,
        "quantidade": quantidade,
        "quem": texto_limpo(quem),
        "os": texto_limpo(os),
        "os_id": texto_limpo(os_id or os),
        "pedido": texto_limpo(pedido),
        "pedido_id": texto_limpo(pedido_id or pedido),
        "orcamento": texto_limpo(orcamento),
        "orcamento_id": texto_limpo(orcamento_id or orcamento),
        "nf": texto_limpo(nf),
        "nf_id": texto_limpo(nf_id or nf),
        "nf_tipo": nf_tipo,
    }


def _movimentos_produto(item) -> list[dict]:
    codigos = _codigos_do_produto(item)
    if not codigos:
        return []
    garantir_pedido_detalhe()
    garantir_os_detalhe()
    garantir_orcamento_item()
    filtro_venda, params_venda = _filtro_movimento_produto("v", item)
    vendas = _consultar_movimento(
        f"""
        SELECT v.data, v.quantidade, v.cliente, v.codvenda,
               d.codos, d.codorcamento,
               n.codigo AS nf_codigo, n.nota AS nf_nota, n.orcamento AS nf_orcamento
        FROM next_venda_item v
        LEFT JOIN next_pedido_detalhe d
          ON ltrim(trim(COALESCE(v.codvenda, '')), '0') = ltrim(trim(COALESCE(d.codvenda, '')), '0')
        LEFT JOIN LATERAL (
            SELECT codigo, nota, orcamento
            FROM next_nf_saida
            WHERE TRIM(COALESCE(v.nota, '')) <> ''
              AND nota = v.nota
            ORDER BY data DESC NULLS LAST
            LIMIT 1
        ) n ON TRUE
        WHERE {filtro_venda}
        ORDER BY v.data DESC NULLS LAST
        LIMIT 200
        """,
        params_venda,
    )
    linhas: list[dict] = []
    os_vistas: set[str] = set()
    orc_vistos: set[str] = set()
    for venda in vendas.itertuples(index=False):
        os_num = texto_limpo(venda.codos)
        orcamento = texto_limpo(venda.nf_orcamento) or texto_limpo(venda.codorcamento)
        if os_num:
            os_vistas.add(_norm_doc(os_num))
        if orcamento:
            orc_vistos.add(_norm_doc(orcamento))
        nota = texto_limpo(venda.nf_nota)
        linhas.append(
            _linha_movimento(
                venda.data,
                "Saída",
                venda.quantidade,
                venda.cliente,
                os=os_num,
                pedido=venda.codvenda,
                orcamento=orcamento,
                nf=nota,
                nf_id=venda.nf_codigo,
                nf_tipo="saida" if texto_limpo(venda.nf_codigo) else "",
            )
        )
    filtro_os, params_os = _filtro_codigos(["i.codproduto"], [texto_limpo(item.codigo)] if texto_limpo(item.codigo) else [])
    ordens = _consultar_movimento(
        f"""
        SELECT o.emissao, i.quantidade, o.cliente, o.codigo AS os,
               d.codvenda, d.codorcamento,
               n.codigo AS nf_codigo, COALESCE(n.nota, d.nota_fiscal) AS nf_nota
        FROM next_os_item i
        JOIN next_os o
          ON ltrim(trim(COALESCE(o.codigo, '')), '0') = ltrim(trim(COALESCE(i.codos, '')), '0')
        LEFT JOIN next_pedido_detalhe d
          ON ltrim(trim(COALESCE(d.codos, '')), '0') = ltrim(trim(COALESCE(o.codigo, '')), '0')
        LEFT JOIN LATERAL (
            SELECT codigo, nota
            FROM next_nf_saida
            WHERE TRIM(COALESCE(d.nota_fiscal, '')) <> ''
              AND nota = d.nota_fiscal
            ORDER BY data DESC NULLS LAST
            LIMIT 1
        ) n ON TRUE
        WHERE {filtro_os}
        ORDER BY o.emissao DESC NULLS LAST
        LIMIT 200
        """,
        params_os,
    )
    for ordem in ordens.itertuples(index=False):
        os_num = texto_limpo(ordem.os)
        if not os_num or _norm_doc(os_num) in os_vistas:
            continue
        os_vistas.add(_norm_doc(os_num))
        orcamento = texto_limpo(ordem.codorcamento)
        if orcamento:
            orc_vistos.add(_norm_doc(orcamento))
        nota = texto_limpo(ordem.nf_nota)
        linhas.append(
            _linha_movimento(
                ordem.emissao,
                "Ordem de serviço",
                ordem.quantidade,
                ordem.cliente,
                os=os_num,
                pedido=ordem.codvenda,
                orcamento=orcamento,
                nf=nota,
                nf_id=ordem.nf_codigo,
                nf_tipo="saida" if texto_limpo(ordem.nf_codigo) else "",
            )
        )
    filtro_orc, params_orc = _filtro_codigos(["i.codproduto"], [texto_limpo(item.codigo)] if texto_limpo(item.codigo) else [])
    orcamentos = _consultar_movimento(
        f"""
        SELECT o.emissao, i.quantidade, o.cliente, o.numero,
               n.codigo AS nf_codigo, n.nota AS nf_nota
        FROM next_orcamento_item i
        JOIN next_orcamento o ON o.numero = i.codorcamento
        LEFT JOIN LATERAL (
            SELECT codigo, nota
            FROM next_nf_saida
            WHERE orcamento = o.numero
            ORDER BY data DESC NULLS LAST
            LIMIT 1
        ) n ON TRUE
        WHERE {filtro_orc}
        ORDER BY o.emissao DESC NULLS LAST
        LIMIT 200
        """,
        params_orc,
    )
    for orcamento in orcamentos.itertuples(index=False):
        numero = texto_limpo(orcamento.numero)
        if not numero or _norm_doc(numero) in orc_vistos:
            continue
        orc_vistos.add(_norm_doc(numero))
        nota = texto_limpo(orcamento.nf_nota)
        linhas.append(
            _linha_movimento(
                orcamento.emissao,
                "Orçamento",
                orcamento.quantidade,
                orcamento.cliente,
                orcamento=numero,
                nf=nota,
                nf_id=orcamento.nf_codigo,
                nf_tipo="saida" if texto_limpo(orcamento.nf_codigo) else "",
            )
        )
    filtro_compra, params_compra = _filtro_movimento_produto("c", item)
    compras = _consultar_movimento(
        f"""
        SELECT c.data, c.quantidade, c.fornecedor, c.nota
        FROM next_compra_item c
        WHERE {filtro_compra}
        ORDER BY c.data DESC NULLS LAST
        LIMIT 200
        """,
        params_compra,
    )
    for compra in compras.itertuples(index=False):
        nota = texto_limpo(compra.nota)
        linhas.append(
            _linha_movimento(
                compra.data,
                "Entrada",
                compra.quantidade,
                compra.fornecedor,
                nf=nota,
                nf_id=nota,
                nf_tipo="entrada" if nota else "",
            )
        )
    linhas.sort(
        key=lambda linha: pd.to_datetime(linha["data"], errors="coerce")
        if pd.notna(pd.to_datetime(linha["data"], errors="coerce"))
        else pd.Timestamp.min,
        reverse=True,
    )
    return linhas[:300]


def click_hist_produto() -> None:
    click = st.session_state.get("nx_click_hist_prod")
    mapa = list(st.session_state.get("nx_hist_mapa") or [])
    if click is None:
        return
    try:
        indice = click.row
        rotulo = str(click.label or "")
    except AttributeError:
        indice = click["row"]
        rotulo = str(click.get("label") or "")
    if not isinstance(indice, int) or not 0 <= indice < len(mapa) or not rotulo.strip():
        return
    item = mapa[indice]
    if rotulo.startswith("O.S."):
        tipo, codigo = "os", item.get("os")
    elif rotulo.startswith("Pedido"):
        tipo, codigo = "pedido", item.get("pedido")
    elif rotulo.startswith("Orçamento"):
        tipo, codigo = "orcamento", item.get("orcamento")
    elif rotulo.startswith("NF entrada"):
        tipo, codigo = "entrada", item.get("entrada")
    elif rotulo.startswith("NF"):
        tipo, codigo = "saida", item.get("saida")
    else:
        return
    if not codigo:
        return
    if tipo == "os":
        codigo = codigo_registrado("next_os", "codigo", codigo)
    elif tipo == "orcamento":
        codigo = codigo_registrado("next_orcamento", "numero", codigo)
    elif tipo == "pedido":
        codigo = codigo_venda_gravado(codigo)
    if not codigo:
        return
    st.session_state.cruz_doc_tipo = tipo
    st.session_state.cruz_doc_id = str(codigo)
    st.session_state.cruz_lista = tipo
    st.session_state.nx_os_da_conta = False
    st.session_state.nx_pedido_da_conta = False


def _mostrar_historico_produto(item) -> None:
    with st.container(border=True):
        st.markdown("**Histórico**")
        st.caption(
            "Saídas, entradas, ordens e orçamentos deste código. "
            "A data é a do movimento. Abrir entra no documento completo."
        )
        linhas = _movimentos_produto(item)
        if not linhas:
            st.caption("Não há movimentação deste código nas planilhas carregadas.")
            return
        mapa = []
        abrir = []
        for linha in linhas:
            acoes = []
            destino = {}
            if linha["os_id"]:
                acoes.append(f"O.S. {linha['os'] or linha['os_id']}")
                destino["os"] = linha["os_id"]
            if linha["pedido_id"]:
                acoes.append(f"Pedido {linha['pedido'] or linha['pedido_id']}")
                destino["pedido"] = linha["pedido_id"]
            if linha["orcamento_id"]:
                acoes.append(f"Orçamento {linha['orcamento'] or linha['orcamento_id']}")
                destino["orcamento"] = linha["orcamento_id"]
            if linha["nf_id"] and linha["nf_tipo"] == "entrada":
                acoes.append(f"NF entrada {linha['nf'] or linha['nf_id']}")
                destino["entrada"] = linha["nf_id"]
            elif linha["nf_id"] and linha["nf_tipo"] == "saida":
                acoes.append(f"NF {linha['nf'] or linha['nf_id']}")
                destino["saida"] = linha["nf_id"]
            mapa.append(destino)
            abrir.append(acoes or None)
        st.session_state.nx_hist_mapa = mapa
        grade = pd.DataFrame(
            {
                "Data": [data_br(linha["data"]) or "—" for linha in linhas],
                "Movimento": [linha["movimento"] for linha in linhas],
                "Qtde": [_qtd_ficha(linha["quantidade"]) for linha in linhas],
                "Quem": [linha["quem"] or "—" for linha in linhas],
                "O.S.": [linha["os"] or "—" for linha in linhas],
                "Pedido": [linha["pedido"] or "—" for linha in linhas],
                "Orçamento": [linha["orcamento"] or "—" for linha in linhas],
                "NF": [linha["nf"] or "—" for linha in linhas],
                "Abrir": abrir,
            }
        )
        mostrar_planilha(
            grade,
            width="stretch",
            hide_index=True,
            height=min(480, max(180, 48 + len(grade) * 36)),
            column_config={
                "Abrir": st.column_config.ButtonColumn(
                    "Abrir",
                    type="primary",
                    width="medium",
                    on_click=click_hist_produto,
                    key="nx_click_hist_prod",
                )
            },
            alt="Histórico do produto",
        )


def _clausula_busca_produto(termo: str) -> tuple[str, list]:
    """Cada palavra precisa aparecer em algum campo, em qualquer ordem."""
    tokens = [parte for parte in re.split(r"[\s,;]+", sem_acento(termo).strip()) if parte][:12]
    if not tokens:
        return "", []
    estrutura = _estrutura_produto()
    clausulas: list[str] = []
    params: list = []
    for token in tokens:
        compacto = _compacto_busca(token)
        if len(compacto) >= 3:
            clausulas.append("(" + comparar_busca(estrutura) + " OR " + comparar_compacto(estrutura) + ")")
            params.extend([like(token), like(compacto)])
        else:
            clausulas.append(comparar_busca(estrutura))
            params.append(like(token))
    return " AND ".join(clausulas), params


def tela_produtos(reposicao: bool = False) -> None:
    st.subheader("Produtos para reposição" if reposicao else "Produtos")
    chave_produto = "busca_reposicao" if reposicao else "busca_produto_next"
    with st.form(f"form_{chave_produto}", border=True):
        st.markdown("**Pesquisar produto**")
        st.caption(
            "Descrição, códigos, marca, grupo, NCM, CEST, local ou texto da aplicação. "
            "As palavras podem estar em campos diferentes e em qualquer ordem."
        )
        st.text_input(
            "Pesquisar produto",
            placeholder="Ex.: pastilha gol, PSL-134, 789123",
            key=chave_produto,
            label_visibility="collapsed",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get(chave_produto) or "")
    params: list = []
    where = ["TRUE"]
    if not st.session_state.get("aplicacao_produto_ok"):
        with st.spinner("Carregando a aplicação detalhada dos produtos..."):
            sincronizar_aplicacao_produto()
    if not st.session_state.get("cest_produto_ok"):
        with st.spinner("Carregando o CEST dos produtos..."):
            sincronizar_cest_produto()
    if st.session_state.get("aplicacao_produto_erro"):
        st.caption("A planilha de aplicação está aberta em outro programa. Feche o arquivo e tente de novo.")
        if st.button("Tentar de novo", key="retry_aplicacao_produto"):
            st.session_state.aplicacao_produto_ok = False
            st.session_state.aplicacao_produto_erro = False
            st.rerun()
    if st.session_state.get("cest_produto_erro"):
        st.caption("A planilha de CEST está aberta em outro programa. Feche o arquivo e tente de novo.")
        if st.button("Tentar de novo", key="retry_cest_produto"):
            st.session_state.cest_produto_ok = False
            st.session_state.cest_produto_erro = False
            st.rerun()
    if reposicao:
        where.append("COALESCE(p.estoque, 0) < COALESCE(p.estoque_minimo, 0)")
    clausula, params_busca = _clausula_busca_produto(termo)
    if clausula:
        where.append(clausula)
        params.extend(params_busca)
    frame = query(
        f"""
        SELECT p.codigo, p.cod_original, p.cod_fabricante, p.descricao, p.marca, p.grupo,
               p.unidade, p.local_estoque, p.estoque, p.preco_venda, c.cest
        FROM next_produto p
        {_LIGA_APLICACAO_PRODUTO}
        WHERE {" AND ".join(where)}
        ORDER BY p.descricao
        LIMIT 1000
        """,
        tuple(params),
    )
    lista = "reposicao" if reposicao else "catalogo"
    st.session_state.nx_lista_produto = lista
    if frame.empty:
        st.caption("Nenhum produto encontrado.")
    else:
        st.session_state[f"nx_ids_produto_{lista}"] = frame["codigo"].map(texto_limpo).tolist()
        visivel = pd.DataFrame(
            {
                "Abrir": ["Abrir"] * len(frame),
                "Código": frame["codigo"].map(_texto_ficha),
                "Cód. fabricante": frame["cod_fabricante"].map(_texto_ficha),
                "CEST": frame["cest"].map(_formatar_cest),
                "Descrição": frame["descricao"].map(_texto_ficha),
                "Marca": frame["marca"].map(_texto_ficha),
                "Local": frame["local_estoque"].map(_texto_ficha),
                "Estoque": frame["estoque"],
                "Preço": frame["preco_venda"],
            }
        )
        mostrar_planilha(
            visivel,
            width="stretch",
            hide_index=True,
            height=560,
            column_config={
                "Abrir": st.column_config.ButtonColumn(
                    "Abrir",
                    type="primary",
                    width="small",
                    on_click=click_abrir_produto,
                    key=f"nx_click_produto_{lista}",
                ),
                "Estoque": st.column_config.NumberColumn("Estoque", format="%.3f"),
                "Preço": st.column_config.NumberColumn("Preço", format="R$ %.2f"),
            },
            alt="Produtos",
        )
    if st.session_state.get("nx_produto_aberto") and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()
    elif st.session_state.get("nx_produto_aberto"):
        dialogo_produto()


def tela_servicos() -> None:
    st.subheader("Serviços")
    frame = query(
        """
        SELECT codigo, descricao, unidade, valor
        FROM next_servico
        ORDER BY descricao
        """
    )
    with st.form("busca_servico_form", border=True):
        st.text_input("Pesquisar serviço", placeholder="Descrição ou código", key="busca_servico_next")
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_servico_next") or "")
    frame = _filtrar_grade(frame, termo)
    liberado = indagar_edicao("servicos", "cadastro", "os serviços")
    if not liberado:
        visivel = frame.rename(
            columns={"codigo": "Código", "descricao": "Descrição", "unidade": "Unidade", "valor": "Valor"}
        )
        grade_next(visivel, "Serviços", {"Valor"})
        return
    editado = st.data_editor(
        frame,
        width="stretch",
        hide_index=True,
        height=560,
        row_height=ALTURA_LINHA_PLANILHA,
        num_rows="fixed",
        disabled=["codigo"],
        column_config={
            "codigo": st.column_config.TextColumn("Código"),
            "descricao": st.column_config.TextColumn("Descrição"),
            "unidade": st.column_config.TextColumn("Unidade"),
            "valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
        },
        key="editor_servicos",
        alt="Serviços",
    )
    if st.button("Gravar alterações", type="primary", key="gravar_servicos"):
        with engine().begin() as conn:
            for item in editado.itertuples(index=False):
                conn.execute(
                    text(
                        """
                        UPDATE next_servico
                        SET descricao = :descricao,
                            unidade = :unidade,
                            valor = :valor
                        WHERE codigo = :codigo
                        """
                    ),
                    {
                        "descricao": texto_banco(item.descricao) or None,
                        "unidade": texto_banco(item.unidade) or None,
                        "valor": None if pd.isna(item.valor) else float(item.valor),
                        "codigo": texto_banco(item.codigo),
                    },
                )
            origem = {texto_banco(linha.codigo): linha for linha in frame.itertuples(index=False)}
            colunas_srv = ("descricao", "unidade", "valor")
            for item in editado.itertuples(index=False):
                codigo_item = texto_banco(item.codigo)
                antigo = origem.get(codigo_item)
                if antigo is None:
                    continue
                registrar_alteracoes(
                    "servico",
                    codigo_item,
                    {coluna: getattr(antigo, coluna) for coluna in colunas_srv},
                    {coluna: getattr(item, coluna) for coluna in colunas_srv},
                    conn,
                )
            registrar_log("Edição", f"Alterou {len(editado)} serviço(s).", modulo="NeXT", conn=conn)
        st.cache_data.clear()
        st.success("Serviços gravados.")
        st.rerun()


def tela_os_abertas() -> None:
    st.subheader("Ordens em aberto")
    st.caption("Ordens cujo status ainda não é baixado. A última emissão exportada é de 06/09/2023.")
    with st.form("busca_os_aberta_form", border=True):
        st.text_input(
            "Pesquisar ordem",
            placeholder="Número, cliente, veículo ou nota fiscal",
            key="busca_os_aberta",
        )
        card_numero_exato(
            "Número exato da O.S. NeXT",
            "os_aberta_num",
            "Acha só essa ordem em aberto. O campo de pesquisa continua valendo ao mesmo tempo.",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_os_aberta") or "")
    numero_os_exato = numero_exato_busca(st.session_state.get("os_aberta_num"))
    params: list = []
    filtro = ""
    if numero_os_exato:
        filtro += " AND ltrim(COALESCE(codigo, ''), '0') = ?"
        params.append(numero_os_exato)
    if termo.strip():
        campos = ["codigo", "cliente", "veiculo", "funcionario"]
        miolo = [comparar_busca(campo) for campo in campos]
        params.extend([like(termo)] * len(campos))
        anexar_busca_nota(miolo, params, termo, _sql_notas_os_next("next_os.codigo"))
        filtro += " AND (" + " OR ".join(miolo) + ")"
    frame = query(
        f"""
        SELECT codigo, emissao, cliente, veiculo, funcionario, status, total
        FROM next_os
        WHERE lower(COALESCE(status, '')) <> 'baixado'
        {filtro}
        ORDER BY emissao DESC NULLS LAST, codigo DESC
        LIMIT 1000
        """,
        tuple(params),
    )
    st.session_state.nx_ids_os_aberta = frame["codigo"].map(lambda valor: texto_limpo(valor)).tolist()
    mapa_notas_abertas = mapa_notas_os_next(st.session_state.nx_ids_os_aberta)
    visivel = pd.DataFrame(
        {
            "Abrir": ["Abrir"] * len(frame),
            "Número": frame["codigo"].map(lambda valor: texto_limpo(valor) or "—"),
            "Notas": [
                mapa_notas_abertas.get(_chave_numero(valor), "") or "—"
                for valor in frame["codigo"].tolist()
            ],
            "Emissão": frame["emissao"].map(data_br),
            "Cliente": frame["cliente"].map(lambda valor: texto_limpo(valor) or "—"),
            "Veículo": frame["veiculo"].map(lambda valor: texto_limpo(valor) or "—"),
            "Funcionário": frame["funcionario"].map(lambda valor: texto_limpo(valor) or "—"),
            "Situação": frame["status"].map(lambda valor: texto_limpo(valor) or "—"),
            "Valor": frame["total"],
        }
    )
    mostrar_planilha(
        pintar_situacao_aberta(visivel, {"Abrir"}),
        width="stretch",
        hide_index=True,
        height=560,
        column_config={
            "Abrir": st.column_config.ButtonColumn(
                "Abrir",
                type="primary",
                width="small",
                on_click=click_abrir_os_aberta,
                key="nx_click_os_aberta",
            ),
            "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
        },
        alt="Ordens de serviço em aberto",
    )
    if mostrar_dialogo_baixa():
        pass
    elif st.session_state.get("cruz_doc_tipo") == "os" and st.session_state.get("cruz_doc_id"):
        dialogo_documento_cruz()


def _vendas_por_cliente(ordem: str) -> pd.DataFrame:
    return query(
        f"""
        SELECT MIN(c.codigo) AS codigo,
               v.cliente,
               COUNT(DISTINCT v.codvenda) AS pedidos,
               ROUND(SUM(COALESCE(v.quantidade, 0))::numeric, 3) AS quantidade,
               ROUND(SUM(COALESCE(v.quantidade, 0) * COALESCE(v.preco, 0))::numeric, 2) AS valor,
               MIN(v.data) AS primeira,
               MAX(v.data) AS ultima
        FROM next_venda_item v
        LEFT JOIN next_cadastro c
          ON c.papel = 'cliente'
         AND upper(trim(c.nome)) = upper(trim(v.cliente))
        WHERE trim(COALESCE(v.cliente, '')) <> ''
        GROUP BY v.cliente
        ORDER BY {ordem} DESC
        """
    )


def tela_vendas_cliente(ordem: str, titulo: str) -> None:
    st.subheader(titulo)
    st.caption("Vendas do NeXT de 07/11/2017 a 13/11/2026, conciliadas com o cadastro de clientes.")
    frame = _vendas_por_cliente(ordem)
    with st.form(f"busca_vendas_{ordem}", border=True):
        st.text_input("Pesquisar cliente", placeholder="Nome ou código", key=f"busca_{ordem}")
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get(f"busca_{ordem}") or "")
    frame = _filtrar_grade(frame, termo)
    if not frame.empty:
        m1, m2, m3 = st.columns(3)
        m1.metric("Clientes", inteiro(len(frame)))
        m2.metric("Quantidade", f"{float(frame['quantidade'].sum()):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        m3.metric("Valor vendido", brl(frame["valor"].sum()))
    frame = frame.rename(
        columns={
            "codigo": "Código",
            "cliente": "Cliente",
            "pedidos": "Pedidos",
            "quantidade": "Quantidade",
            "valor": "Valor vendido",
            "primeira": "Primeira venda",
            "ultima": "Última venda",
        }
    )
    grade_next(frame, titulo, {"Valor vendido"})


def tela_vendas_produto() -> None:
    st.subheader("Produtos vendidos por cliente")
    with st.form("busca_venda_produto_form", border=True):
        st.text_input(
            "Pesquisar",
            placeholder="Cliente ou peça. Vazio mostra os 300 maiores valores.",
            key="busca_venda_produto",
        )
        st.form_submit_button("Buscar", type="primary")
    termo = str(st.session_state.get("busca_venda_produto") or "")
    params: list = []
    where = ""
    if termo.strip():
        where = "WHERE " + comparar_busca("v.cliente") + " OR " + comparar_busca("v.produto")
        params = [like(termo), like(termo)]
    frame = query(
        f"""
        SELECT v.cliente, v.produto,
               ROUND(SUM(COALESCE(v.quantidade, 0))::numeric, 3) AS quantidade,
               ROUND(SUM(COALESCE(v.quantidade, 0) * COALESCE(v.preco, 0))::numeric, 2) AS valor
        FROM next_venda_item v
        {where}
        GROUP BY v.cliente, v.produto
        ORDER BY valor DESC
        LIMIT 300
        """,
        tuple(params),
    )
    frame = frame.rename(
        columns={"cliente": "Cliente", "produto": "Peça", "quantidade": "Quantidade", "valor": "Valor"}
    )
    grade_next(frame, "Produtos vendidos por cliente", {"Valor"})


def tela_ranking(por_valor: bool, titulo: str | None = None) -> None:
    if not titulo:
        titulo = "Ranking de produtos ($)" if por_valor else "Ranking de produtos (qtde)"
    st.subheader(titulo)
    ordem = "valor" if por_valor else "quantidade"
    frame = query(
        f"""
        SELECT v.produto, MAX(v.marca) AS marca,
               ROUND(SUM(COALESCE(v.quantidade, 0))::numeric, 3) AS quantidade,
               ROUND(SUM(COALESCE(v.quantidade, 0) * COALESCE(v.preco, 0))::numeric, 2) AS valor
        FROM next_venda_item v
        WHERE trim(COALESCE(v.produto, '')) <> ''
        GROUP BY v.produto
        ORDER BY {ordem} DESC
        LIMIT 100
        """
    )
    frame = frame.rename(
        columns={"produto": "Peça", "marca": "Marca", "quantidade": "Quantidade", "valor": "Valor"}
    )
    grade_next(frame, titulo, {"Valor"})


def tela_sem_relatorio() -> None:
    rotulo = str(st.session_state.get("tela_next_rotulo") or "Relatório")
    nome = rotulo.split("·")[-1].strip()
    st.info(
        "Este item existe no menu do NeXT. A exportação que alimenta o painel não trouxe esse relatório.",
        title=nome,
    )


def mostrar_tela_next(codigo: str) -> None:
    if codigo.startswith("sem:"):
        tela_sem_relatorio()
    elif codigo == "clientes_cad":
        tela_pessoas("cliente")
    elif codigo == "fornecedores":
        tela_pessoas("fornecedor")
    elif codigo == "produtos":
        tela_produtos(False)
    elif codigo == "reposicao":
        tela_produtos(True)
    elif codigo == "estoque":
        tela_produtos(False)
    elif codigo == "servicos":
        tela_servicos()
    elif codigo == "os_abertas":
        tela_os_abertas()
    elif codigo == "vendas_cliente":
        tela_vendas_cliente("valor", "Vendas por cliente")
    elif codigo == "vendas_valor":
        tela_vendas_cliente("valor", "Vendas por cliente ($)")
    elif codigo == "vendas_qtde":
        tela_vendas_cliente("quantidade", "Vendas por cliente (qtde)")
    elif codigo == "vendas_produto":
        tela_vendas_produto()
    elif codigo == "vendidos_produto":
        tela_ranking(True, "Produtos vendidos por produto")
    elif codigo == "ranking_qtd":
        tela_ranking(False)
    elif codigo == "ranking_valor":
        tela_ranking(True)
    elif codigo in {chave for chave, _rotulo in DOC_CRUZ}:
        painel_cruzamento(mostrar_menu=False)
    elif codigo in {"receber", "pagar"}:
        painel_contas_next()
    elif codigo == "caixa_despesa":
        tela_caixa("despesa")
    elif codigo == "caixa_receita":
        tela_caixa("receita")
    elif codigo == "cobranca":
        clientes_next()
    elif codigo == "usuarios":
        aba_usuarios()
    elif codigo == "log":
        aba_log()
    elif codigo == "origem":
        st.subheader("Origem da importação")
        origem_next()
    else:
        visao_next()


def tela_pv() -> None:
    usuario = st.session_state.usuario
    garantir_next()
    cabecalho_modulo()
    periodo = query("SELECT MIN(vencimento), MAX(vencimento) FROM next_lancamento")
    legenda = None
    if not periodo.empty and periodo.iat[0, 0]:
        legenda = f"Vencimentos de {data_br(periodo.iat[0, 0])} a {data_br(periodo.iat[0, 1])}"
    lateral_modulo(
        usuario,
        "Painel do Next, com os menus do sistema. As baixas feitas aqui permanecem neste banco.",
        legenda,
    )
    menu_next(usuario)
    mostrar_tela_next(str(st.session_state.get("tela_next") or "visao"))
    barra_rolagem_superior()
    publicar_pagina()




def menu_principal(abas: list[str], chave: str = "aba") -> None:
    ativa = st.session_state.get(chave)
    if ativa not in abas:
        ativa = abas[0]
        st.session_state[chave] = ativa
    chave_ativa = CHAVES_MENU[ativa]
    st.html(
        f"""
        <style>
        [data-testid="stMain"] h1 {{
          text-align: center;
          margin-bottom: 0.15rem;
        }}
        .st-key-menu_navegacao,
        .st-key-menu_navegacao[data-testid="stHorizontalBlock"] {{
          width: 100%;
          flex-wrap: wrap !important;
          justify-content: flex-start !important;
        }}
        .st-key-menu_navegacao {{
          position: sticky;
          top: 0.35rem;
          z-index: 40;
          background: #f3f6f4;
          border: 1px solid #c5d7ce;
          border-radius: 10px;
          padding: 0.2rem 0.45rem 0.35rem;
        }}
        .st-key-menu_navegacao button {{
          min-height: 44px !important;
        }}
        .st-key-menu_navegacao .st-key-{chave_ativa} button,
        .st-key-menu_navegacao .st-key-{chave_ativa} button:hover {{
          background-color: #c4a35a !important;
          color: #1a2e28 !important;
          border-color: #a8883e !important;
        }}
        </style>
        """
    )
    with st.container(
        key="menu_navegacao",
        horizontal=True,
        horizontal_alignment="center",
        vertical_alignment="center",
        gap="small",
    ):
        for nome in abas:
            if st.button(nome, key=CHAVES_MENU[nome], type="primary" if nome == ativa else "tertiary"):
                if nome != ativa:
                    st.session_state[chave] = nome
                    st.rerun()


def main() -> None:
    st.set_page_config(
        page_title=TITULO,
        page_icon=str(LOGO),
        layout="wide",
        initial_sidebar_state="auto",
    )
    estilo_responsivo()
    esconder_gerenciar()
    try:
        with engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        garantir_usuarios()
    except Exception as exc:
        st.title(TITULO)
        st.error(f"Não foi possível conectar ao Supabase. {exc}")
        st.stop()
    if "usuario" in st.session_state and not renovar_atividade():
        encerrar_sessao()
    if "usuario" in st.session_state:
        agora = datetime.now().timestamp()
        if st.session_state.get("usuario_verificado_em", 0) + 30 <= agora:
            usuario = usuario_sessao(int(st.session_state.usuario["id"]))
            st.session_state.usuario_verificado_em = agora
            if usuario is None:
                desconectar_sessao()
                _apagar_sessao_duravel()
                st.session_state.encerrar_cookie = True
                st.session_state.pop("usuario", None)
                st.session_state.pop("token_sessao", None)
            else:
                st.session_state.usuario = usuario
    if "usuario" not in st.session_state:
        restaurar_sessao_duravel()
    if "usuario" not in st.session_state:
        tela_acesso()
        return
    restaurar_pagina()
    manter_cookie_sessao()
    pulso_presenca()
    if st.session_state.usuario.get("trocar_senha"):
        tela_trocar_senha()
        return
    usuario = st.session_state.usuario
    modulo = st.session_state.get("modulo")
    if modulo == "pv":
        tela_pv()
        return
    if modulo != "os":
        tela_modulos()
        return
    cabecalho_modulo()
    if "aba" not in st.session_state:
        st.session_state.aba = ABA_GERAL
    if "financeiro_aberto" not in st.session_state:
        st.session_state.financeiro_aberto = False
    st.session_state.setdefault("fin_termo", "")
    st.session_state.setdefault("fin_os_perguntar", None)
    st.session_state.setdefault("fin_os_aberta", None)
    st.session_state.setdefault("fin_origem", "abertas")
    st.session_state.setdefault("historico_aberto", False)
    st.session_state.setdefault("historico_termo", "")
    st.session_state.setdefault("cli_cliente", None)
    st.session_state.setdefault("cli_nome", None)
    st.session_state.setdefault("cli_os", None)
    st.session_state.setdefault("cli_os_aberta", None)

    periodo = query("SELECT MIN(data_entrada), MAX(data_entrada) FROM oficina_os")
    legenda = None
    if not periodo.empty and periodo.iat[0, 0]:
        legenda = f"Entradas de {periodo.iat[0, 0]} a {periodo.iat[0, 1]}"
    lateral_modulo(
        usuario,
        "Histórico da Oficina Integrada. As baixas das contas em aberto são gravadas neste banco.",
        legenda,
    )

    abas = list(ABAS)
    if usuario["administrador"]:
        abas.append(ABA_USUARIOS)
        abas.append(ABA_LOG)
    if st.session_state.get("aba") not in abas:
        st.session_state.aba = ABA_GERAL
    menu_principal(abas)
    aba = st.session_state.aba
    if aba == ABA_OS:
        aba_os()
    elif aba == ABA_DOSSIE:
        aba_dossie_placa()
    elif aba == ABA_FIN:
        aba_financeiro()
    elif aba == ABA_CLI:
        aba_clientes()
    elif aba == ABA_NF:
        aba_nfse()
    elif aba == ABA_USUARIOS:
        aba_usuarios()
    elif aba == ABA_LOG:
        aba_log()
    else:
        visao_geral()
    barra_rolagem_superior()
    publicar_pagina()


main()
