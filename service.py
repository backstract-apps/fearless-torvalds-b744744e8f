from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """b6ZS1w0gnb8AyeaxzxVcmUlhzkMlrfPxR9IkzTOF4tg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """b6ZS1w0gnb8AyeaxzxVcmUlhzkMlrfPxR9IkzTOF4tg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_lists(
    request: Request,
    db: Session,
):

    query = db.query(models.Lists)

    lists_all = query.all()
    lists_all = (
        [new_data.to_dict() for new_data in lists_all] if lists_all else lists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_all": lists_all},
    }
    return res


async def get_fields(
    request: Request,
    db: Session,
):

    query = db.query(models.Fields)

    fields_all = query.all()
    fields_all = (
        [new_data.to_dict() for new_data in fields_all] if fields_all else fields_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fields_all": fields_all},
    }
    return res


async def get_saved_filters(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedFilters)

    saved_filters_all = query.all()
    saved_filters_all = (
        [new_data.to_dict() for new_data in saved_filters_all]
        if saved_filters_all
        else saved_filters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_all": saved_filters_all},
    }
    return res


async def get_record_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.RecordAuditLogs)

    record_audit_logs_all = query.all()
    record_audit_logs_all = (
        [new_data.to_dict() for new_data in record_audit_logs_all]
        if record_audit_logs_all
        else record_audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_audit_logs_all": record_audit_logs_all},
    }
    return res


async def get_records(
    request: Request,
    db: Session,
):

    query = db.query(models.Records)

    records_all = query.all()
    records_all = (
        [new_data.to_dict() for new_data in records_all] if records_all else records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"records_all": records_all},
    }
    return res


async def get_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Records)
    query = query.filter(and_(models.Records.id == id))

    records_one = query.first()

    records_one = (
        (
            records_one.to_dict()
            if hasattr(records_one, "to_dict")
            else vars(records_one)
        )
        if records_one
        else records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"records_one": records_one},
    }
    return res


async def get_record_values(
    request: Request,
    db: Session,
):

    query = db.query(models.RecordValues)

    record_values_all = query.all()
    record_values_all = (
        [new_data.to_dict() for new_data in record_values_all]
        if record_values_all
        else record_values_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_values_all": record_values_all},
    }
    return res


async def get_list_export_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ListExportLogs)

    list_export_logs_all = query.all()
    list_export_logs_all = (
        [new_data.to_dict() for new_data in list_export_logs_all]
        if list_export_logs_all
        else list_export_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"list_export_logs_all": list_export_logs_all},
    }
    return res


async def get_list_export_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ListExportLogs)
    query = query.filter(and_(models.ListExportLogs.id == id))

    list_export_logs_one = query.first()

    list_export_logs_one = (
        (
            list_export_logs_one.to_dict()
            if hasattr(list_export_logs_one, "to_dict")
            else vars(list_export_logs_one)
        )
        if list_export_logs_one
        else list_export_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"list_export_logs_one": list_export_logs_one},
    }
    return res


async def post_list_export_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostListExportLogs,
):
    list_id: Union[int, float] = raw_data.list_id
    user_id: Union[int, float] = raw_data.user_id
    export_format: str = raw_data.export_format
    exported_columns: str = raw_data.exported_columns
    exported_at_dt: str = convert_to_datetime(raw_data.exported_at_dt)

    record_to_be_added = {
        "list_id": list_id,
        "user_id": user_id,
        "export_format": export_format,
        "exported_at_dt": exported_at_dt,
        "exported_columns": exported_columns,
    }
    new_list_export_logs = models.ListExportLogs(**record_to_be_added)
    db.add(new_list_export_logs)
    db.commit()
    db.refresh(new_list_export_logs)
    list_export_logs_inserted_record = new_list_export_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"list_export_logs_inserted_record": list_export_logs_inserted_record},
    }
    return res


