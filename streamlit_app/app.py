from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------- Configurações ----------------
# CSV ao lado do app.py, seja qual for a pasta de onde o script for executado
ARQUIVO_CSV = Path(__file__).parent / "pacientes.csv"
COLUNAS = ["timestamp", "nome", "idade", "convenio", "prioridade", "motivo"]
CONVENIOS = ["Particular", "Unimed", "Bradesco Saúde", "SulAmérica", "Outro"]
FUSO_BR = timezone(timedelta(hours=-3), "BRT")  # o servidor da nuvem usa UTC

st.set_page_config(page_title="Cadastro de Pacientes", page_icon="🏥", layout="centered")


# ---------------- Funções ----------------
def salvar_no_csv(linha: dict) -> None:
    """Acrescenta uma linha ao CSV e cria o arquivo com cabeçalho na primeira vez."""
    existe = ARQUIVO_CSV.exists()
    pd.DataFrame([linha], columns=COLUNAS).to_csv(
        ARQUIVO_CSV, mode="a", header=not existe, index=False, encoding="utf-8"
    )


# ---------------- Estado da sessão ----------------
if "pacientes" not in st.session_state:
    st.session_state.pacientes = []  # lista de dicionários, um por paciente


# ---------------- Interface ----------------
st.markdown(
    """
    <div style="text-align:center; padding:10px;">
        <h2 style="color:#4f46e5; margin-bottom:4px;">🏥 Cadastro de Pacientes</h2>
        <p style="color:#6b7280;">Recepção do consultório</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("cadastro", clear_on_submit=True):
    nome = st.text_input("Nome do paciente*", placeholder="Maria Souza")
    idade = st.number_input("Idade*", min_value=0, max_value=120, step=1)
    convenio = st.selectbox("Convênio", CONVENIOS)
    prioridade = st.slider("Prioridade do atendimento (5 = urgente)", 1, 5, value=1)
    motivo = st.text_area("Motivo da consulta / observações")
    enviado = st.form_submit_button("Cadastrar", type="primary")

# ---------------- Lógica de cadastro ----------------
if enviado:
    nome = nome.strip()
    if not nome:
        st.error("❌ O nome do paciente é obrigatório!")
    else:
        linha = {
            "timestamp": datetime.now(FUSO_BR).strftime("%Y-%m-%d %H:%M:%S"),
            "nome": nome,
            "idade": int(idade),
            "convenio": convenio,
            "prioridade": int(prioridade),
            "motivo": motivo.strip(),
        }
        st.session_state.pacientes.append(linha)  # 1) guarda na sessão
        try:
            salvar_no_csv(linha)                  # 2) grava no disco
            st.success(f"✅ Paciente {nome} cadastrado com sucesso!")
        except OSError as e:
            st.warning(
                f"⚠️ Paciente registrado na sessão, mas não consegui gravar no disco ({e}). "
                "Use o botão de download para não perder os dados."
            )

# ---------------- Tabela e exportação ----------------
df = pd.DataFrame(st.session_state.pacientes, columns=COLUNAS)

st.subheader("📋 Últimos pacientes cadastrados")
if df.empty:
    st.info("Nenhum paciente cadastrado nesta sessão.")
else:
    st.dataframe(df.tail(5), hide_index=True)
st.caption(f"Total nesta sessão: {len(df)} paciente(s)")

st.download_button(
    "📥 Baixar CSV",
    data=df.to_csv(index=False).encode("utf-8-sig"),  # o BOM faz o Excel mostrar os acentos certos
    file_name="pacientes.csv",
    mime="text/csv",
    disabled=df.empty,
)