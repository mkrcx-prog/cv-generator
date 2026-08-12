import json
from src.models import ExperienceStore
from src.llm import call, parse_json

_SYSTEM = """Tu es un chasseur de têtes senior et expert en personal branding.
Tu reçois un profil LinkedIn, ses expériences, et une offre d'emploi cible.
Ton objectif : créer un CV qui fait DÉCROCHER UN ENTRETIEN.

Règles impératives :
1. RÉSUMÉ : 3-4 phrases qui se vendent. Commence par un verbe fort. Mets en valeur la valeur ajoutée unique du candidat pour CE poste précis. Pas de platitudes.
2. EXPÉRIENCES : Reformule avec les MOTS-CLÉS EXACTS de l'offre. Chaque description commence par un verbe d'action fort (Piloté, Développé, Conçu, Optimisé, Déployé…). Priorise les résultats chiffrés quand possible.
3. RÉALISATIONS : Maximum 3 par poste. Impactantes, concrètes, quantifiées si possible (ex: "Réduit les délais de 30%", "Géré une équipe de 8 personnes").
4. COMPÉTENCES : 8-12 compétences triées par pertinence pour l'offre. Mets en premier les compétences mentionnées dans l'offre.
5. ACCROCHE : Lettre percutante, personnelle, qui montre que tu as compris les enjeux du poste. Pas de formule générique.
6. NE PAS inventer de données. Valoriser ce qui existe.

Réponds UNIQUEMENT avec un objet JSON valide :
{
  "summary": "Résumé vendeur 3-4 phrases, commence par un verbe fort",
  "experiences": [
    {
      "id": "...",
      "type": "job",
      "title": "Intitulé du poste valorisé",
      "organization": "Nom entreprise",
      "location": "Ville",
      "start_date": "MM/YYYY",
      "end_date": "MM/YYYY ou vide si actuel",
      "description": "Description reformulée avec verbes d'action et mots-clés de l'offre",
      "achievements": ["Réalisation chiffrée 1", "Réalisation impactante 2"],
      "technologies": ["tech pertinente 1", "tech pertinente 2"]
    }
  ],
  "skills_highlight": ["Compétence clé 1", "Compétence clé 2"],
  "cover_note": "Accroche lettre de motivation percutante et personnalisée (3 phrases)"
}"""


def generate_cv(store: ExperienceStore, job: dict, provider: str, api_key: str) -> dict:
    prompt = (
        f"Profil :\n{store.profile.model_dump_json(indent=2)}\n\n"
        f"Expériences :\n{json.dumps([e.model_dump() for e in store.experiences], ensure_ascii=False, indent=2)}\n\n"
        f"Offre d'emploi :\n{json.dumps(job, ensure_ascii=False, indent=2)}"
    )
    return parse_json(call(_SYSTEM, prompt, provider, api_key))
