from pydantic import BaseModel
from typing import Optional
from enum import Enum


class ExperienceType(str, Enum):
    job = "job"
    education = "education"
    skill = "skill"
    project = "project"


class Experience(BaseModel):
    id: str
    type: ExperienceType
    title: str
    organization: str = ""
    location: str = ""
    start_date: str = ""
    end_date: str = ""
    description: str = ""
    technologies: list[str] = []
    achievements: list[str] = []


class Profile(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    summary: str = ""


class ExperienceStore(BaseModel):
    profile: Profile = Profile()
    experiences: list[Experience] = []
