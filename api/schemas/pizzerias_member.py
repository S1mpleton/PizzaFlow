
from pydantic import BaseModel, ConfigDict

from domain.pizzeria_member import EmployeeRole


class PizzeriaMembershipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    pizzeria_id: int
    user_id: int
    role: EmployeeRole