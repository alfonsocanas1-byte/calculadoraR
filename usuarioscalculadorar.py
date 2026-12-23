from datetime import date
import streamlit as st
from supabase import Client, create_client


def _interpretar_error_permisos(exc: Exception) -> str:
    texto = str(exc).lower()
    if (
        "row-level security" in texto
        or "permission denied" in texto
        or "42501" in texto
        or "new row violates" in texto
    ):
        return (
            "Posible bloqueo por permisos o RLS en Supabase: revisa las políticas "
            "(SELECT / INSERT) de la tabla `usuarioscalculadorar` o si desactivaste "
            "un permiso necesario para la clave configurada."
        )
    return ""


def mostrar_diagnostico_supabase(supabase: Client | None) -> Client | None:
    st.subheader("Diagnóstico de conexión")

    try:
        claves_disponibles = list(st.secrets.keys())
    except Exception as exc:
        st.error(f"No se pudo leer `st.secrets`: {type(exc).__name__}: {exc}")
        return None

    tiene_url = "SUPABASE_URL" in st.secrets
    tiene_key = "SUPABASE_KEY" in st.secrets

    if not tiene_url or not tiene_key:
        st.error(
            "Faltan claves en `st.secrets`.\n\n"
            f"* `SUPABASE_URL` presente: **{tiene_url}**\n"
            f"* `SUPABASE_KEY` presente: **{tiene_key}**\n"
            f"* Claves encontradas: `{claves_disponibles}`"
        )
        return None

    url = str(st.secrets["SUPABASE_URL"])
    key = str(st.secrets["SUPABASE_KEY"])

    problemas_formato = []
    if url != url.strip() or "\n" in url:
        problemas_formato.append("`SUPABASE_URL` tiene espacios o saltos de línea.")
    if not url.strip().startswith("https://"):
        problemas_formato.append("`SUPABASE_URL` debería empezar por `https://`.")
    if key != key.strip() or "\n" in key:
        problemas_formato.append("`SUPABASE_KEY` tiene espacios o saltos de línea.")
    if len(key.strip()) < 20:
        problemas_formato.append(
            f"`SUPABASE_KEY` parece muy corta ({len(key.strip())} caracteres)."
        )

    if problemas_formato:
        st.warning(
            "Posibles problemas en el formato de Secrets:\n\n- "
            + "\n- ".join(problemas_formato)
        )

    prefijo_key = key.strip()[:16] + "..." if len(key.strip()) > 16 else key.strip()
    st.info(
        f"**URL detectada:** `{url.strip()}`\n\n"
        f"**Prefijo de KEY:** `{prefijo_key}` (longitud: {len(key.strip())})"
    )

    cliente = supabase
    if cliente is None:
        st.warning(
            "`calculadorar.py` recibió `supabase = None`. Probando conexión directa..."
        )
        try:
            cliente = create_client(url.strip(), key.strip())
            st.success("`create_client()` funcionó al reintentar.")
        except Exception as exc:
            st.error(
                f"Error al crear cliente de Supabase: **{type(exc).__name__}**: {exc}"
            )
            return None

    try:
        cliente.table("usuarioscalculadorar").select("id").limit(1).execute()
        st.success(
            "Conexión OK: la tabla `usuarioscalculadorar` responde correctamente."
        )
    except Exception as exc:
        pista = _interpretar_error_permisos(exc)
        st.error(
            "El cliente se creó, pero **falló la consulta a la tabla `usuarioscalculadorar`**:\n\n"
            f"**{type(exc).__name__}**: {exc}"
        )
        if pista:
            st.warning(pista)
        st.caption(
            "Revisa si la tabla existe, si la `SUPABASE_KEY` es la Publishable key completa "
            "o si Row Level Security (RLS) está bloqueando el acceso."
        )

    return cliente


def mostrar_usuarios(supabase: Client | None) -> None:
    st.header("Usuarios sistema")

    with st.expander("Estado de conexión con Supabase", expanded=True):
        supabase_activo = mostrar_diagnostico_supabase(supabase)

    st.subheader("Agregar usuario")
    st.markdown("---")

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

            if not all(
                [nombre_limpio, apellido_limpio, celular_limpio, direccion_limpio]
            ):
                st.error("Completa nombre, apellido, celular y dirección.")
                return

            if supabase_activo is None:
                st.error(
                    "No se pudo guardar: Supabase no está inicializado "
                    "(revisa el diagnóstico arriba)."
                )
                return

            celular_valor: int | str = celular_limpio
            if celular_limpio.isdigit():
                celular_valor = int(celular_limpio)

            payload = {
                "nombre": nombre_limpio,
                "apellido": apellido_limpio,
                "celular": celular_valor,
                "direccion": direccion_limpio,
                "inicio convenio": inicio_convenio.isoformat(),
                "alias": alias_limpio or None,
            }

            try:
                supabase_activo.table("usuarioscalculadorar").insert(payload).execute()
                st.success("Usuario agregado correctamente.")
            except Exception as exc:
                pista = _interpretar_error_permisos(exc)
                st.error(
                    f"Error al guardar en Supabase (**{type(exc).__name__}**): {exc}"
                )
                if pista:
                    st.warning(pista)