"""Response models for the database endpoints."""
from pydantic import BaseModel


class TablesResponse(BaseModel):
    tables: list[str]


class ColumnInfo(BaseModel):
    name: str
    type: str
    nullable: bool
    primary_key: bool


class TableSchema(BaseModel):
    name: str
    columns: list[ColumnInfo]


class SchemaResponse(BaseModel):
    tables: list[TableSchema]
