import streamlit as st
from supabase import create_client, Client

# Configuración inicial de la página
st.set_page_config(
    page_title="Calculadora de Daniel",
    page_icon="🧮",
    layout="wide"
)

# ---------------------------------------------------------
# CONEXIÓN A SUPABASE
# En GitHub/Streamlit Cloud guarda SUPABASE_URL y SUPABASE_KEY
# en los Secrets (.streamlit/secrets.toml)
# ---------------------------------------------------------
@st.cache_resource
def init_supabase() -> Client | None:
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception:
        return None

supabase = init_supabase()

# ---------------------------------------------------------
# GESTIÓN DE ESTADO DE SESIÓN
# ---------------------------------------------------------
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
if "usuario_actual" not in st.session_state:
    st.session_state.usuario_actual = None

# ---------------------------------------------------------
# PANTALLA DE LOGIN (LOBBY)
# ---------------------------------------------------------
def pantalla_login():
    st.title("Bienvenido a calculadora de Daniel")
    st.markdown("---")

    # Aviso con credenciales explícitas
    st.info(
        "**Credenciales de acceso:**\n\n"
        "* **Usuario:** `danielr`\n"
        "* **Contraseña:** `inicioprograma2026`"
    )

    with st.form("form_login"):
        usuario = st.text_input("Usuario")
        contrasena = st.text_input("Contraseña", type="password")
        btn_ingresar = st.form_submit_button("Ingresar")

        if btn_ingresar:
            if usuario == "danielr" and contrasena == "inicioprograma2026":
                st.session_state.autenticado = True
                st.session_state.usuario_actual = usuario
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos. Verifica los datos del aviso.")

# ---------------------------------------------------------
# APLICACIÓN PRINCIPAL (MENÚ IZQUIERDO)
# ---------------------------------------------------------
def app_principal():
    with st.sidebar:
        st.title("Calculadora de Daniel")
        st.write(f"Sesión activa: **{st.session_state.usuario_actual}**")
        st.markdown("---")

        # Ventanas / Opciones en la parte izquierda
        opcion = st.radio(
            "Menú de navegación",
            ["Usuarios sistema", "Cerrar sesión"],
            label_visibility="collapsed"
        )

    # Lógica de navegación
    if opcion == "Usuarios sistema":
        try:
            # Importa y ejecuta el módulo usuarioscalculadorar.py
            import usuarioscalculadorar
            if hasattr(usuarioscalculadorar, "mostrar_usuarios"):
                usuarioscalculadorar.mostrar_usuarios(supabase)
        except ModuleNotFoundError:
            st.warning(
                "El archivo **`usuarioscalculadorar.py`** aún no se ha creado en el repositorio."
            )
            st.info(
                "Una vez que creemos `usuarioscalculadorar.py` en la misma carpeta que "
                "`calculadorar.py`, esta ventana lo cargará automáticamente."
            )
        except Exception as e:
            st.error(f"Error al cargar usuarioscalculadorar.py: {e}")

    elif opcion == "Cerrar sesión":
        st.session_state.autenticado = False
        st.session_state.usuario_actual = None
        st.rerun()

# ---------------------------------------------------------
# PUNTO DE ENTRADA
# ---------------------------------------------------------
if not st.session_state.autenticado:
    pantalla_login()
else:
    app_principal()




