from pydantic import BaseModel, ConfigDict

class CreatePizzeriaData(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str
    address: str

class UpdatePizzeriaData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    address: str | None = None