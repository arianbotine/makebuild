from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class Orientation(str, Enum):
    NORTH = "north"
    SOUTH = "south"
    EAST = "east"
    WEST = "west"


class TerrainInput(BaseModel):
    width: float = Field(..., gt=0, description="Largura do terreno em metros")
    depth: float = Field(..., gt=0, description="Profundidade do terreno em metros")
    orientation: Orientation = Field(
        Orientation.NORTH,
        description="Direção da face frontal do terreno (para onde a frente da casa aponta)",
    )


class HouseInput(BaseModel):
    bedrooms: int = Field(2, ge=0, le=10, description="Número de quartos simples")
    suites: int = Field(0, ge=0, le=5, description="Número de suítes (quarto + banheiro privativo)")
    bathrooms: int = Field(1, ge=1, le=10, description="Número de banheiros sociais/serviço")
    has_living_room: bool = Field(True, description="Sala de estar")
    has_dining_room: bool = Field(True, description="Sala de jantar")
    has_kitchen: bool = Field(True, description="Cozinha")
    has_laundry: bool = Field(False, description="Área de serviço / lavanderia")
    has_office: bool = Field(False, description="Escritório / home office")
    has_balcony: bool = Field(False, description="Varanda / sacada")
    has_terrace: bool = Field(False, description="Terraço externo")
    has_storage: bool = Field(False, description="Depósito / despensa")
    garage_spaces: int = Field(1, ge=0, le=5, description="Vagas de garagem")
    extra_notes: Optional[str] = Field(None, max_length=500, description="Observações adicionais")

    @model_validator(mode="after")
    def check_minimum_rooms(self) -> HouseInput:
        total_bedrooms = self.bedrooms + self.suites
        if total_bedrooms == 0 and not self.has_living_room:
            raise ValueError("A casa precisa ter ao menos um quarto ou sala de estar.")
        return self


class SetbackInput(BaseModel):
    front: float = Field(5.0, ge=0, description="Recuo frontal em metros")
    back: float = Field(1.5, ge=0, description="Recuo de fundos em metros")
    left: float = Field(1.5, ge=0, description="Recuo lateral esquerdo em metros")
    right: float = Field(1.5, ge=0, description="Recuo lateral direito em metros")


class GenerationRequest(BaseModel):
    terrain: TerrainInput
    house: HouseInput
    setbacks: SetbackInput = Field(default_factory=SetbackInput)
    base_plan_id: Optional[str] = Field(
        None, description="ID de um plano existente para usar como ponto de partida (refinamento)"
    )
