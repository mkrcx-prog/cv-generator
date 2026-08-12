import streamlit as st
from pathlib import Path
from dotenv import load_dotenv, set_key
from jinja2 import Environment, FileSystemLoader
import os

load_dotenv(Path(__file__).parent / ".env")

from src import storage
from src.scraper import get_profile_text, get_job_text
from src.analyzer import analyze_profile, analyze_job
from src.generator import generate_cv

ENV_FILE = Path(__file__).parent / ".env"
TEMPLATES_DIR = Path(__file__).parent / "templates"
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="Générateur de CV", page_icon="📄", layout="wide")
st.title("📄 Générateur de CV adaptatif")
st.caption("Collez votre profil LinkedIn et une offre d'emploi — le CV est généré automatiquement.")

# ── Sidebar : configuration API ───────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration API")

    provider = st.selectbox(
        "Fournisseur IA",
        options=["groq", "gemini", "claude", "openai"],
        format_func=lambda x: {
            "groq":   "Groq (Llama 3.3) — gratuit ⭐",
            "gemini": "Gemini 2.0 Flash (Google) — gratuit",
            "claude": "Claude Sonnet (Anthropic) — payant",
            "openai": "GPT-4o mini (OpenAI) — payant",
        }[x],
        index=0,
    )

    key_names = {
        "groq":   "GROQ_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "claude": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
    }
    key_urls = {
        "groq":   ("console.groq.com/keys", "https://console.groq.com/keys"),
        "gemini": ("aistudio.google.com → Get API key", "https://aistudio.google.com/apikey"),
        "claude": ("console.anthropic.com/settings/keys", "https://console.anthropic.com/settings/keys"),
        "openai": ("platform.openai.com/api-keys", "https://platform.openai.com/api-keys"),
    }
    env_key = key_names[provider]
    current_key = os.environ.get(env_key, "")

    label, url = key_urls[provider]
    st.markdown(f"[🔑 Créer une clé API {provider.capitalize()}]({url})")

    api_key = st.text_input(
        "Clé API",
        value=current_key,
        type="password",
        placeholder={"groq": "gsk_...", "gemini": "AIzaSy...", "claude": "sk-ant-...", "openai": "sk-..."}[provider],
    )

    if st.button("💾 Sauvegarder la clé", use_container_width=True):
        if api_key:
            ENV_FILE.touch()
            set_key(str(ENV_FILE), env_key, api_key)
            os.environ[env_key] = api_key
            st.success("Clé sauvegardée.")
        else:
            st.warning("Entrez une clé avant de sauvegarder.")

    st.divider()
    st.caption("La clé est stockée dans `.env` — jamais envoyée ailleurs.")

# ── Formulaire principal ──────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    profile_url = st.text_input(
        "🔗 Profil LinkedIn",
        placeholder="https://www.linkedin.com/in/votre-nom/",
        value="https://www.linkedin.com/in/michael-richeux/",
    )

with col2:
    job_url = st.text_input(
        "💼 Offre d'emploi",
        placeholder="https://www.linkedin.com/jobs/view/... ou autre site",
    )

output_name = st.text_input("Nom du fichier généré", value="cv_output.html", label_visibility="collapsed")

generate_btn = st.button("🚀 Générer le CV", type="primary", use_container_width=True, disabled=not (profile_url and job_url and api_key))

# ── Génération ────────────────────────────────────────────────────────────────
if generate_btn:
    if not api_key:
        st.error("Configurez une clé API dans le panneau de gauche.")
        st.stop()

    steps = st.status("Génération en cours...", expanded=True)

    try:
        with steps:
            # Étape 1
            st.write("📥 Récupération du profil LinkedIn...")
            profile_raw = get_profile_text(profile_url)

            # Étape 2
            st.write("🤖 Analyse du profil par l'IA...")
            store = analyze_profile(profile_raw, provider, api_key)
            storage.save(store)

            # Étape 3
            st.write("📥 Récupération de l'offre d'emploi...")
            job_raw = get_job_text(job_url)

            # Étape 4
            st.write("🤖 Analyse de l'offre par l'IA...")
            job = analyze_job(job_raw, provider, api_key)

            # Étape 5
            st.write("✍️ Génération du CV adapté...")
            cv_data = generate_cv(store, job, provider, api_key)

            # Export HTML
            env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
            html = env.get_template("cv.html.j2").render(profile=store.profile, cv=cv_data, job=job)
            output_path = OUTPUT_DIR / output_name
            output_path.write_text(html, encoding="utf-8")

        steps.update(label="CV généré avec succès !", state="complete")

        # ── Résultats ─────────────────────────────────────────────────────────
        st.success(f"**{store.profile.name}** — {job.get('title', '?')} chez {job.get('company', '?')}")

        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.markdown(f"**Accroche :** {cv_data.get('cover_note', '')}")

        with col_b:
            st.download_button(
                label="⬇️ Télécharger le CV (HTML)",
                data=html,
                file_name=output_name,
                mime="text/html",
                use_container_width=True,
            )

        with st.expander("👁️ Aperçu du CV", expanded=True):
            st.components.v1.html(html, height=800, scrolling=True)

        with st.expander("📋 Compétences mises en avant"):
            skills = cv_data.get("skills_highlight", [])
            st.write(" · ".join(skills) if skills else "—")

    except RuntimeError as e:
        steps.update(label="Erreur", state="error")
        st.error(str(e))
    except Exception as e:
        steps.update(label="Erreur", state="error")
        st.error(f"Erreur inattendue : {e}")