async def put_list_export_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListExportLogsId,
):
    id: str = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    user_id: Union[int, float] = raw_data.user_id
    export_format: str = raw_data.export_format
    exported_columns: str = raw_data.exported_columns
    exported_at_dt: str = convert_to_datetime(raw_data.exported_at_dt)

    query = db.query(models.ListExportLogs)
    query = query.filter(and_(models.ListExportLogs.id == id))
    list_export_logs_edited_record = query.first()

    if list_export_logs_edited_record:
        for key, value in {
            "id": id,
            "list_id": list_id,
            "user_id": user_id,
            "export_format": export_format,
            "exported_at_dt": exported_at_dt,
            "exported_columns": exported_columns,
        }.items():
            setattr(list_export_logs_edited_record, key, value)

        db.commit()

        db.refresh(list_export_logs_edited_record)

        list_export_logs_edited_record = (
            list_export_logs_edited_record.to_dict()
            if hasattr(list_export_logs_edited_record, "to_dict")
            else vars(list_export_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"list_export_logs_edited_record": list_export_logs_edited_record},
    }
    return res


async def delete_list_export_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ListExportLogs)
    query = query.filter(and_(models.ListExportLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        list_export_logs_deleted = record_to_delete.to_dict()
    else:
        list_export_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"list_export_logs_deleted": list_export_logs_deleted},
    }
    return res


async def get_saved_filters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedFilters)
    query = query.filter(and_(models.SavedFilters.id == id))

    saved_filters_one = query.first()

    saved_filters_one = (
        (
            saved_filters_one.to_dict()
            if hasattr(saved_filters_one, "to_dict")
            else vars(saved_filters_one)
        )
        if saved_filters_one
        else saved_filters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_one": saved_filters_one},
    }
    return res


async def post_saved_filters(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedFilters,
):
    list_id: Union[int, float] = raw_data.list_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    filter_conditions: str = raw_data.filter_conditions
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "list_id": list_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "filter_conditions": filter_conditions,
    }
    new_saved_filters = models.SavedFilters(**record_to_be_added)
    db.add(new_saved_filters)
    db.commit()
    db.refresh(new_saved_filters)
    saved_filters_inserted_record = new_saved_filters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_inserted_record": saved_filters_inserted_record},
    }
    return res


async def put_saved_filters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedFiltersId,
):
    id: str = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    filter_conditions: str = raw_data.filter_conditions
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SavedFilters)
    query = query.filter(and_(models.SavedFilters.id == id))
    saved_filters_edited_record = query.first()

    if saved_filters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "list_id": list_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "filter_conditions": filter_conditions,
        }.items():
            setattr(saved_filters_edited_record, key, value)

        db.commit()

        db.refresh(saved_filters_edited_record)

        saved_filters_edited_record = (
            saved_filters_edited_record.to_dict()
            if hasattr(saved_filters_edited_record, "to_dict")
            else vars(saved_filters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_edited_record": saved_filters_edited_record},
    }
    return res


async def delete_saved_filters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedFilters)
    query = query.filter(and_(models.SavedFilters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_filters_deleted = record_to_delete.to_dict()
    else:
        saved_filters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_filters_deleted": saved_filters_deleted},
    }
    return res


async def get_record_values_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecordValues)
    query = query.filter(and_(models.RecordValues.id == id))

    record_values_one = query.first()

    record_values_one = (
        (
            record_values_one.to_dict()
            if hasattr(record_values_one, "to_dict")
            else vars(record_values_one)
        )
        if record_values_one
        else record_values_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_values_one": record_values_one},
    }
    return res


async def post_record_values(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecordValues,
):
    record_id: Union[int, float] = raw_data.record_id
    field_id: Union[int, float] = raw_data.field_id
    value: str = raw_data.value

    record_to_be_added = {"value": value, "field_id": field_id, "record_id": record_id}
    new_record_values = models.RecordValues(**record_to_be_added)
    db.add(new_record_values)
    db.commit()
    db.refresh(new_record_values)
    record_values_inserted_record = new_record_values.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_values_inserted_record": record_values_inserted_record},
    }
    return res


