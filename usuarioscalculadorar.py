from datetime import date
import streamlit as st
from supabase import Client, create_client


def _obtener_cliente(supabase: Client | None) -> Client | None:
    if supabase is not None:
        return supabase
    try:
        url = str(st.secrets["SUPABASE_URL"]).strip()
        key = str(st.secrets["SUPABASE_KEY"]).strip()
        return create_client(url, key)
    except Exception:
        return None


def mostrar_usuarios(supabase: Client | None) -> None:
    st.header("Usuarios sistema")
    st.subheader("Agregar usuario")
    st.markdown("---")

    cliente = _obtener_cliente(supabase)

    with st.form("form_agregar_usuario", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nombre = st.text_input("Nombre")
            celular = st.text_input("Celular")
            alias = st.text_input("Alias")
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
            alias_limpio = alias.strip()

            if not all([nombre_limpio, apellido_limpio, celular_limpio, direccion_limpio]):
                st.error("Completa nombre, apellido, celular y dirección.")
                return

            if not celular_limpio.isdigit():
                st.error("El campo Celular debe contener solo números.")
                return

            if cliente is None:
                st.error("No hay conexión con Supabase.")
                return

            payload = {
                "nombre": nombre_limpio,
                "apellido": apellido_limpio,
                "celular": int(celular_limpio),
                "direccion": direccion_limpio,
                "inicio convenio": inicio_convenio.isoformat(),
                "alias": alias_limpio or None,
            }

            try:
                cliente.table("usuarioscalculadorar").insert(payload).execute()
                st.success("Usuario agregado correctamente.")
                st.rerun()
            except Exception as exc:
                st.error(f"Error al guardar: {exc}")

    st.subheader("Usuarios registrados")
    st.markdown("---")

    if cliente is None:
        return

    try:
        respuesta = cliente.table("usuarioscalculadorar").select("*").execute()
        datos = respuesta.data or []
        if datos:
            st.dataframe(datos, use_container_width=True, hide_index=True)
        else:
            st.caption("Sin registros en usuarioscalculadorar.")
    except Exception as exc:
        st.error(f"Error al consultar la tabla: {exc}")