import streamlit as st
import pandas as pd
import numpy as np
import segno  # Nova biblioteca para o QR Code
from io import BytesIO

# Para rodar este código: streamlit run app_biofisica.py

# Configuração de Layout Dashboard
st.set_page_config(page_title="BioFísica Dashboard", page_icon="📈", layout="wide")


# Função para gerar o QR Code em formato de imagem para o Streamlit
def gerar_qr_code(url):
    qr = segno.make_qr(url)
    buffer = BytesIO()
    qr.save(buffer, kind='png', scale=10)
    return buffer.getvalue()


if 'calculado' not in st.session_state:
    st.session_state.calculado = False


def resetar():
    for key in st.session_state.keys():
        del st.session_state[key]
    st.rerun()


st.title("🏃 Dashboard BioFísico: Energia e Trabalho Mecânico")
st.markdown(f"**Professor Responsável:** Renato Santos | **Disciplina:** Física | **Turma:** 1003")

# --- SIDEBAR ---
with st.sidebar:
    st.header("👤 Perfil do Aluno")
    nome = st.text_input("Nome:", value="")
    peso = st.number_input("Peso (kg):", min_value=0.0, value=0.0, step=0.1)
    altura = st.number_input("Altura (m):", min_value=0.0, value=0.0, step=0.01)
    idade = st.number_input("Idade:", min_value=0, value=0)

    st.markdown("---")
    if st.button("🚀 Calcular"):
        if peso > 0 and altura > 0:
            st.session_state.calculado = True
        else:
            st.error("Por favor, preencha Peso e Altura!")

    st.button("♻️ Reiniciar Sistema", on_click=resetar)

    # --- NOVO BLOCO: GERADOR DE QR CODE ---
    st.markdown("---")
    st.subheader("📲 Compartilhar App")
    url_app = "https://biofisica-energia-imc.streamlit.app"
    imagem_qr = gerar_qr_code(url_app)
    st.image(imagem_qr, caption="Aponte a câmera para acessar em outro dispositivo")

