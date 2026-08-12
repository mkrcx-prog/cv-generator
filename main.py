import typer
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")
from jinja2 import Environment, FileSystemLoader
from rich.console import Console
from rich.table import Table

from src.models import Experience, ExperienceType, Profile
from src import storage, generator
from src.scraper import login_linkedin, get_profile_text, get_job_text
from src.analyzer import analyze_profile, analyze_job


def _get_llm_config() -> tuple[str, str]:
    """Détecte automatiquement le fournisseur et la clé depuis .env."""
    for provider, env_var in [("groq", "GROQ_API_KEY"), ("gemini", "GEMINI_API_KEY"), ("claude", "ANTHROPIC_API_KEY"), ("openai", "OPENAI_API_KEY")]:
        key = os.environ.get(env_var, "")
        if key:
            return provider, key
    raise RuntimeError("Aucune clé API trouvée dans .env. Configurez GEMINI_API_KEY, ANTHROPIC_API_KEY ou OPENAI_API_KEY.")

app = typer.Typer(help="Générateur de CV adaptatif — propulsé par Claude AI")
console = Console()

TEMPLATES_DIR = Path(__file__).parent / "templates"
OUTPUT_DIR = Path(__file__).parent / "output"


# ── Authentification LinkedIn ─────────────────────────────────────────────────

@app.command()
def login():
    """Se connecter à LinkedIn (ouvre le navigateur pour saisir vos identifiants)."""
    console.print("[cyan]Ouverture du navigateur LinkedIn...[/cyan]")
    login_linkedin()
    console.print("[green]Session LinkedIn sauvegardée.[/green]")


# ── Génération principale ─────────────────────────────────────────────────────

@app.command()
def generate(
    profile_url: str = typer.Argument(..., help="URL du profil LinkedIn"),
    job_url: str = typer.Argument(..., help="URL de l'offre d'emploi"),
    output: str = typer.Option("cv_output.html", help="Nom du fichier HTML généré"),
    no_reimport: bool = typer.Option(False, "--no-reimport", help="Réutiliser le profil déjà importé"),
):
    """Générer un CV adapté depuis un profil LinkedIn et une offre d'emploi."""

    # Étape 1 : profil LinkedIn → texte brut → Claude structure
    if no_reimport and storage.load().experiences:
        console.print("[yellow]Réutilisation du profil déjà importé.[/yellow]")
        store = storage.load()
    else:
        console.print("[cyan]1/4 Récupération du profil LinkedIn...[/cyan]")
        try:
            profile_raw = get_profile_text(profile_url)
        except RuntimeError as e:
            console.print(f"[red]{e}[/red]")
            raise typer.Exit(1)

        console.print("[cyan]2/4 IA analyse le profil...[/cyan]")
        provider, api_key = _get_llm_config()
        store = analyze_profile(profile_raw, provider, api_key)
        storage.save(store)
        console.print(f"[green]Profil analysé : {store.profile.name} — {len(store.experiences)} section(s).[/green]")

    provider, api_key = _get_llm_config()

    # Étape 2 : offre d'emploi → texte brut → IA structure
    console.print(f"[cyan]3/4 Récupération et analyse de l'offre...[/cyan]")
    job_raw = get_job_text(job_url)
    job = analyze_job(job_raw, provider, api_key)
    console.print(f"[green]Offre analysée : {job.get('title', '?')} chez {job.get('company', '?')}[/green]")

    # Étape 3 : IA génère le CV adapté
    console.print("[cyan]4/4 Génération du CV adapté...[/cyan]")
    cv_data = generator.generate_cv(store, job, provider, api_key)

    # Étape 4 : export HTML
    OUTPUT_DIR.mkdir(exist_ok=True)
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template("cv.html.j2")
    html = template.render(profile=store.profile, cv=cv_data, job=job)

    output_path = OUTPUT_DIR / output
    output_path.write_text(html, encoding="utf-8")

    console.print(f"\n[bold green]CV généré : {output_path}[/bold green]")
    console.print(f"[bold]Accroche :[/bold] {cv_data.get('cover_note', '')}")


# ── Gestion manuelle des expériences ─────────────────────────────────────────

@app.command()
def set_profile(
    name: str = typer.Option(..., prompt=True),
    email: str = typer.Option(..., prompt=True),
    phone: str = typer.Option("", prompt="Téléphone (optionnel)"),
    linkedin: str = typer.Option("", prompt="LinkedIn URL (optionnel)"),
    github: str = typer.Option("", prompt="GitHub URL (optionnel)"),
):
    """Définir ou mettre à jour votre profil manuellement."""
    storage.update_profile(Profile(name=name, email=email, phone=phone, linkedin=linkedin, github=github))
    console.print(f"[green]Profil de {name} enregistré.[/green]")


@app.command()
def add(
    type: ExperienceType = typer.Option(ExperienceType.job, prompt="Type (job/education/skill/project)"),
    title: str = typer.Option(..., prompt="Intitulé"),
    organization: str = typer.Option("", prompt="Organisation (optionnel)"),
    location: str = typer.Option("", prompt="Lieu (optionnel)"),
    start_date: str = typer.Option("", prompt="Date de début"),
    end_date: str = typer.Option("", prompt="Date de fin (vide = présent)"),
    description: str = typer.Option("", prompt="Description"),
    technologies: str = typer.Option("", prompt="Technologies (séparées par des virgules)"),
    achievements: str = typer.Option("", prompt="Réalisations (séparées par |)"),
):
    """Ajouter une expérience manuellement."""
    exp = Experience(
        id="",
        type=type,
        title=title,
        organization=organization,
        location=location,
        start_date=start_date,
        end_date=end_date,
        description=description,
        technologies=[t.strip() for t in technologies.split(",") if t.strip()],
        achievements=[a.strip() for a in achievements.split("|") if a.strip()],
    )
    saved = storage.add_experience(exp)
    console.print(f"[green]Expérience ajoutée (id: {saved.id})[/green]")


@app.command()
def list():
    """Lister toutes les expériences enregistrées."""
    store = storage.load()
    if not store.experiences:
        console.print("[yellow]Aucune expérience enregistrée.[/yellow]")
        return

    table = Table(title=f"Expériences de {store.profile.name or '?'}", show_lines=True)
    table.add_column("ID", style="cyan", width=8)
    table.add_column("Type", width=10)
    table.add_column("Titre")
    table.add_column("Organisation")
    table.add_column("Période")

    for e in store.experiences:
        period = e.start_date + (f" → {e.end_date}" if e.end_date else "")
        table.add_row(e.id, e.type.value, e.title, e.organization, period)

    console.print(table)


@app.command()
def remove(exp_id: str = typer.Argument(..., help="ID de l'expérience à supprimer")):
    """Supprimer une expérience."""
    if storage.remove_experience(exp_id):
        console.print(f"[green]Expérience {exp_id} supprimée.[/green]")
    else:
        console.print(f"[red]ID {exp_id} introuvable.[/red]")


if __name__ == "__main__":
    app()
