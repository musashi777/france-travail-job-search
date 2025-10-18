import re
from typing import Any, Dict, Optional, Tuple, List

import requests

from config import API_BASE_URL, DEFAULT_TIMEOUT
from http_session import create_session_with_retries
from auth import get_valid_token
from models import CustomValidationError, SearchResponse, JobItem, SearchFilters

_CONTENT_RANGE_RE = re.compile(r"(?:(?:items)\s+)?(\d+)-(\d+)/(\d+)$")

class FranceTravailClient:
    def __init__(self) -> None:
        self.session = create_session_with_retries()
        # Stocke les informations de debug de la dernière requête
        self.last_debug_info: Dict[str, Any] = {}

    @staticmethod
    def _parse_content_range(value: Optional[str]) -> Tuple[Optional[int], Optional[int], Optional[int]]:
        """
        Parse 'Content-Range' de type:
            'items 0-14/256'  ou  '0-14/256'
        Retourne (start, end, total) sinon (None, None, None).
        """
        if not value:
            return None, None, None
        m = _CONTENT_RANGE_RE.search(value.strip())
        if not m:
            return None, None, None
        start, end, total = m.groups()
        return int(start), int(end), int(total)

    @staticmethod
    def _try_parse_validation_error(resp: requests.Response) -> Optional[CustomValidationError]:
        try:
            js = resp.json()
            if isinstance(js, dict) and isinstance(js.get("errors"), list):
                return CustomValidationError(**js)
        except Exception:
            pass
        return None

    def _auth_headers(self) -> Dict[str, str]:
        token = get_valid_token()
        if not token:
            raise RuntimeError("Impossible d'obtenir un token OAuth2 France Travail.")
        return {"Authorization": f"Bearer {token}"}

    def search_jobs(
        self,
        query: str,
        start: int = 0,
        end: int = 14,
        filters: Optional[SearchFilters] = None,
    ) -> SearchResponse:
        """
        Recherche Offres v2 via GET + query params (conforme au comportement de l'API partenaire).
        """
        headers = self._auth_headers()
        headers["Accept"] = "application/json"

        params = {
            "motsCles": query,
            "range": f"{start}-{end}"
        }

        if filters:
            for filter_name, filter_value in filters.model_dump(exclude_none=True).items():
                params[filter_name] = filter_value

        print(f"DEBUG: API params: {params}")
        resp = self.session.get(
            f"{API_BASE_URL}/offres/search",
            headers=headers,
            params=params,
            timeout=DEFAULT_TIMEOUT,
        )

        # --- Capture des informations de débogage ---
        debug_info = {
            "url": resp.url,
            "method": resp.request.method,
            "request_headers": dict(resp.request.headers),
            "request_params": params,
            "response_status": resp.status_code,
            "response_headers": dict(resp.headers),
        }
        if "Authorization" in debug_info["request_headers"]:
            debug_info["request_headers"]["Authorization"] = "Bearer [REDACTED]"

        # Conserver pour debug
        self.last_debug_info = debug_info

        # 200 ou 206 attendus, gestion des erreurs 4xx avec message de validation
        if resp.status_code >= 400:
            ve = self._try_parse_validation_error(resp)
            if ve:
                msgs = "; ".join([f"{it.param or '_'}: {it.message or '_'}" for it in ve.errors]) or "erreur de validation"
                raise RuntimeError(f"[FT API] {resp.status_code} ValidationError: {msgs}")
            resp.raise_for_status()

        try:
            js = resp.json()
            raw_items_list = js.get("resultats", js) if isinstance(js, dict) else js
            if not isinstance(raw_items_list, list):
                 raw_items_list = []
        except requests.exceptions.JSONDecodeError:
            raw_items_list = []

        items = [JobItem.model_validate(it) for it in raw_items_list]

        content_range = resp.headers.get("Content-Range")
        rstart, rend, total = self._parse_content_range(content_range)

        search_response = SearchResponse(items=items, total=total, range_start=rstart, range_end=rend)

        return search_response

    def get_job_details(self, job_id: str, view: str = "raw") -> Dict[str, Any]:
        headers = self._auth_headers()
        url = f"{API_BASE_URL}/offres/{job_id}"
        resp = self.session.get(url, headers=headers, timeout=DEFAULT_TIMEOUT)

        if resp.status_code >= 400:
            ve = self._try_parse_validation_error(resp)
            if ve:
                msgs = "; ".join([f"{it.param or '_'}: {it.message or '_'}" for it in ve.errors]) or "erreur de validation"
                raise RuntimeError(f"[FT API] {resp.status_code} ValidationError: {msgs}")
            resp.raise_for_status()

        raw_item = resp.json()
        job_item = JobItem.model_validate(raw_item)

        if view == "card":
            return job_item.get_card_projection()

        return job_item.root

    def get_referentiel(self, nom_referentiel: str) -> List[Dict[str, Any]]:
        """
        Récupère un référentiel de l'API (ex: typeContrat, natureContrat).
        """
        headers = self._auth_headers()
        # Correction de l'URL - les référentiels sont dans un endpoint différent
        url = f"{API_BASE_URL}/referentiels/{nom_referentiel}"
        resp = self.session.get(url, headers=headers, timeout=DEFAULT_TIMEOUT)

        if resp.status_code >= 400:
            # Si le référentiel n'existe pas, retourner une liste vide plutôt qu'une erreur
            if resp.status_code == 404:
                return []
            ve = self._try_parse_validation_error(resp)
            if ve:
                msgs = "; ".join([f"{it.param or '_'}: {it.message or '_'}" for it in ve.errors]) or "erreur de validation"
                raise RuntimeError(f"[FT API] {resp.status_code} ValidationError: {msgs}")
            resp.raise_for_status()

        # L'API retourne directement une liste de dictionnaires
        return resp.json()
