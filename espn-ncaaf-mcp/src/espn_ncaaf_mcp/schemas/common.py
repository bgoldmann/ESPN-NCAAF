"""Common Pydantic schemas."""

from typing import Optional

from pydantic import BaseModel, Field


class Team(BaseModel):
    """Team information schema."""

    team_id: str = Field(..., alias="id", description="Team ID")
    name: str = Field(..., description="Team name")
    abbreviation: str = Field(..., description="Team abbreviation")
    display_name: str = Field(..., description="Full display name")
    location: Optional[str] = Field(None, description="Team location")
    logo: Optional[str] = Field(None, description="Team logo URL")
    color: Optional[str] = Field(None, description="Primary team color")

    class Config:
        populate_by_name = True


class Venue(BaseModel):
    """Venue/stadium information schema."""

    venue_id: Optional[str] = Field(None, alias="id", description="Venue ID")
    name: str = Field(..., description="Venue name")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    capacity: Optional[int] = Field(None, description="Stadium capacity")
    surface: Optional[str] = Field(None, description="Playing surface")
    roof_type: Optional[str] = Field(None, description="Roof type")

    class Config:
        populate_by_name = True


class GameStatus(BaseModel):
    """Game status schema."""

    type: str = Field(..., description="Status type")
    detail: str = Field(..., description="Status detail")
    short_detail: Optional[str] = Field(None, description="Short status detail")
    completed: bool = Field(False, description="Whether game is completed")
    period: Optional[int] = Field(None, description="Current period/quarter")
    clock: Optional[str] = Field(None, description="Game clock")


class Weather(BaseModel):
    """Weather information schema."""

    display_name: str = Field(..., description="Weather condition")
    temperature: Optional[int] = Field(None, description="Temperature in Fahrenheit")
    high_temperature: Optional[int] = Field(None, description="High temperature")
    low_temperature: Optional[int] = Field(None, description="Low temperature")
    wind_speed: Optional[int] = Field(None, description="Wind speed in mph")
    wind_direction: Optional[str] = Field(None, description="Wind direction")
    condition_id: Optional[str] = Field(None, description="Condition ID")


class SeasonInfo(BaseModel):
    """Season information schema."""

    year: int = Field(..., description="Season year")
    type: int = Field(..., description="Season type (1=preseason, 2=regular, 3=postseason)")
    type_name: Optional[str] = Field(None, description="Season type name")

