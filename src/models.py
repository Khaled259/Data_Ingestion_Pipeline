from pydantic import BaseModel, EmailStr, field_validator, ValidationError
from datetime import date
from typing import Optional

class UserRecordSchema(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    age: int
    city: str
    signup_date: date

    # Custom validator: Age must be reasonable
    @field_validator('age')
    def age_must_be_valid(cls, v):
        if v < 18 or v > 120:
            raise ValueError('Age must be between 18 and 120')
        return v

    # Custom validator: Name must not be empty
    @field_validator('full_name')
    def name_must_exist(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Name cannot be empty')
        return v
