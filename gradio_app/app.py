import os
from datetime import datetime

import gradio as gr
import pandas as pd

ARQUIVO_CSV = "pacientes.csv"
COLUNAS = ["timestamp", "nome", "idade", "convenio", "prioridade", "motivo"]
CONVENIOS = ["Particular", "Unimed", "Bradesco Saúde", "SulAmérica", "Outro"]


class CadastroPacientes:
    def __init__(self, arquivo: str = ARQUIVO_CSV):
        self.arquivo = arquivo
        # Cria o CSV com cabeçalho na primeira execução
        if not os.path.exists(self.arquivo):
            pd.DataFrame(columns=COLUNAS).to_csv(self.arquivo, index=False, encoding="utf-8")

    def ultimos(self, n: int = 5) -> pd.DataFrame:
        try:
            return pd.read_csv(self.arquivo, encoding="utf-8").tail(n)
        except Exception:
            return pd.DataFrame(columns=COLUNAS)

    def cadastrar(self, nome, idade, convenio, prioridade, motivo):
        nome = (nome or "").strip()
        if not nome:
            return "❌ O nome do paciente é obrigatório!", self.ultimos()
        if idade is None or not (0 <= idade <= 120):
            return "❌ Informe uma idade válida (0 a 120).", self.ultimos()

        linha = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "nome": nome,
            "idade": int(idade),
            "convenio": convenio or "Particular",
            "prioridade": int(prioridade),
            "motivo": (motivo or "").strip(),
        }
        try:
            pd.DataFrame([linha], columns=COLUNAS).to_csv(
                self.arquivo, mode="a", index=False, encoding="utf-8",
                header=not os.path.exists(self.arquivo),  # caso o arquivo tenha sido apagado
            )
        except Exception as e:
            return f"❌ Erro ao salvar: {e}", self.ultimos()

        return f"✅ Paciente {nome} cadastrado com sucesso!", self.ultimos()


sistema = CadastroPacientes()

with gr.Blocks(title="Cadastro de Pacientes") as demo:
    gr.HTML("""
    <div style="text-align:center; padding:10px;">
        <h2 style="color:#4f46e5; margin-bottom:4px;">🏥 Cadastro de Pacientes</h2>
        <p style="color:#6b7280;">Recepção do consultório</p>
    </div>
    """)

    # Coluna única: componentes empilhados, bom para celular
    nome = gr.Textbox(label="Nome do paciente*", placeholder="Maria Souza")
    idade = gr.Number(label="Idade*", minimum=0, maximum=120, precision=0)  # precision=0 -> int
    convenio = gr.Dropdown(CONVENIOS, value="Particular", label="Convênio")
    prioridade = gr.Slider(1, 5, value=1, step=1, label="Prioridade do atendimento (5 = urgente)")
    motivo = gr.Textbox(label="Motivo da consulta / observações", lines=3)

    botao = gr.Button("Cadastrar", variant="primary")
    status = gr.Textbox(label="Status", interactive=False)
    tabela = gr.Dataframe(label="Últimos pacientes cadastrados", interactive=False)

    botao.click(
        fn=sistema.cadastrar,
        inputs=[nome, idade, convenio, prioridade, motivo],
        outputs=[status, tabela],
    )
    demo.load(fn=sistema.ultimos, outputs=tabela)  # mostra a tabela ao abrir

if __name__ == "__main__":
    demo.launch(share=True)  # share=True gera link público temporário (teste no celular)