from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Fields(BaseModel):
    list_id: int
    name: str
    field_type: str
    is_required: int
    options: Optional[str]=None
    order_index: int


class ReadFields(BaseModel):
    list_id: int
    name: str
    field_type: str
    is_required: int
    options: Optional[str]=None
    order_index: int
    class Config:
        from_attributes = True


class ListExportLogs(BaseModel):
    list_id: int
    user_id: int
    export_format: str
    exported_columns: Optional[str]=None
    exported_at_dt: Any


class ReadListExportLogs(BaseModel):
    list_id: int
    user_id: int
    export_format: str
    exported_columns: Optional[str]=None
    exported_at_dt: Any
    class Config:
        from_attributes = True


class Lists(BaseModel):
    user_id: int
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLists(BaseModel):
    user_id: int
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RecordAuditLogs(BaseModel):
    record_id: int
    field_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    changed_at_dt: Any


class ReadRecordAuditLogs(BaseModel):
    record_id: int
    field_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    changed_at_dt: Any
    class Config:
        from_attributes = True


class RecordValues(BaseModel):
    record_id: int
    field_id: int
    value: Optional[str]=None


class ReadRecordValues(BaseModel):
    record_id: int
    field_id: int
    value: Optional[str]=None
    class Config:
        from_attributes = True


class Records(BaseModel):
    list_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRecords(BaseModel):
    list_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedFilters(BaseModel):
    list_id: int
    user_id: int
    name: str
    filter_conditions: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSavedFilters(BaseModel):
    list_id: int
    user_id: int
    name: str
    filter_conditions: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostListExportLogs(BaseModel):
    list_id: int = Field(...)
    user_id: int = Field(...)
    export_format: str = Field(..., max_length=20)
    exported_columns: Optional[str]=None
    exported_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutListExportLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    list_id: int = Field(...)
    user_id: int = Field(...)
    export_format: str = Field(..., max_length=20)
    exported_columns: Optional[str]=None
    exported_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSavedFilters(BaseModel):
    list_id: int = Field(...)
    user_id: int = Field(...)
    name: str = Field(..., max_length=255)
    filter_conditions: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedFiltersId(BaseModel):
    id: str = Field(..., max_length=100)
    list_id: int = Field(...)
    user_id: int = Field(...)
    name: str = Field(..., max_length=255)
    filter_conditions: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecordValues(BaseModel):
    record_id: int = Field(...)
    field_id: int = Field(...)
    value: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecordValuesId(BaseModel):
    id: str = Field(..., max_length=100)
    record_id: int = Field(...)
    field_id: int = Field(...)
    value: Optional[str]=None

    class Config:
        from_attributes = True



class PostLists(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecordAuditLogs(BaseModel):
    record_id: Union[int, float] = Field(...)
    field_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    changed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutListsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecords(BaseModel):
    list_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    list_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFields(BaseModel):
    list_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    field_type: str = Field(..., max_length=50)
    is_required: Union[int, float] = Field(...)
    options: Optional[str]=None
    order_index: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutFieldsId(BaseModel):
    id: str = Field(..., max_length=100)
    list_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    field_type: str = Field(..., max_length=50)
    is_required: Union[int, float] = Field(...)
    options: Optional[str]=None
    order_index: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecordAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    record_id: Union[int, float] = Field(...)
    field_id: Optional[Union[int, float]]=None
    old_value: Optional[str]=None
    new_value: Optional[str]=None
    changed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListExportLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_list_export_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListExportLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_list_export_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedFiltersIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_filters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedFiltersIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_filters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecordValuesIdQueryParams(BaseModel):
    """Query parameter validation for get_record_values_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecordValuesIdQueryParams(BaseModel):
    """Query parameter validation for delete_record_values_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListsIdQueryParams(BaseModel):
    """Query parameter validation for get_lists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecordAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_record_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFieldsIdQueryParams(BaseModel):
    """Query parameter validation for get_fields_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFieldsIdQueryParams(BaseModel):
    """Query parameter validation for delete_fields_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecordAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_record_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListsIdQueryParams(BaseModel):
    """Query parameter validation for delete_lists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
