import os
from typing import Dict, List

import dotenv
from openai import AzureOpenAI
from pydantic import BaseModel

from models import (
    Characteristic,
    Characteristics,
    CharacteristicsWithFileName,
    MultipleCharacteristicsWithFileName,
)

dotenv.load_dotenv()


def get_client():

    return AzureOpenAI(
        api_key=os.getenv("AZURE_API_KEY"),
        azure_endpoint=os.getenv("AZURE_ENDPOINT"),
        azure_deployment=os.getenv("AZURE_DEPLOYMENT"),
        api_version=os.getenv("AZURE_API_VERSION"),
    )


def get_eval(
    text: str, prompt: str, response_format: BaseModel = Characteristics
) -> List[Characteristic]:
    client = get_client()
    response = client.beta.chat.completions.parse(
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
        model=os.getenv("AZURE_DEPLOYMENT"),
        response_format=response_format,
    )
    return response.choices[0].message.parsed


def print_to_file(file_name: str, characteristics: Dict[str, Characteristics]):
    # sort by file_name
    sorted_characteristics = sorted(characteristics.items(), key=lambda x: x[0])
    # print to file
    os.makedirs("outputs", exist_ok=True)
    with open(os.path.join("outputs", file_name), "w+") as f:
        for f_name, f_characteristics in sorted_characteristics:
            print("=" * 100)
            print(f_name)
            f.write("=" * 100 + "\n")
            f.write(f_name)
            f.write("\n")
            for i, char in enumerate(f_characteristics.characteristics):
                f.write(f"{i+1}. {char.characteristic}\n")
                print(f"{i+1}. {char.characteristic}")
        f.write("=" * 100)
    print("=" * 100)


def get_input_files(inputs_dir: str = "inputs_v2"):
    return [f for f in os.listdir(inputs_dir) if f.endswith(".docx")]
