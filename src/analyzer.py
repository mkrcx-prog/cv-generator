import uuid
from src.models import Experience, Profile, ExperienceStore
from src.llm import call, parse_json

_PROFILE_SYSTEM = """Tu es un expert en extraction de données de profils professionnels.
À partir du texte brut extrait d'un profil LinkedIn, tu extrais les informations structurées.

Réponds UNIQUEMENT avec un objet JSON valide respectant ce schéma exact :
{
  "profile": {
    "name": "Prénom Nom",
    "email": "",
    "phone": "",
    "linkedin": "URL du profil",
    "summary": "résumé du profil tel qu'il apparaît (section À propos)"
  },
  "experiences": [
    {
      "type": "job | education | skill | project",
      "title": "intitulé du poste ou du diplôme",
      "organization": "entreprise ou école",
      "location": "ville, pays",
      "start_date": "MM/YYYY ou YYYY",
      "end_date": "MM/YYYY ou YYYY ou vide si poste actuel",
      "description": "description du poste",
      "technologies": ["tech1", "tech2"],
      "achievements": ["réalisation 1", "réalisation 2"]
    }
  ]
}
Règles : type "skill" pour les compétences, "job" pour les postes, "education" pour les formations.
Ne jamais inventer d'information absente du texte."""

_JOB_SYSTEM = """Tu es un expert en analyse d'offres d'emploi.
À partir du texte brut d'une page d'offre d'emploi, extrais les informations clés.

Réponds UNIQUEMENT avec un objet JSON valide :
{
  "title": "intitulé du poste",
  "company": "nom de l'entreprise",
  "location": "lieu",
  "contract_type": "CDI / CDD / Freelance / ...",
  "description": "description complète du poste nettoyée",
  "requirements": ["compétence requise 1", "compétence requise 2"],
  "nice_to_have": ["atout 1", "atout 2"],
  "keywords": ["mot-clé important 1", "mot-clé important 2"]
}"""


def analyze_profile(raw_text: str, provider: str, api_key: str) -> ExperienceStore:
    data = parse_json(call(_PROFILE_SYSTEM, raw_text, provider, api_key))
    profile = Profile(**data.get("profile", {}))
    experiences = [
        Experience(id=str(uuid.uuid4())[:8], **e)
        for e in data.get("experiences", [])
    ]
    return ExperienceStore(profile=profile, experiences=experiences)


def analyze_job(raw_text: str, provider: str, api_key: str) -> dict:
    return parse_json(call(_JOB_SYSTEM, raw_text, provider, api_key))
