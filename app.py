import streamlit as st
from groq import Groq

st.set_page_config(page_title="El chat de IA de Martina", page_icon="🤖", layout="centered")

MODELOS = ['llama-3.1-8b-instant', 'llama-3.3-70b-versatile', 'deepseek-r1-distill-llama-70b']



def crear_usuario_groq():
    clave_secreta = st.secrets["CLAVE_API"]
    return Groq(api_key=clave_secreta)


def configurar_modelo(cliente, modelo, mensajeDeEntrada):
    return cliente.chat.completions.create(
        model=modelo,
        messages=[{"role": "user", "content": mensajeDeEntrada}],
        stream=True
    )


def inicializar_estado():
    if "mensajes" not in st.session_state:
        st.session_state.mensajes = []


def actualizar_historial(rol, contenido, avatar):
    st.session_state.mensajes.append({
        "role": rol,
        "content": contenido,
        "avatar": avatar
    })


def mostrar_historial():
    for mensaje in st.session_state.mensajes:
        with st.chat_message(mensaje["role"], avatar=mensaje["avatar"]):
            st.markdown(mensaje["content"])


def area_chat():
    contenedor = st.container(height=400, border=True)
    with contenedor:
        mostrar_historial()


def generar_respuesta(chat_completo):
    respuesta = ""
    for fragmento in chat_completo:
        if (fragmento.choices
            and fragmento.choices[0].delta
            and fragmento.choices[0].delta.content):

            nuevo = fragmento.choices[0].delta.content
            respuesta += nuevo
            yield nuevo


def main():

    st.sidebar.title("Configuración de la IA")
    modelo = st.sidebar.selectbox("Elegí un Modelo", options=MODELOS, index=0)

    st.title("La Primera Aplicación con Streamlit de Martina")

    nombre = st.text_input("¿Cuál es tu nombre?")
    if st.button("Saludar"):
        st.write(f"¡Hola, {nombre}! Gracias por venir a Talento Tech.")

    st.title("El chat de IA de Martina")

    cliente = crear_usuario_groq()
    inicializar_estado()

    area_chat()

    mensaje = st.chat_input("Escribí tu mensaje:")

    if mensaje:
        actualizar_historial("user", mensaje, "🧑‍💻")

        chat_completo = configurar_modelo(cliente, modelo, mensaje)

        with st.chat_message("assistant"):
            respuesta_final = st.write_stream(generar_respuesta(chat_completo))

        actualizar_historial("assistant", respuesta_final, "🤖")

        st.rerun()

if __name__ == "__main__":
    main()


