import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Lista de Tareas", page_icon="✅", layout="centered")

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* App background */
    .stApp { background: #f0f2f6; }

    /* Main card */
    .main-card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
    }

    /* Task row */
    .task-row {
        display: flex;
        align-items: center;
        padding: 0.75rem 1rem;
        border-radius: 10px;
        margin-bottom: 0.5rem;
        background: #f8f9fa;
        border-left: 4px solid #6c63ff;
        transition: all 0.2s;
    }
    .task-row.done {
        border-left-color: #28a745;
        opacity: 0.7;
    }
    .task-text {
        flex: 1;
        font-size: 1rem;
        color: #333;
    }
    .task-text.done {
        text-decoration: line-through;
        color: #999;
    }

    /* Counters */
    .counter-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
    }
    .badge-total   { background:#e8e8f0; color:#6c63ff; }
    .badge-pending { background:#fff3cd; color:#856404; }
    .badge-done    { background:#d4edda; color:#155724; }

    /* Hide Streamlit branding */
    #MainMenu, footer { visibility: hidden; }

    /* Filter radio spacing */
    div[data-testid="stHorizontalBlock"] > div { gap: 0.5rem; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
# tasks: list of dicts  { "text": str, "done": bool }
if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {"text": "Aprender Streamlit", "done": True},
        {"text": "Construir una app de tareas", "done": False},
        {"text": "Desplegar en producción", "done": False},
    ]

# ── Helpers ───────────────────────────────────────────────────────────────────
def add_task(text: str):
    text = text.strip()
    if text:
        st.session_state.tasks.append({"text": text, "done": False})

def toggle_task(index: int):
    st.session_state.tasks[index]["done"] = not st.session_state.tasks[index]["done"]

def delete_task(index: int):
    st.session_state.tasks.pop(index)

def clear_completed():
    st.session_state.tasks = [t for t in st.session_state.tasks if not t["done"]]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("<h1 style='text-align:center;color:#6c63ff;margin-bottom:0'>✅ Lista de Tareas</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#888;margin-top:4px'>Organiza tu día de forma sencilla</p>", unsafe_allow_html=True)

# ── Stats badges ──────────────────────────────────────────────────────────────
total   = len(st.session_state.tasks)
done    = sum(1 for t in st.session_state.tasks if t["done"])
pending = total - done

st.markdown(f"""
<div style='text-align:center;margin:1rem 0'>
    <span class='counter-badge badge-total'>Total: {total}</span>
    <span class='counter-badge badge-pending'>Pendientes: {pending}</span>
    <span class='counter-badge badge-done'>Completadas: {done}</span>
</div>
""", unsafe_allow_html=True)

# ── Progress bar ──────────────────────────────────────────────────────────────
if total > 0:
    st.progress(done / total, text=f"{done}/{total} completadas")

st.divider()

# ── Add task ──────────────────────────────────────────────────────────────────
st.markdown("### ➕ Nueva tarea")
with st.form("add_form", clear_on_submit=True):
    col1, col2 = st.columns([5, 1])
    with col1:
        new_task = st.text_input(
            "Escribe tu tarea",
            placeholder="Ej: Comprar leche, Llamar al médico…",
            label_visibility="collapsed",
        )
    with col2:
        submitted = st.form_submit_button("Añadir", use_container_width=True, type="primary")

    if submitted:
        if new_task.strip():
            add_task(new_task)
            st.success(f"Tarea añadida: **{new_task.strip()}**")
        else:
            st.warning("Escribe algo antes de añadir.")

st.divider()

# ── Filter ────────────────────────────────────────────────────────────────────
st.markdown("### 🔍 Filtrar tareas")
filtro = st.radio(
    "Mostrar",
    options=["Todas", "Pendientes", "Completadas"],
    horizontal=True,
    label_visibility="collapsed",
)

# ── Task list ─────────────────────────────────────────────────────────────────
st.markdown("### 📋 Mis tareas")

filtered = [
    (i, t) for i, t in enumerate(st.session_state.tasks)
    if filtro == "Todas"
    or (filtro == "Pendientes"   and not t["done"])
    or (filtro == "Completadas"  and t["done"])
]

if not filtered:
    st.info("No hay tareas en esta categoría." if st.session_state.tasks else "¡Añade tu primera tarea arriba!")
else:
    for idx, (real_idx, task) in enumerate(filtered):
        col_check, col_text, col_del = st.columns([0.5, 6, 0.8])

        with col_check:
            checked = st.checkbox(
                "",
                value=task["done"],
                key=f"chk_{real_idx}",
                on_change=toggle_task,
                args=(real_idx,),
            )

        with col_text:
            style = "text-decoration:line-through;color:#999;" if task["done"] else "color:#333;"
            st.markdown(f"<p style='margin:0.45rem 0;{style}'>{task['text']}</p>", unsafe_allow_html=True)

        with col_del:
            if st.button("🗑️", key=f"del_{real_idx}", help="Eliminar tarea"):
                delete_task(real_idx)
                st.rerun()

# ── Clear completed ───────────────────────────────────────────────────────────
if done > 0:
    st.divider()
    if st.button(f"🧹 Eliminar {done} tarea(s) completada(s)", use_container_width=True):
        clear_completed()
        st.rerun()
