"""Simple API client; UI does not bypass backend authorization."""
import os
import httpx
import streamlit as st

API_URL=os.getenv('IT_TERMS_API_URL','http://127.0.0.1:8000').rstrip('/')

def api_request(method: str, path: str, *, json_data=None, params=None, timeout=240):
    token=st.session_state.get('token')
    headers={'Authorization':f'Bearer {token}'} if token else {}
    try:
        response=httpx.request(method,API_URL+path,json=json_data,params=params,headers=headers,timeout=timeout)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as exc:
        detail=exc.response.text[:700]
        raise RuntimeError(f'API {exc.response.status_code}: {detail}') from exc
    except httpx.RequestError as exc:
        raise RuntimeError('API unavailable. Start FastAPI on localhost:8000.') from exc
