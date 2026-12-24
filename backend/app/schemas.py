from datetime import datetime
import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str

GITHUB_URL_PATTERN = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?"
)


class ProjectCreate(BaseModel):
    github_url: str = Field(max_length=300)

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, value: str) -> str:
        match = GITHUB_URL_PATTERN.fullmatch(value.strip())
        if not match:
            raise ValueError(
                "Must be a public GitHub repository URL like https://github.com/owner/repo"
            )
        owner, repo = match.groups()
        if owner in {".", ".."} or repo in {".", ".."}:
            raise ValueError("Invalid repository name")
        # Always store one standard form of the URL.
        return f"https://github.com/{owner}/{repo}"


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    source_type: str
    source_url: str | None
    status: str
    error_message: str | None
    created_at: datetime