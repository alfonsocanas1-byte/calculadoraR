from datetime import date
import streamlit as st
from supabase import Client


def mostrar_usuarios(supabase: Client | None) -> None:
    st.header("Usuarios sistema")
    st.subheader("Agregar usuario")
    st.markdown("---")

    if supabase is None:
        st.warning(
            "No hay conexión activa con Supabase. Revisa `SUPABASE_URL` y "
            "`SUPABASE_KEY` en los Secrets antes de guardar registros."
        )

    with st.form("form_agregar_usuario", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nombre = st.text_input("Nombre")
            celular = st.text_input("Celular")
        with col2:
            apellido = st.text_input("Apellido")
            inicio_convenio = st.date_input("Inicio convenio", value=date.today())

        direccion = st.text_input("Dirección")
        btn_guardar = st.form_submit_button("Guardar usuario")

        if btn_guardar:
            nombre_limpio = nombre.strip()
            apellido_limpio = apellido.strip()
            celular_limpio = celular.strip()
            direccion_limpio = direccion.strip()

            if not all([nombre_limpio, apellido_limpio, celular_limpio, direccion_limpio]):
                st.error("Completa nombre, apellido, celular y dirección.")
                return

            if supabase is None:
                st.error("No se pudo guardar: Supabase no está inicializado.")
                return

            payload = {
                "nombre": nombre_limpio,
                "apellido": apellido_limpio,
                "celular": celular_limpio,
                "direccion": direccion_limpio,
                "inicio_convenio": inicio_convenio.isoformat(),
            }

            try:
                supabase.table("usuarios_sistema").insert(payload).execute()
                st.success("Usuario agregado correctamente.")
            except Exception as exc:
                st.error(f"Error al guardar en Supabase: {exc}")