async def put_record_values_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecordValuesId,
):
    id: str = raw_data.id
    record_id: Union[int, float] = raw_data.record_id
    field_id: Union[int, float] = raw_data.field_id
    value: str = raw_data.value

    query = db.query(models.RecordValues)
    query = query.filter(and_(models.RecordValues.id == id))
    record_values_edited_record = query.first()

    if record_values_edited_record:
        for key, value in {
            "id": id,
            "value": value,
            "field_id": field_id,
            "record_id": record_id,
        }.items():
            setattr(record_values_edited_record, key, value)

        db.commit()

        db.refresh(record_values_edited_record)

        record_values_edited_record = (
            record_values_edited_record.to_dict()
            if hasattr(record_values_edited_record, "to_dict")
            else vars(record_values_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_values_edited_record": record_values_edited_record},
    }
    return res


async def delete_record_values_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecordValues)
    query = query.filter(and_(models.RecordValues.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        record_values_deleted = record_to_delete.to_dict()
    else:
        record_values_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_values_deleted": record_values_deleted},
    }
    return res


async def get_lists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))

    lists_one = query.first()

    lists_one = (
        (lists_one.to_dict() if hasattr(lists_one, "to_dict") else vars(lists_one))
        if lists_one
        else lists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_one": lists_one},
    }
    return res


async def get_record_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecordAuditLogs)
    query = query.filter(and_(models.RecordAuditLogs.id == id))

    record_audit_logs_one = query.first()

    record_audit_logs_one = (
        (
            record_audit_logs_one.to_dict()
            if hasattr(record_audit_logs_one, "to_dict")
            else vars(record_audit_logs_one)
        )
        if record_audit_logs_one
        else record_audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_audit_logs_one": record_audit_logs_one},
    }
    return res


async def post_lists(
    request: Request,
    db: Session,
    raw_data: schemas.PostLists,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_lists = models.Lists(**record_to_be_added)
    db.add(new_lists)
    db.commit()
    db.refresh(new_lists)
    lists_inserted_record = new_lists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_inserted_record": lists_inserted_record},
    }
    return res


async def post_record_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecordAuditLogs,
):
    record_id: Union[int, float] = raw_data.record_id
    field_id: Union[int, float] = raw_data.field_id
    old_value: str = raw_data.old_value
    new_value: str = raw_data.new_value
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "field_id": field_id,
        "new_value": new_value,
        "old_value": old_value,
        "record_id": record_id,
        "changed_at_dt": changed_at_dt,
    }
    new_record_audit_logs = models.RecordAuditLogs(**record_to_be_added)
    db.add(new_record_audit_logs)
    db.commit()
    db.refresh(new_record_audit_logs)
    record_audit_logs_inserted_record = new_record_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "record_audit_logs_inserted_record": record_audit_logs_inserted_record
        },
    }
    return res


async def put_lists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))
    lists_edited_record = query.first()

    if lists_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(lists_edited_record, key, value)

        db.commit()

        db.refresh(lists_edited_record)

        lists_edited_record = (
            lists_edited_record.to_dict()
            if hasattr(lists_edited_record, "to_dict")
            else vars(lists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_edited_record": lists_edited_record},
    }
    return res


async def post_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecords,
):
    list_id: Union[int, float] = raw_data.list_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "list_id": list_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_records = models.Records(**record_to_be_added)
    db.add(new_records)
    db.commit()
    db.refresh(new_records)
    records_inserted_record = new_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"records_inserted_record": records_inserted_record},
    }
    return res


