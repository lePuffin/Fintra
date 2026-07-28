import uuid

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.types import String, TypeDecorator

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=NAMING_CONVENTION)


class UUIDString(TypeDecorator[uuid.UUID]):
    """Store UUID values as canonical strings across all SQL dialects."""

    impl = String(36)
    cache_ok = True

    def process_bind_param(self, value: object, dialect: object) -> str | None:
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return str(value)
        if isinstance(value, str):
            # Validate incoming UUID strings so malformed IDs fail early.
            return str(uuid.UUID(value))
        raise TypeError(f"Unsupported UUID value type: {type(value)!r}")

    def process_result_value(self, value: object, dialect: object) -> uuid.UUID | None:
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        if isinstance(value, str):
            return uuid.UUID(value)
        raise TypeError(f"Unsupported UUID DB value type: {type(value)!r}")


class Base(DeclarativeBase):
    metadata = metadata
    type_annotation_map = {
        uuid.UUID: UUIDString(),
    }