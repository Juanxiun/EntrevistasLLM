from pydantic import BaseModel
from typing import List, Optional


class InterviewQuestion(BaseModel):
    id: int
    question: str


class InterviewEvaluation(BaseModel):
    score_general: Optional[float] = None
    score_backend: Optional[float] = None
    score_frontend: Optional[float] = None
    score_bases_datos: Optional[float] = None
    score_api_rest: Optional[float] = None
    score_python: Optional[float] = None
    porcentaje_domino: Optional[float] = None
    areas_dominio: Optional[List[str]] = []
    areas_mejorar: Optional[List[str]] = []
    fortalezas: Optional[List[str]] = []
    debilidades: Optional[List[str]] = []
    recomendaciones: Optional[List[str]] = []
    veredicto: Optional[str] = None