async def put_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecordsId,
):
    id: str = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Records)
    query = query.filter(and_(models.Records.id == id))
    records_edited_record = query.first()

    if records_edited_record:
        for key, value in {
            "id": id,
            "list_id": list_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(records_edited_record, key, value)

        db.commit()

        db.refresh(records_edited_record)

        records_edited_record = (
            records_edited_record.to_dict()
            if hasattr(records_edited_record, "to_dict")
            else vars(records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"records_edited_record": records_edited_record},
    }
    return res


async def delete_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Records)
    query = query.filter(and_(models.Records.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        records_deleted = record_to_delete.to_dict()
    else:
        records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"records_deleted": records_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzcm10a3Vybm9vbEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJkYjU1YTg3OTQzNTI0MTczYTVmYTcwZWZkOWFkYjcyNyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTUk1US1VSTk9PTCIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTY4NTc2OCwgImV4cGlyeV90aW1lIjogMTc4MTY4NTc2OH31zAkQ2tBCkhWGGpmETLzg5zwX1zYBx5oTo-So89YWmbhdavF0oR8DosSejuEDnoeOgRHpQYQVMywDW4aK1PoO",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_effa9d4dfb02406b9479a2ff22e4d684",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_fields_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Fields)
    query = query.filter(and_(models.Fields.id == id))

    fields_one = query.first()

    fields_one = (
        (fields_one.to_dict() if hasattr(fields_one, "to_dict") else vars(fields_one))
        if fields_one
        else fields_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fields_one": fields_one},
    }
    return res


async def post_fields(
    request: Request,
    db: Session,
    raw_data: schemas.PostFields,
):
    list_id: Union[int, float] = raw_data.list_id
    name: str = raw_data.name
    field_type: str = raw_data.field_type
    is_required: Union[int, float] = raw_data.is_required
    options: str = raw_data.options
    order_index: Union[int, float] = raw_data.order_index

    record_to_be_added = {
        "name": name,
        "list_id": list_id,
        "options": options,
        "field_type": field_type,
        "is_required": is_required,
        "order_index": order_index,
    }
    new_fields = models.Fields(**record_to_be_added)
    db.add(new_fields)
    db.commit()
    db.refresh(new_fields)
    fields_inserted_record = new_fields.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fields_inserted_record": fields_inserted_record},
    }
    return res


async def put_fields_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFieldsId,
):
    id: str = raw_data.id
    list_id: Union[int, float] = raw_data.list_id
    name: str = raw_data.name
    field_type: str = raw_data.field_type
    is_required: Union[int, float] = raw_data.is_required
    options: str = raw_data.options
    order_index: Union[int, float] = raw_data.order_index

    query = db.query(models.Fields)
    query = query.filter(and_(models.Fields.id == id))
    fields_edited_record = query.first()

    if fields_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "list_id": list_id,
            "options": options,
            "field_type": field_type,
            "is_required": is_required,
            "order_index": order_index,
        }.items():
            setattr(fields_edited_record, key, value)

        db.commit()

        db.refresh(fields_edited_record)

        fields_edited_record = (
            fields_edited_record.to_dict()
            if hasattr(fields_edited_record, "to_dict")
            else vars(fields_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fields_edited_record": fields_edited_record},
    }
    return res


async def delete_fields_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Fields)
    query = query.filter(and_(models.Fields.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fields_deleted = record_to_delete.to_dict()
    else:
        fields_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fields_deleted": fields_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_record_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecordAuditLogsId,
):
    id: str = raw_data.id
    record_id: Union[int, float] = raw_data.record_id
    field_id: Union[int, float] = raw_data.field_id
    old_value: str = raw_data.old_value
    new_value: str = raw_data.new_value
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.RecordAuditLogs)
    query = query.filter(and_(models.RecordAuditLogs.id == id))
    record_audit_logs_edited_record = query.first()

    if record_audit_logs_edited_record:
        for key, value in {
            "id": id,
            "field_id": field_id,
            "new_value": new_value,
            "old_value": old_value,
            "record_id": record_id,
            "changed_at_dt": changed_at_dt,
        }.items():
            setattr(record_audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(record_audit_logs_edited_record)

        record_audit_logs_edited_record = (
            record_audit_logs_edited_record.to_dict()
            if hasattr(record_audit_logs_edited_record, "to_dict")
            else vars(record_audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_audit_logs_edited_record": record_audit_logs_edited_record},
    }
    return res


async def delete_record_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecordAuditLogs)
    query = query.filter(and_(models.RecordAuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        record_audit_logs_deleted = record_to_delete.to_dict()
    else:
        record_audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_audit_logs_deleted": record_audit_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """b6ZS1w0gnb8AyeaxzxVcmUlhzkMlrfPxR9IkzTOF4tg=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_lists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lists)
    query = query.filter(and_(models.Lists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lists_deleted = record_to_delete.to_dict()
    else:
        lists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lists_deleted": lists_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