if st.session_state.calculado:
    # --- LÓGICA DE FÍSICA ---
    imc = peso / (altura ** 2)
    tmb_kcal = (10 * peso) + (6.25 * (altura * 100)) - (5 * idade) + 5
    energia_joules_basal = tmb_kcal * 4184
    eficiencia = 0.25
    g = 9.8
    forca_peso = peso * g

    # --- PAINEL SUPERIOR: SAÚDE ---
    col1, col2 = st.columns([1, 1.2])
    with col1:
        st.subheader("📋 Classificação de Saúde")
        data_imc = {
            "Classificação": ["Abaixo do peso", "Peso Ideal", "Sobrepeso", "Obesidade I", "Obesidade II",
                              "Obesidade III"],
            "Intervalo": ["< 18.5", "18.5 - 24.9", "25.0 - 29.9", "30.0 - 34.9", "35.0 - 39.9", "> 40.0"]
        }
        st.table(pd.DataFrame(data_imc))

        if imc < 18.5:
            status = "Abaixo do peso"
        elif imc < 25:
            status = "Peso Ideal"
        elif imc < 30:
            status = "Sobrepeso"
        else:
            status = "Obesidade"
        st.info(f"O IMC atual é **{imc:.2f} ({status})**.")

    with col2:
        st.subheader("📊 Espectro de IMC")
        st.write("💡 *Dica: Tente manter seu pico azul dentro da zona verde.*")
        x = np.linspace(10, 50, 100)
        y_espectro = np.exp(-(x - 25) ** 2 / (2 * 5 ** 2)) * 50
        y_usuario = np.exp(-(x - imc) ** 2 / (2 * 1 ** 2)) * 60
        st.area_chart(pd.DataFrame({'IMC': x, 'Referência': y_espectro, 'Você': y_usuario}).set_index('IMC'),
                      color=["#77dd77", "#4682b4"])

    # --- 1. ANÁLISE DE CONSUMO ---
    st.markdown("---")
    st.subheader("🍔 1. Análise de Consumo Extra")
    alimentos_dict = {
        "Nenhum": 0, "Chocolate (barra 100g)": 540, "Hambúrguer": 450,
        "Pizza (fatia)": 300, "Biscoito Recheado (unidade)": 65,
        "Refrigerante (lata)": 150, "Batata Frita (porção)": 400, "Sorvete (bola)": 200
    }
    c_alim1, c_alim2 = st.columns(2)
    with c_alim1:
        itens = st.multiselect("O que você consumiu?", list(alimentos_dict.keys()))
        kcal_final = sum(alimentos_dict[item] for item in itens)
        joules_alimento = kcal_final * 4184
    with c_alim2:
        if kcal_final > 0:
            st.metric("Total Ingerido", f"{kcal_final} Kcal")
            st.success(
                f"💡 Essa energia manteria uma lâmpada LED de 10W acesa por **{(joules_alimento / 10) / 3600:.1f} horas**!")

    # --- 2. MEDIÇÕES DA ESCOLA ---
    st.markdown("---")
    st.subheader("📏 2. Medições da Nossa Escola")
    c_med1, c_med2 = st.columns(2)
    with c_med1:
        local = st.selectbox("Local medido:",
                             ["Escada da Escola", "Pátio Central", "Quadra Poliesportiva", "Corredor Principal"])
        if local == "Escada da Escola":
            n_degraus = st.number_input("Total de degraus:", value=0)
            h_degrau = st.number_input("Altura do degrau (m):", value=0.0, format="%.2f")
            dist_total_local = n_degraus * h_degrau
        else:
            dist_total_local = st.number_input(f"Comprimento do(a) {local} (m):", value=0.0)
    with c_med2:
        st.info(f"Dimensão do trajeto: **{dist_total_local:.2f} metros**.")

    # --- BLOCO TMB ---
    st.markdown("---")
    with st.expander("🔋 O que é a Taxa Metabólica Basal (TMB)? Clique para entender"):
        st.markdown(f"""
        A sua **TMB é de {tmb_kcal:,.0f} kcal**. 

        Imagine que o seu corpo é um carro parado no sinal com o motor ligado. Ele consome combustível apenas para não 'morrer'. 
        Na Física e na Biologia, a TMB funciona exatamente assim:
        * **Coração:** Energia para bombear sangue.
        * **Cérebro:** Energia para processar informações.
        * **Pulmões:** Energia para você respirar.

        Ou seja, essa é a energia que você queima **apenas para continuar vivo**, mesmo sem fazer esforço algum.
        """)

    # --- 3. DESAFIO FINAL ---
    st.markdown("---")
    st.subheader("🎯 3. O Desafio de Campo")

    fator_esforco = 1.0 if local == "Escada da Escola" else 0.1
    trabalho_necessario = joules_alimento * eficiencia
    divisor = (forca_peso * fator_esforco * dist_total_local)
    vezes = trabalho_necessario / divisor if divisor > 0 else 0

    if kcal_final > 0:
        st.warning(f"👉 Para queimar esse consumo, você precisa repetir esse trajeto **{int(vezes):,} vezes**!")

        st.markdown("---")
        st.subheader("🎓 Por que esse número é tão alto?")
        st.write(
            f"1. **Eficiência Muscular ({eficiencia * 100}%):** Seu corpo é uma máquina térmica. Apenas 1/4 da energia vira movimento, o resto vira calor.")

        if local == "Escada da Escola":
            st.write(
                f"2. **Trabalho contra a Gravidade:** Ao subir, você está convertendo energia química em **Energia Potencial Gravitacional**. É necessário vencer seu peso de {peso}kg a cada degrau.")
        else:
            st.write(
                f"2. **Trabalho em Plano Horizontal:** No(a) {local.lower()}, você não sobe, mas precisa de força para vencer a inércia e o atrito a cada passo. O corpo consome energia para sustentar o peso de {peso}kg e gerar propulsão horizontal.")
    else:
        st.write("Selecione os alimentos para calcular o desafio.")

    st.caption(f"Configurações: Eficiência Muscular {eficiencia * 100}% | Gravidade {g}m/s².")

else:
    st.info("Aguardando entrada de dados no menu lateral para iniciar o dashboard...")
