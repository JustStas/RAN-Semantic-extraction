from typing import List

from pydantic import BaseModel, Field


class Characteristic(BaseModel):
    characteristic: str = Field(description="Характеристика человека")


class Characteristics(BaseModel):
    characteristics: List[Characteristic] = Field(
        description="Список характеристик человека"
    )


class CharacteristicsWithFileName(BaseModel):
    file_name: str = Field(
        description="Название файла, для которого ты приводишь характеристики, например 'Im01.docx'"
    )
    characteristics: List[Characteristic] = Field(
        description="Список характеристик человека"
    )


class MultipleCharacteristicsWithFileName(BaseModel):
    file_characteristics: List[CharacteristicsWithFileName] = Field(
        description="Список характеристик человека"
    )
