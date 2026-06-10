from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Fields(Base):
    __tablename__ = "fields"

    id = Column(Integer, primary_key=True, autoincrement=True)
    list_id = Column(Integer)
    name = Column(String)
    field_type = Column(String)
    is_required = Column(Integer)
    options = Column(String, nullable=True)
    order_index = Column(Integer)


class ListExportLogs(Base):
    __tablename__ = "list_export_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    list_id = Column(Integer)
    user_id = Column(Integer)
    export_format = Column(String)
    exported_columns = Column(String, nullable=True)
    exported_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Lists(Base):
    __tablename__ = "lists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RecordAuditLogs(Base):
    __tablename__ = "record_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(Integer)
    field_id = Column(Integer, nullable=True)
    old_value = Column(String, nullable=True)
    new_value = Column(String, nullable=True)
    changed_at_dt = Column(DateTime, server_default=text_sql("now()"))


class RecordValues(Base):
    __tablename__ = "record_values"

    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(Integer)
    field_id = Column(Integer)
    value = Column(String, nullable=True)


class Records(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    list_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedFilters(Base):
    __tablename__ = "saved_filters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    list_id = Column(Integer)
    user_id = Column(Integer)
    name = Column(String)
    filter_conditions = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


