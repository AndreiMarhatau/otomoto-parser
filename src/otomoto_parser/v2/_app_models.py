from pydantic import BaseModel, HttpUrl, field_validator

from ..v1._otomoto_http import require_otomoto_url


class CreateRequestPayload(BaseModel):
    url: HttpUrl

    @field_validator("url")
    @classmethod
    def validate_otomoto_origin(cls, url: HttpUrl) -> HttpUrl:
        require_otomoto_url(str(url))
        return url


class CategoryPayload(BaseModel):
    name: str


class ListingCategoriesPayload(BaseModel):
    categoryIds: list[str]


class VehicleReportLookupPayload(BaseModel):
    registrationNumber: str
    dateFrom: str
    dateTo: str


class SettingsPayload(BaseModel):
    openaiApiKey: str | None = None
