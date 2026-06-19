from pydantic import BaseModel, Field
from typing import List, Optional


class CandidateProfile(BaseModel):
    nombre: Optional[str] = None
    titulo: Optional[str] = None
    experiencia: Optional[str] = None
    anos_experiencia: Optional[str] = Field(None, alias="años_experiencia")
    stack_tecnologico: Optional[List[str]] = []
    backend: Optional[List[str]] = []
    frontend: Optional[List[str]] = []
    bases_datos: Optional[List[str]] = []
    cloud: Optional[List[str]] = []
    fortalezas: Optional[List[str]] = []
    debilidades: Optional[List[str]] = []
    certificaciones: Optional[List[str]] = []
    idiomas: Optional[List[str]] = []
    resumen: Optional[str] = None

    class Config:
        allow_population_by_field_name = True
