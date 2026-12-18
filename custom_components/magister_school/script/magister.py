#!/usr/bin/python3
# ---------------------------------------------------------------------------
# Portions of this file are based on nlitsme/magister-tool
# (https://github.com/nlitsme/magister-tool).
#
# Copyright (c) 2021 Willem Hengeveld <itsme@xs4all.nl>
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
# ---------------------------------------------------------------------------
import re
import urllib.error
import urllib.request
import urllib.parse
import http.cookiejar
from datetime import datetime, timezone, timedelta
import json
import sys
import os
import traceback
import struct
import hashlib
import hmac
import base64
import time as time_mod
from pathlib import Path
import argparse
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from threading import Lock
from typing import Any

EXIT_AUTH_FAILED = 77
EXIT_AUTHCODE_FAILED = 78
AUTH_FAILED_MARKER = "AUTHENTICATION_FAILED"

# Magister answers a rejected/expired bearer token with HTTP 400 and a bare
# JSON string instead of a JSON object. Both spellings mean: log in again.
SESSION_EXPIRED_RESPONSES = ("securitytoken expired", "invalid operation")


class AuthCodeError(Exception):
    """Magister's login auth code is unavailable or rejected."""


class AuthCodeExtractionError(AuthCodeError):
    """Magister's login bundle no longer matches a supported auth-code format."""


def object_data(value):
    """Read optional nested objects without assuming null is a dictionary."""
    return value if isinstance(value, dict) else {}


def object_list(value):
    """Read optional nested lists, ignoring non-object entries."""
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def response_items(data, warnings, section, key="Items", required=()):
    """Keep valid records and explicitly report missing collections or invalid rows."""
    items = object_data(data).get(key)
    if not isinstance(items, list):
        warnings[section] = warnings.get(section, 0) + 1
        return []
    valid = [item for item in items if isinstance(item, dict) and item
             and all(isinstance(item.get(field), (int, str)) and item[field] != "" for field in required)]
    if skipped := len(items) - len(valid):
        warnings[section] = warnings.get(section, 0) + skipped
    return valid


def dehtml(html):
    """
    convert html to somewhat readable text.
    """
    if not isinstance(html, str):
        return None

    html = re.sub(r"</(?:p|li|ul|ol)>|<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    html = re.sub(r"<li\b[^>]*>", "• ", html, flags=re.IGNORECASE)
    html = re.sub(r"</td>\s*<td[^<>]*>", "\t", html)
    html = re.sub(r"</tr>", "\n", html)
    # special handling for <a href>: description first, then link.
    html = re.sub(r"<a[^<>]*\shref=([^<> ]+)[^<>]*>([^<>]*)</\s*a\s*>", lambda m:m[2]+' '+m[1]+' ', html, flags=re.DOTALL)
    html = re.sub(r"<\w[^<>]*\shref=([^<> ]+)[^<>]*>", lambda m:m[1] + ' ', html, flags=re.DOTALL)
    html = re.sub(r"<\w[^<>]*\ssrc=([^<> ]+)[^<>]*>", lambda m:m[1] + ' ', html, flags=re.DOTALL)
    html = re.sub(r"</?\w+[^<>]*>", "", html)
    html = re.sub(r"&nbsp;", " ", html)
    html = re.sub(r"\u00a0", " ", html)
    html = re.sub(r"&gt;", ">", html)
    html = re.sub(r"&lt;", "<", html)
    html = re.sub(r"&amp;", "&", html)
    # remove repeating links
    html = re.sub(r"""['"]?(http\S+?)['"]?(?:\s+['"]?\1['"]?)+""", lambda m:m[1], html, flags=re.DOTALL)
    html = re.sub(r"""['"]?(http\S+?)['"]?(?:\s+['"]?\1['"]?)+""", lambda m:m[1], html, flags=re.DOTALL)
    return html

# Berichten en mededelingen horen bij het account, niet bij een los kind.
BERICHTEN_PER_MAP = 5
BERICHTEN_MAP_LIMIT = 5


def _afzender_naam(item):
    """Afzender is normaal een object met 'naam', maar kan ook platte tekst zijn."""
    afzender = item.get("afzender")
    if isinstance(afzender, str):
        return afzender
    naam = object_data(afzender).get("naam")
    return naam if isinstance(naam, str) else ""


def _bericht_samenvatting(item):
    """Reduceer een bericht tot de velden die de integratie toont."""
    return {
        "onderwerp": item.get("onderwerp") or "",
        "afzender": _afzender_naam(item),
        "verzonden_op": datum(item.get("verzondenOp")),
        "is_gelezen": bool(item.get("isGelezen")),
        "heeft_bijlagen": bool(item.get("heeftBijlagen")),
    }


def _mededeling_samenvatting(item):
    """Reduceer een mededeling; dit endpoint is vaak leeg, dus velden zijn optioneel."""
    return {
        "onderwerp": item.get("onderwerp") or item.get("titel") or "",
        "afzender": _afzender_naam(item),
        "verzonden_op": datum(item.get("verzondenOp") or item.get("publicatieDatum")),
    }


def _berichten_samenvatting(mg, warnings):
    """Ongelezen-telling per map plus de nieuwste berichten van dit account."""
    if not object_data(mg.req("berichten")).get("links"):
        return None

    mappen_response = mg.req("berichten", "mappen", "alle")

    # Ouderaccounts mogen de berichtenmappen niet lezen; dat is geen fout.
    if object_data(mappen_response).get("fouttype") == "OnvoldoendePrivileges":
        return None

    mappen = response_items(
        mappen_response,
        warnings,
        "berichten_mappen",
        key="items",
        required=("id",),
    )
    ongelezen = 0
    map_overzicht = []
    recent = []

    for map_ in mappen[:BERICHTEN_MAP_LIMIT]:
        aantal = map_.get("aantalOngelezen")
        aantal = aantal if isinstance(aantal, int) else 0
        ongelezen += aantal
        naam = map_.get("naam") if isinstance(map_.get("naam"), str) else ""
        map_overzicht.append({"naam": naam, "ongelezen": aantal})

        berichten = response_items(
            mg.req(
                "berichten", "mappen", map_["id"], "berichten",
                dict(top=BERICHTEN_PER_MAP),
            ),
            warnings,
            "berichten",
            key="items",
        )
        for bericht in berichten:
            samenvatting = _bericht_samenvatting(bericht)
            samenvatting["map"] = naam
            recent.append((bericht.get("verzondenOp") or "", samenvatting))

    recent.sort(key=lambda paar: paar[0], reverse=True)
    return {
        "ongelezen": ongelezen,
        "mappen": map_overzicht,
        "laatste": [samenvatting for _, samenvatting in recent[:BERICHTEN_PER_MAP]],
    }


def _mededelingen_samenvatting(mg, warnings):
    """Aantal mededelingen plus de nieuwste."""
    data = mg.req("mededelingen", dict(top=BERICHTEN_PER_MAP))
    items = response_items(data, warnings, "mededelingen", key="items")
    totaal = object_data(data).get("totalCount")
    recent = [
        (item.get("verzondenOp") or item.get("publicatieDatum") or "", _mededeling_samenvatting(item))
        for item in items
    ]
    recent.sort(key=lambda paar: paar[0], reverse=True)
    return {
        "aantal": totaal if isinstance(totaal, int) else len(items),
        "laatste": [samenvatting for _, samenvatting in recent[:BERICHTEN_PER_MAP]],
    }


def studiewijzer_onderdelen(mg, kind_id, studiewijzer_id, onderdelen):
    """Fetch full section text; the overview only contains previews."""
    def fetch(onderdeel):
        # Each worker needs its own opener, but shares the current login.
        client = Magister(mg.args, rate_limit=mg._rate_limit)
        client.access_token = mg.access_token
        client.xsrftoken = mg.xsrftoken
        client._raw_dump = mg._raw_dump
        detail = client.req(
            "leerlingen", kind_id, "studiewijzers", studiewijzer_id,
            "onderdelen", onderdeel["Id"], {"gebruikMappenStructuur": "true"},
        )
        return {**onderdeel, **detail}

    # Bound concurrency to keep full section fetches within the script timeout.
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(fetch, onderdelen))


def datum(ts):
    """
    Strip the date's to a more reasonable string.
    """
    if not isinstance(ts, str) or not ts:
        return "?"
    if m := re.split(r"[-T:Z.]", ts):
        # voorzichtig: m[-1] kan soms leeg zijn; oorspronkelijke code gebruikte m[:-1]
        try:
            y, mo, d, H, M, S, us = map(int, m[:-1])
            localtz = datetime(y, mo, d, H, M, S).astimezone().tzinfo
            t = datetime(y, mo, d, H, M, S, tzinfo=timezone.utc)
            t = t.astimezone(localtz)
            return f"{t:%Y-%m-%d %H:%M:%S}"
        except Exception:
            # fallback: return original prefix
            return ts[:19]

    return ts[:19]

def ymd(ts):
    """
    Return just the date
    """
    return datum(ts)[:10]

def utctime(ts):
    if m := re.split(r"[-T:Z.]", ts):
        y, mo, d, H, M, S = map(int, m[:-1])
        return datetime(y, mo, d, H, M, S, tzinfo=timezone.utc)

def deltaymd(years=0, days=0, weeks=0):
    t = datetime.now()
    if years:
        t += timedelta(days=365*years)
    elif days:
        t += timedelta(days=days)
    elif weeks:
        t += timedelta(weeks=weeks)
    return "%04d-%02d-%02d" % (t.year, t.month, t.day)

AFSPRAAK_TYPE = {
    0: "",
    1: "Persoonlijk",
    2: "Algemeen",
    3: "Schoolbreed",
    4: "Stage",
    5: "Intake",
    6: "Roostervrij",
    7: "Kwt",
    8: "Standby",
    9: "Blokkade",
    10: "Overig",
    11: "Blokkade Lokaal",
    12: "Blokkade Klas",
    13: "Les",
    14: "Studiehuis",
    15: "Roostervrije Studie",
    16: "Planning",
    101: "Maatregelen",
    102: "Presenties",
    103: "ExamenRooster",
}

AFSPRAAK_STATUS = {
    0: "",
    1: "Geroosterd Automatisch",
    2: "Geroosterd Handmatig",
    3: "Gewijzigd",
    4: "Vervallen Handmatig",
    5: "Vervallen Automatisch",
    6: "In Gebruik",
    7: "Afgesloten",
    8: "Ingezet",
    9: "Verplaatst",
    10: "Gewijzigd en Verplaatst",
}

AFSPRAAK_INFO_TYPE = {
    0: "",
    1: "Huiswerk",
    2: "Proefwerk",
    3: "Tentamen",
    4: "Schriftelijke Overhoring",
    5: "Mondelinge Overhoring",
    6: "Informatie",
    7: "Aantekening",
}

def infotstr(t, typenames):
    if not isinstance(typenames, dict):
        return "??"

    try:
        i = int(t)
    except (TypeError, ValueError):
        return "??"

    return typenames.get(i, "??")


def generate_totp(secret_b32):
    """Generate a 6-digit TOTP code from a base32-encoded secret."""
    cleaned = secret_b32.replace(" ", "").upper()
    padding = (8 - len(cleaned) % 8) % 8
    cleaned += "=" * padding
    key = base64.b32decode(cleaned)
    counter = int(time_mod.time()) // 30
    msg = struct.pack(">Q", counter)
    h = hmac.new(key, msg, hashlib.sha1).digest()
    offset = h[-1] & 0x0F
    code_int = struct.unpack(">I", h[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(code_int % 1000000).zfill(6)


class _RateLimitReached(TimeoutError):
    def __init__(self, seconds: int):
        self.seconds = max(1, min(seconds, 300))
        super().__init__(f"Magister rate limit reached; retry in {self.seconds}s")


class _RateLimit:
    """Share a server cooldown between requests in one fetch."""

    def __init__(self):
        self._lock = Lock()
        self._resume_at = 0.0
        # Leave time for HTTP requests within the 90-second subprocess timeout.
        self._retry_deadline = time_mod.monotonic() + 65

    def defer(self, seconds: int) -> None:
        with self._lock:
            # Allow for the server reporting a rounded number of seconds.
            self._resume_at = max(self._resume_at, time_mod.monotonic() + seconds + 1)

    def wait(self) -> None:
        while True:
            with self._lock:
                delay = self._resume_at - time_mod.monotonic()
                if delay <= 0:
                    return
                if self._resume_at > self._retry_deadline:
                    raise _RateLimitReached(ceil(delay))
            time_mod.sleep(delay)


class Magister:
    """
    object encapsulating all magister functionality.
    """
    def __init__(self, args, *, rate_limit: _RateLimit | None = None):
        self.args = args
        self._rate_limit = rate_limit if rate_limit is not None else _RateLimit()
        self.xsrftoken = args.xsrftoken
        self.access_token = args.accesstoken
        self.magisterserver = args.magisterserver
        self.schoolserver = args.schoolserver
        self.cj = http.cookiejar.CookieJar()
        handlers: list[urllib.request.BaseHandler] = [
            urllib.request.HTTPCookieProcessor(self.cj)
        ]
        if args.debug:
            handlers.append(urllib.request.HTTPSHandler(debuglevel=1))
        self.opener = urllib.request.build_opener(*handlers)
        self._raw_dump = {} if getattr(args, 'dump_raw', None) else None

    def logprint(self, *args):
        # In JSON-modus altijd stil zijn; en alleen loggen als debug True.
        if not getattr(self.args, "debug", False) or getattr(self.args, "json", False):
            return
        safe_args = []
        for arg in args:
            if isinstance(arg, str):
                # Verberg wachtwoorden en tokens in logs
                arg = re.sub(r'("password":\s*")[^"]*"', r'\1***"', arg)
                arg = re.sub(r'(access_token=)[^&\s]*', r'\1***', arg)
            safe_args.append(arg)
        print(*safe_args)

    def _read_response(self, req, *, allow_http_error: bool = False, **kwargs) -> tuple[Any, bytes]:
        started = time_mod.monotonic()
        try:
            try:
                response = self.opener.open(req, timeout=15, **kwargs)
            except urllib.error.HTTPError as e:
                if not allow_http_error or e.code == 401:
                    raise
                self.logprint("!", str(e))
                response = e
            with response:
                raw = response.read()
        except (TimeoutError, urllib.error.URLError) as err:
            if isinstance(err, urllib.error.URLError) and not isinstance(err.reason, TimeoutError):
                raise
            # Omit URL paths, query parameters and response bodies from diagnostics.
            host = urllib.parse.urlsplit(req.full_url).hostname
            elapsed = time_mod.monotonic() - started
            raise TimeoutError(f"Magister request to {host} timed out after {elapsed:.1f}s") from None
        return response, raw

    def httpreq(self, url: str, data=None) -> Any:
        """
        Generic http request function.
        Does a http-POST when the 'data' argument is present.

        Adds the nesecesary xsrf and auth headers.
        """
        self.logprint(">", url)
        hdrs = { }
        if data and type(data)==str:
            data = data.encode('utf-8')
        if data and data[:1] in (b'{', b'['):
            hdrs["Content-Type"] = "application/json"
        if self.xsrftoken:
            hdrs["X-XSRF-TOKEN"] = self.xsrftoken
        if self.access_token:
            hdrs['Authorization'] = 'Bearer ' + self.access_token
        req = urllib.request.Request(url, headers=hdrs)
        kwargs = dict()
        if data:
            kwargs["data"] = data
        response, raw = self._read_response(req, allow_http_error=True, **kwargs)
        status = getattr(response, "status", None)
        if status is None:
            status = getattr(response, "code", None)
        ctype = response.headers.get("content-type", "")
        is_json = "application/json" in ctype
        if status in (401, 403) and not is_json:
            raise urllib.error.HTTPError(
                url, status, "Magister authorization failed", response.headers, None
            )
        if status in (502, 503, 504) and not is_json:
            raise TimeoutError(f"Magister server returned HTTP {status}")
        if status == 429 or is_json:
            try:
                js = json.loads(raw) if is_json else None
            except ValueError:
                if status != 429:
                    raise
                js = None
            details = object_data(js)
            if status == 429 or "rate limit" in str(details.get("message", "")).lower():
                seconds = details.get("secondsLeft")
                if not isinstance(seconds, (int, float)) or not seconds > 0:
                    retry_after = response.headers.get("Retry-After", "").strip()
                    seconds = int(retry_after) if retry_after.isdecimal() else 17
                raise _RateLimitReached(ceil(min(seconds, 300)))
            # alleen loggen als debug én niet json-uitvoer
            if getattr(self.args, "debug", False) and not getattr(self.args, "json", False):
                self.logprint(js)
                self.logprint()
            return js
        # niet-json content
        if getattr(self.args, "debug", False) and not getattr(self.args, "json", False):
            self.logprint(raw)
            self.logprint()
        return raw

    def extractxsrf(self):
        """
        Find the XSRF token in the CookieJar
        """
        for c in self.cj:
            if c.name == "XSRF-TOKEN":
                return c.value

    def httpredirurl(self, url: str, data=None) -> tuple[str, bytes]:
        """
        request 'url', obtaining both the final result, and final redirected-to URL.
        """
        self.logprint(">", url)
        hdrs = { }
        if data and data[:1] in (b'{', b'['):
            hdrs["Content-Type"] = "application/json"
        req = urllib.request.Request(url, headers=hdrs)
        kwargs = dict()
        if data:
            kwargs["data"] = data
        response, raw = self._read_response(req, **kwargs)
        if getattr(self.args, "debug", False) and not getattr(self.args, "json", False):
            self.logprint(raw)
            self.logprint()
        return response.url, raw

    def extract_account_url(self, html):
        """
        Find the name of the account-XXXXX.js file.
        """
        if m := re.search(r'js/account-\w+\.js', html):
            return f"https://{self.magisterserver}/{m.group(0)}"

    def extract_authcode(self, js):
        """Extract the authCode from the account JavaScript bundle."""
        if m := re.search(r'\(\w=\["([0-9a-f",]+?)"\],\["([0-9",]+)"\]\.map', js):
            codes = m.group(1).split('","')
            idxes = [int(_) for _ in m.group(2).split('","')]
            if all(index < len(codes) for index in idxes):
                return "".join(codes[index] for index in idxes)

        identifier = r'[A-Za-z_$][\w$]*'
        quoted_index = r"""(?:`[0-9]+`|"[0-9]+"|'[0-9]+')"""
        pattern = (
            rf'let\s+(?P<array>{identifier})=\[(?P<names>{identifier}(?:,{identifier})*)\];'
            rf'return\[(?P<indices>{quoted_index}(?:,{quoted_index})*)\]'
            rf'\.map\((?P<arg>{identifier})=>(?P=array)\[parseInt\((?P=arg)\)\|\|0\]\)'
            r"""\.join\((?P<quote>[`"'])(?P=quote)\)"""
        )
        for match in re.finditer(pattern, js):
            names = match.group("names").split(",")
            indices = [int(value) for value in re.findall(r'\d+', match.group("indices"))]
            if any(index >= len(names) for index in indices):
                continue
            parts = []
            for index in indices:
                name = re.escape(names[index])
                values = {
                    assignment.group("value")
                    for assignment in re.finditer(
                        rf"""(?<![\w$.]){name}\s*=\s*(?P<quote>[`"'])"""
                        r"""(?P<value>[0-9a-f]+)(?P=quote)""",
                        js,
                    )
                }
                if len(values) != 1:
                    break
                parts.append(values.pop())
            else:
                return "".join(parts)

        override = getattr(self.args, "authcode", None)
        if override and override != "00000000000000000000000000000000":
            print("Could not extract Magister auth code; using configured override", file=sys.stderr)
            return override
        raise AuthCodeExtractionError(
            "Could not extract Magister auth code from login bundle; "
            "the integration may need an update"
        )

    def extract_oidc_config(self, js):
        """
        Decode the javascript containing the oidc config.
        """
        cfg = dict()
        for line in re.split(r'[\r\n]+', js):
            if not line: continue
            if m := re.match(r'\s*(\w+):\s*(.*),?$', line):
                key, value = m.groups()
                value = re.sub(r'\' \+ window\.location\.hostname', f"{self.schoolserver}'", value)
                value = re.sub(r'\' \+ \'', "", value)
                if value == 'false':
                    value = False
                elif value == 'true':
                    value = True
                elif m2 := re.match(r'\'(.*)\',?$', value):
                    value = m2.group(1)
                cfg[key] = value;
        return cfg

    def login(self, username, password):
        """
        Authenticate to the magister server using username and password.
        """
        openidcfg = self.httpreq(f"https://{self.magisterserver}/.well-known/openid-configuration")
        if not openidcfg:
            if not getattr(self.args, "json", False):
                print("could not get magister openid config")
            return False
        oidcjs = self.httpreq(f"https://{self.schoolserver}/oidc_config.js")
        if not oidcjs:
            if not getattr(self.args, "json", False):
                print("could not get school config")
            return False
        oidccfg = self.extract_oidc_config(oidcjs.decode('utf-8'))

        params = dict(
            client_id= oidccfg["client_id"],
            redirect_uri= oidccfg["redirect_uri"],
            response_type= oidccfg["response_type"],
            scope= "openid profile",
            state= "11111111111111111111111111111111",
            nonce= "11111111111111111111111111111111",
            acr_values= oidccfg["acr_values"],
        )

        self.logprint("\n---- auth ----")

        # sets the XSRF-TOKEN cookie
        sessionurl, html = self.httpredirurl(openidcfg["authorization_endpoint"] + "?" + urllib.parse.urlencode(params))

        self.xsrftoken = self.extractxsrf()
        if self.args.verbose and not getattr(self.args, "json", False):
            print(f"-> xsrf = {self.xsrftoken}")

        self.logprint("\n---- account.js ----")
        accountjs_url = self.extract_account_url(html.decode('utf-8'))
        if not accountjs_url:
            if not getattr(self.args, "json", False):
                print("could not get account.js url")
            return False
        actjs = self.httpreq(accountjs_url)

        authcode = self.extract_authcode(actjs.decode('utf-8'))
        if self.args.verbose and not getattr(self.args, "json", False):
            print("-> authcode =", authcode)

        # extract sessionid from redirect-url
        qs = sessionurl[sessionurl.find('?')+1:]
        sessioninfo = urllib.parse.parse_qs(qs)

        self.logprint(sessioninfo)
        self.logprint()

        self.logprint("\n---- current ----")
        d: dict[str, Any] = dict(
            sessionId= sessioninfo["sessionId"][0],
            returnUrl= sessioninfo["returnUrl"][0],
            authCode= authcode,
        )

        def check_authcode(response):
            if isinstance(response, dict) and response.get("error") == "AuthCodeValidation":
                raise AuthCodeError(
                    "Magister rejected the login auth code; the integration may need an update"
                )

        r = self.httpreq(f"https://{self.magisterserver}/challenges/current", json.dumps(d))
        check_authcode(r)

        def skip_fido_promo(r):
            """Skip Magister's passkey promo ("pairfidopromo").

            Magister can show it right after the password step or, for accounts
            with 2FA, after the soft-token step (#46).
            """
            if r.get('action') != 'pairfidopromo':
                return r
            self.logprint("\n---- skip pair-fido promo ----")
            # Keep the existing username/password/session fields on `d`.
            d["reason"] = "non-user-verifying-platform-authenticator"
            d["userVerifyingPlatformAuthenticator"] = None
            return self.httpreq(f"https://{self.magisterserver}/challenges/skip-pair-fido-promo", json.dumps(d))

        def select_user(r):
            """Answer Magister's account selector.

            One login can map to several users. Magister then returns
            ``action: userselector`` with a ``users`` list of ``{id, username}``
            entries and expects ``action: select-user`` with the chosen id.
            """
            if r.get('action') != 'userselector':
                return r

            users = [u for u in (r.get('users') or []) if isinstance(u, dict)]
            wanted = str(getattr(self.args, "username", "") or "").strip().lower()
            chosen = next(
                (
                    u for u in users
                    if str(u.get("username", "")).strip().lower() == wanted
                ),
                None,
            )
            if chosen is None and users:
                chosen = users[0]

            if chosen is None:
                print(
                    "Magister asked to select an account, but returned no user list",
                    file=sys.stderr,
                )
                return {"error": "userselector"}

            user_id = chosen.get("id")
            if user_id in (None, ""):
                print(
                    "Magister asked to select an account, but returned no account id",
                    file=sys.stderr,
                )
                return {"error": "userselector"}

            self.logprint("\n---- select user ----")
            self.logprint(
                "accounts:", [u.get("username") or "?" for u in users],
                "->", chosen.get("username") or "?",
            )
            payload = {
                "sessionId": d["sessionId"],
                "returnUrl": d["returnUrl"],
                "authCode": d["authCode"],
                "userId": user_id,
            }
            return self.httpreq(
                f"https://{self.magisterserver}/challenges/select-user",
                json.dumps(payload),
            )

        def resolve_challenges(r):
            """Handle intermediate challenges until Magister continues the flow."""
            for _ in range(6):
                if not isinstance(r, dict):
                    return r
                action = r.get('action')
                if action == 'pairfidopromo':
                    r = skip_fido_promo(r)
                elif action == 'userselector':
                    r = select_user(r)
                else:
                    return r
            return r

        d["username"] = username

        self.logprint("\n---- username ----")
        r = self.httpreq(f"https://{self.magisterserver}/challenges/username", json.dumps(d))
        check_authcode(r)
        if r.get('error'):
            if not getattr(self.args, "json", False):
                print("ERROR '%s'" % r['error'])
            return False
        r = resolve_challenges(r)

        d["password"] = password
        # The web app always sends these two flags. Asking to skip the passkey
        # promo up front avoids an extra challenge round-trip.
        d["userSkippedFido"] = True
        d["userWantsToPairSoftToken"] = False

        self.logprint("\n---- password ----")
        r = self.httpreq(f"https://{self.magisterserver}/challenges/password", json.dumps(d))


        if r.get('action') == "changepassword":
            print("ERROR Magister wants you to change your password!!")
            return
        r = resolve_challenges(r)


        if r.get('action') in ('soft-token', 'softtoken'):
            totp_secret = getattr(self.args, 'totp_secret', None)
            if not totp_secret:
                if not getattr(self.args, "json", False):
                    print("ERROR: 2FA (TOTP) required but no totp_secret provided")
                else:
                    print("2FA (TOTP) required but no totp_secret provided", file=sys.stderr)
                return False
            totp_code = generate_totp(totp_secret)
            d["Code"] = totp_code
            r = self.httpreq(f"https://{self.magisterserver}/challenges/soft-token", json.dumps(d))
            r = resolve_challenges(r)


        if not r.get('redirectURL') or r.get('error'):
            if r.get('action'):
                if not getattr(self.args, "json", False):
                    print("'%s' requested -> visit website" % r['action'])
                else:
                    print("Unhandled login action: '%s'" % r['action'], file=sys.stderr)
                return False
            if not getattr(self.args, "json", False):
                print("ERROR '%s'" % r.get('error'))
            else:
                print("Login error: %s" % r.get('error'), file=sys.stderr)
            return False

        self.logprint("\n---- callback ----")
        url, html = self.httpredirurl(f"https://{self.magisterserver}" + r["redirectURL"])
        if not getattr(self.args, "json", False):
            print(">>> Redirect URL after login:", url)

        if '#' not in url:
            if not getattr(self.args, "json", False):
                print("ERROR: Redirect URL does not contain a fragment (#). Login may have failed.")
                print(f"URL was: {url}")
            return False
        _, qs = url.split('#', 1)

        fragments = urllib.parse.parse_qs(qs)
        self.access_token = fragments["access_token"][0]
        if self.args.verbose and not getattr(self.args, "json", False):
            print(f" -> access = {self.access_token}")

        return True

    def req(self, *args):
        """
        Generic 'school' request method, converts and concats all argments automatically.
        With the last argument optionally a dict, when a querystring is needed.
        """
        tag = []
        for v in args:
            if type(v)==str and re.match(r'^[a-z]+$', v):
                tag.append(v)

        self.logprint(f"\n---- {'.'.join(tag)} ---")

        qs = ""
        if args and type(args[-1])==dict:
            querydict = args[-1]
            args = args[:-1]
            qs = "?" + urllib.parse.urlencode(querydict)

        path = "/".join(str(_) for _ in args)
        url = f"https://{self.schoolserver}/api/{path}{qs}"
        response: Any = None
        for attempt in range(3):
            self._rate_limit.wait()
            try:
                response = self.httpreq(url)
            except _RateLimitReached as error:
                self._rate_limit.defer(error.seconds)
                if attempt == 2:
                    raise
            else:
                break
        if self._raw_dump is not None:
            self._raw_dump.setdefault(path + qs, response)

        if isinstance(response, (bytes, str)):
            text = response.decode("utf-8", "ignore") if isinstance(response, bytes) else response
            if text.strip().lower() in SESSION_EXPIRED_RESPONSES:
                raise RuntimeError("Magister session expired")
        if not isinstance(response, dict):
            print(f"! geen JSON-antwoord voor {'.'.join(tag)}", file=sys.stderr)
            return {}

        return response

    def getlink(self, link):
        """
        request the link specified in the 'link' dictionary.
        """
        if not link:
            return
        return self.httpreq(f"https://{self.schoolserver}{link['href']}")

def loadconfig(cfgfile):
    """
    Load config from .magisterrc
    """
    try:
        with open(cfgfile, 'r') as fh:
            txt = fh.read()
        txt = "[root]\n" + txt
        import configparser
        config = configparser.ConfigParser()
        config.read_string(txt)
        return config
    except FileNotFoundError:
        return None

def applyconfig(cfg, args):
    """
    Apply the configuration read from .magisterrc to the `args` dictionary,
    which is used to configure everything.
    """
    if not args.username and cfg:
        args.username = cfg.get('root', 'user')
    if not args.password and cfg:
        args.password = cfg.get('root', 'pass')
    if not args.schoolserver and cfg:
        args.schoolserver = cfg.get('root', 'school')
    if not args.authcode and cfg:
        args.authcode = cfg.get('root', 'authcode')

def apply_auth_config(cfg, args):
    if args.accesstoken:
        return
    exptime = utctime(cfg.get('root', 'expires')) if cfg else None
    if not exptime:
        return
    now = datetime.now().astimezone(timezone.utc)
    if exptime <= now + timedelta(minutes=5):
        return
    args.accesstoken = cfg.get('root', 'accesstoken')

def store_access_token(cache: str | Path, token: str) -> None:
    import base64
    import json
    from datetime import datetime, timezone, timedelta

    now = datetime.now(timezone.utc)

    def base64url_decode(input):
        """Decode base64url (JWT-style) to bytes."""
        if isinstance(input, str):
            input = input.encode('ascii')
        rem = len(input) % 4
        if rem > 0:
            input += b'=' * (4 - rem)  # add padding
        return base64.b64decode(input.replace(b'-', b'+').replace(b'_', b'/'))

    try:
        f = token.split(".")
        if len(f) >= 2:
            # Decode the payload (f[1])
            payload = base64url_decode(f[1])
            j = json.loads(payload)
            exp = datetime.fromtimestamp(j["exp"], tz=timezone.utc)
        else:
            exp = now + timedelta(hours=1)
    except Exception:
        exp = now + timedelta(hours=1)

    with open(cache, "w+") as fh:
        print(f"expires={exp:%Y-%m-%dT%H:%M:%SZ}", file=fh)
        print(f"accesstoken={token}", file=fh)

def invalidate_access_token(cache: str | Path) -> None:
    """Remove a cached access token after it is rejected by Magister."""
    try:
        Path(cache).unlink()
    except FileNotFoundError:
        pass

def safe_datum_field(item, *keys):
    """Return first found datum from item for given keys (passes through datum())."""
    for k in keys:
        v = item.get(k)
        if v:
            return datum(v)
    return "?"

def _herhaling(item):
    """Return the Herhaling object of an appointment, or an empty dict."""
    return object_data(item.get("Herhaling"))


def _is_herhalend(item):
    """True when Magister marks the appointment as a recurring series."""
    return bool(_herhaling(item)) or bool(item.get("HerhaalStatus"))


def _is_elke_werkdag(item):
    """True when the appointment repeats on every working day of the year.

    Magister uses this for background bookings such as "Studie na school" in a
    study room: they are free to attend, so they must not count as school time.
    """
    dagelijks = object_data(_herhaling(item).get("Dagelijks"))
    return bool(dagelijks.get("IsElkeWerkdag"))


def _appointment_category(item):
    """Classify an appointment as a lesson, a real appointment or a booking.

    Magister uses soort "Algemeen" for two very different things:

    - a real appointment the child has to attend (a nulmeting, a mentor
      meeting), which always carries a subject or a teacher;
    - a room or group booking that is optional or background information
      ("Studie na school" in a study room, an evening booked as "10 leerlingen"),
      which carries neither.

    Exposing the difference lets the dashboard and templates filter on it,
    instead of every consumer having to redo this check.
    """
    if infotstr(item.get("Type", 0), AFSPRAAK_TYPE) == "Les":
        return "les"
    has_subject = bool(item.get("Vak")) or bool(object_list(item.get("Vakken")))
    has_teacher = bool(item.get("Docent")) or bool(object_list(item.get("Docenten")))
    return "afspraak" if (has_subject or has_teacher) else "boeking"


def _map_rooster_item(item, appointment_history, kindid):
    """Map een afspraak-/roosterwijziging-item naar de sensor-dict."""
    return {
        "start": safe_datum_field(item, "Start", "Datum"),
        "einde": safe_datum_field(item, "Eind", "Einde"),
        "status": infotstr(item.get("Status", 0), AFSPRAAK_STATUS),
        "soort": infotstr(item.get("Type", 0), AFSPRAAK_TYPE),
        "type": infotstr(item.get("InfoType", 0), AFSPRAAK_INFO_TYPE),
        "lokaal": ", ".join(
            dict.fromkeys(  # Lokatie repeats the first Lokalen entry
                filter(
                    None,
                    [item.get("Lokatie")]
                    + [l.get("Naam") for l in object_list(item.get("Lokalen"))],
                )
            )
        ),
        "omschrijving": item.get("Omschrijving", ""),
        "opmerking": item.get("Opmerking") or "",
        "inhoud": dehtml(item.get("Inhoud", "")),
        "is_online": bool(item.get("IsOnlineDeelname", False)),
        "duurt_hele_dag": bool(item.get("DuurtHeleDag", False)),
        "vak": ", ".join(filter(None, ([object_data(item.get("Vak")).get("Naam")] if item.get("Vak") else []) + [v.get("Naam") for v in object_list(item.get("Vakken"))])),
        "vak_id": ", ".join(filter(None, ([str(object_data(item.get("Vak")).get("Id"))] if item.get("Vak") else []) + [str(v.get("Id")) for v in object_list(item.get("Vakken"))])),
        "docent": ", ".join(filter(None, ([object_data(item.get("Docent")).get("Naam")] if item.get("Docent") else []) + [d.get("Naam") for d in object_list(item.get("Docenten"))])),
        "docentcode": ", ".join(filter(None, ([object_data(item.get("Docent")).get("Docentcode")] if item.get("Docent") else []) + [d.get("Docentcode") for d in object_list(item.get("Docenten"))])),
        "is_huiswerk": item.get("InfoType", 0) == 1,
        "is_afgerond": bool(item.get("Afgerond", False)),
        "is_uitval": "Vervallen" in (infotstr(item.get("Status", 0), AFSPRAAK_STATUS)),
        "was_afwijkend": _remember_was_afwijkend(appointment_history, kindid, item),
        "lesuurstart": item.get("LesuurVan"),
        "lesuureinde": item.get("LesuurTotMet"),
        # Herhaling onderscheidt terugkerende achtergronditems (bijv. "Studie na
        # school", elke werkdag in een lokaal) van echte afspraken. Zonder dit
        # veld is dat verschil in Home Assistant niet te zien.
        "herhalend": _is_herhalend(item),
        "herhalend_elke_werkdag": _is_elke_werkdag(item),
        "categorie": _appointment_category(item),
    }

def _appointment_key(kind_id, item):
    """Return a stable key for remembering an appointment's history."""
    item_id = item.get("Id") or item.get("ID")
    if item_id:
        return f"{kind_id}:{item_id}"
    vak = item.get("Vak")
    vak_naam = vak.get("Naam", "") if isinstance(vak, dict) else vak or ""
    parts = (
        kind_id,
        item.get("Start") or item.get("Datum") or "",
        item.get("Einde") or item.get("Eind") or "",
        item.get("Omschrijving") or "",
        vak_naam,
    )
    return "|".join(str(part) for part in parts)

HISTORY_LIMIT = 5000

def _remember_was_afwijkend(history, kind_id, item):
    """Keep an appointment marked as changed after Magister overwrites Status."""
    key = _appointment_key(kind_id, item)
    current = item.get("Status", 0) not in (0, 1, 2, 6, 7, 8)
    if current:
        history[key] = True
        if len(history) > HISTORY_LIMIT:
            for old_key in list(history)[: len(history) - HISTORY_LIMIT]:
                del history[old_key]
    return current or history.get(key, False)

def _load_appointment_history(cache_path, history_file=None):
    if history_file:
        path = Path(history_file)
    else:
        cache_path = Path(cache_path)
        path = cache_path.with_name(
            cache_path.name.replace(".magister_auth_cache", ".magister_appointment_history") + ".json"
        )
    try:
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        return path, data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return path, {}

def _save_appointment_history(path, history):
    try:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            json.dump(history, fh)
    except OSError:
        pass

def main():
    parser = argparse.ArgumentParser(description='Magister info dump')
    parser.add_argument('--debug', '-d', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--json', action='store_true', help='output as JSON only')
    parser.add_argument('--config', help=argparse.SUPPRESS)
    parser.add_argument('--cache', help=argparse.SUPPRESS)
    parser.add_argument('--verbose', action='store_true')

    # 'internal' options.
    parser.add_argument('--xsrftoken', help=argparse.SUPPRESS)
    parser.add_argument('--accesstoken', help=argparse.SUPPRESS)
    parser.add_argument('--username', help=argparse.SUPPRESS)
    parser.add_argument('--password', help=argparse.SUPPRESS)
    parser.add_argument("--authcode", help=argparse.SUPPRESS)
    parser.add_argument('--schoolserver', help=argparse.SUPPRESS)
    parser.add_argument('--magisterserver', default='accounts.magister.net', help=argparse.SUPPRESS)
    parser.add_argument('--totp-secret', help=argparse.SUPPRESS)
    parser.add_argument('--days-back', type=int, default=0, help=argparse.SUPPRESS)
    parser.add_argument('--days-forward', type=int, default=14, help=argparse.SUPPRESS)
    parser.add_argument('--history-file', help=argparse.SUPPRESS)
    parser.add_argument('--inspect-homework', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--dump-raw', help=argparse.SUPPRESS)
    args = parser.parse_args()

    if not args.config:
        script_dir = Path(__file__).parent
        local_config = script_dir / ".magisterrc"
        args.config = local_config if local_config.exists() else Path.home() / ".magisterrc"

    # Config laden - we doen dit eerst om username/schoolserver te krijgen voor cache naam
    cfg = None
    if args.config.exists():
        try:
            cfg = loadconfig(args.config)
            if cfg:
                applyconfig(cfg, args)
        except Exception as e:
            if not args.json:
                print(f"config: {e}")
    elif not args.json:
        print(f"Config file not found: {args.config}")

    # Credentials via environment variables als fallback (niet via CLI-argumenten)
    if not args.username:
        args.username = os.environ.get("MAGISTER_USERNAME")
    if not args.password:
        args.password = os.environ.get("MAGISTER_PASSWORD")
    if not getattr(args, "totp_secret", None):
        args.totp_secret = os.environ.get("MAGISTER_TOTP_SECRET")

    # Cache naam bepalen - maak per schoolserver + username uniek om conflicts te voorkomen
    if not args.cache:
        script_dir = Path(__file__).parent
        cache_suffix = ""
        if args.schoolserver and args.username:
            # Sanitize filename characters
            safe_school = args.schoolserver.replace('.', '_').replace('@', '_').replace('/', '_')
            safe_user = args.username.replace('.', '_').replace('@', '_').replace('/', '_')
            cache_suffix = f"_{safe_school}_{safe_user}"

        cache_name = f".magister_auth_cache{cache_suffix}"
        local_cache = script_dir / cache_name
        args.cache = local_cache if local_cache.exists() else Path.home() / cache_name

    # Cache laden
    accesstoken_before_cache = bool(args.accesstoken)
    acfg = None
    if args.cache.exists():
        try:
            acfg = loadconfig(args.cache)
            if acfg:
                apply_auth_config(acfg, args)
        except Exception as e:
            if not args.json:
                print(f"cache: {e}")

    mg = Magister(args)

    used_cached_token = bool(args.accesstoken) and not accesstoken_before_cache
    if not args.accesstoken:
        if not mg.login(args.username, args.password):
            if not args.json:
                print("Login failed")
            else:
                print("Login failed", file=sys.stderr)
                print(AUTH_FAILED_MARKER, file=sys.stderr)
            sys.exit(EXIT_AUTH_FAILED)
        if not mg.access_token or mg.access_token == "":
            if not args.json:
                print("Login appeared to succeed, but no access token was received.")
            else:
                print("Login appeared to succeed, but no access token was received.", file=sys.stderr)
                print(AUTH_FAILED_MARKER, file=sys.stderr)
            sys.exit(EXIT_AUTH_FAILED)
        store_access_token(args.cache, mg.access_token)

    # JSON output voor Home Assistant
    output_data = {
        "last_update": datetime.now().isoformat(),
        "kinderen": {},
        "cijfers": {},
        "voortgangscijfers": {},
        "absenties": {},
        "opdrachten": {},
        "studiewijzers": {},
        "activiteiten": {},
        "berichten": {},
        "mededelingen": {}
    }

    history_path, appointment_history = _load_appointment_history(args.cache, getattr(args, "history_file", None))

    try:
        d = mg.req("account")
        person = object_data(d.get("Persoon"))
        if not isinstance(person.get("Id"), (int, str)) or person["Id"] == "":
            raise ValueError("Magister account response has no valid person ID")
    except (urllib.error.HTTPError, RuntimeError, ValueError):
        if not used_cached_token:
            raise
        invalidate_access_token(args.cache)
        args.accesstoken = None
        mg = Magister(args, rate_limit=mg._rate_limit)
        if not mg.login(args.username, args.password):
            if getattr(args, "json", False):
                print("Login failed after cached Magister session was rejected", file=sys.stderr)
                print(AUTH_FAILED_MARKER, file=sys.stderr)
            sys.exit(EXIT_AUTH_FAILED)
        if not mg.access_token:
            if getattr(args, "json", False):
                print("Login returned no access token after cached session was rejected", file=sys.stderr)
                print(AUTH_FAILED_MARKER, file=sys.stderr)
            sys.exit(EXIT_AUTH_FAILED)
        store_access_token(args.cache, mg.access_token)
        d = mg.req("account")
        person = object_data(d.get("Persoon"))
        if not isinstance(person.get("Id"), (int, str)) or person["Id"] == "":
            raise ValueError("Magister account response has no valid person ID")

    k = mg.req("personen", person["Id"], "kinderen")
    warnings = {}
    if k.get("Fouttype") == "OnvoldoendePrivileges":
        # Student accounts cannot list children.
        kinderen = [person]
    else:
        kinderen = response_items(k, warnings, "kinderen", required=("Id",))
        if warnings or not kinderen or k.get("Fouttype"):
            raise ValueError("Magister children response has no valid student list")

    for kind in kinderen:
        kind_naam = " ".join(
            v for k in ('Roepnaam', 'Tussenvoegsel', 'Achternaam')
            if (v := kind.get(k, ''))
        )
        kind_data = {
            "naam": kind_naam,
            "klas": "",
            "profiel": ""
        }
        kindid = kind["Id"]

        # Aanmeldingen
        x = response_items(mg.req("personen", kindid, "aanmeldingen"), warnings, "aanmeldingen")
        kind_data["aanmeldingen"] = [
            {
                "start": datum(item.get("Start")),
                "einde": datum(item.get("Einde")),
                "lesperiode": item.get("Lesperiode"),
                "studie": object_data(item.get("Studie")).get("Omschrijving", "") if item.get("Studie") else ""
            }
            for item in x
        ]

        # Huidige klas en profiel uit de actieve aanmelding
        nu = datetime.now().date()
        actieve_aanmelding = None
        for m in x:
            try:
                s = datetime.strptime((m.get("Start") or "")[:10], "%Y-%m-%d").date()
                e = datetime.strptime((m.get("Einde") or "")[:10], "%Y-%m-%d").date()
            except Exception:
                continue
            if s <= nu <= e:
                actieve_aanmelding = m
        if actieve_aanmelding is None and x:
            actieve_aanmelding = x[-1]
        if actieve_aanmelding:
            kind_data["klas"] = object_data(actieve_aanmelding.get("Groep")).get("Omschrijving", "")
            kind_data["profiel"] = actieve_aanmelding.get("Profiel") or ""

        # Rooster data: determine lesperiode as before
        days_back = getattr(args, 'days_back', 0)
        days_forward = getattr(args, 'days_forward', 14)
        start_date = deltaymd(days=-days_back) if days_back else deltaymd()
        end_date = deltaymd(days=days_forward)

        params = dict(van=start_date, tot=end_date)
        target_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        lesperiode = None

        for meld in x:
            if "Start" not in meld or "Eind" not in meld:
                continue
            try:
                start_aanm = datetime.strptime(meld["Start"][:10], "%Y-%m-%d").date()
                einde_aanm = datetime.strptime(meld["Eind"][:10], "%Y-%m-%d").date()
            except Exception:
                continue
            if start_aanm <= target_date <= einde_aanm:
                omschrijving = meld.get("Omschrijving", "")
                lesperiode = omschrijving.split()[0] if omschrijving else None
                break

        if not lesperiode and x:
            last = x[-1]
            lesperiode = last.get("Lesperiode")

        if lesperiode:
            params["lesperiode"] = lesperiode

        afspraken = mg.req("personen", kindid, "afspraken", params)
        wijzigingen = mg.req("personen", kindid, "roosterwijzigingen", params)

        afspraken = response_items(afspraken, warnings, "afspraken")
        wijzigingen = response_items(wijzigingen, warnings, "roosterwijzigingen")

        if getattr(args, 'inspect_homework', False):
            hw = [item for item in afspraken if item.get("InfoType", 0) == 1]
            print(json.dumps(hw[:3], indent=2, ensure_ascii=False, default=str))
            sys.exit(0)

        kind_data["afspraken"] = [
            _map_rooster_item(item, appointment_history, kindid)
            for item in afspraken
        ]

        kind_data["wijzigingen"] = [
            _map_rooster_item(item, appointment_history, kindid)
            for item in wijzigingen
        ]

        # Issue #37: sommige scholen geven vervallen lessen niet terug in
        # /roosterwijzigingen. Voeg uitval uit /afspraken toe die er nog niet in zit.
        wijziging_ids = {it.get("Id") for it in wijzigingen if it.get("Id") is not None}
        for item in afspraken:
            if item.get("Id") in wijziging_ids:
                continue
            if "Vervallen" not in infotstr(item.get("Status", 0), AFSPRAAK_STATUS):
                continue
            kind_data["wijzigingen"].append(_map_rooster_item(item, appointment_history, kindid))

        # Opdrachten ophalen (losse sensor; niet gebruikt voor huiswerk-afgerond)
        opdr_data = mg.req("personen", kindid, "opdrachten")

        # Tel statistieken
        vandaag = datetime.now().strftime('%Y-%m-%d')
        kind_data["aantal_afspraken_vandaag"] = len([
            a for a in kind_data["afspraken"]
            if a["start"].startswith(vandaag)
        ])
        huiswerk = [a for a in kind_data["afspraken"] if a["is_huiswerk"]]
        kind_data["aantal_huiswerk_totaal"] = len(huiswerk)
        kind_data["aantal_huiswerk"] = len([a for a in huiswerk if not a.get("is_afgerond")])

        # Volgende afspraak
        toekomstige_afspraken = [
            a for a in kind_data["afspraken"]
            if a["start"] > datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ]
        if toekomstige_afspraken:
            volgende = min(toekomstige_afspraken, key=lambda x: x["start"])
            kind_data["volgende_afspraak"] = volgende["start"]
            kind_data["volgende_vak"] = volgende.get("vak", "")
        else:
            kind_data["volgende_afspraak"] = "Geen"
            kind_data["volgende_vak"] = ""

        output_data["kinderen"][kind_naam] = kind_data

        # 🔥 Nieuw: haal extra data per kind
        # Cijfers
        c = mg.req("personen", kindid, "cijfers", "laatste", dict(top=50))
        output_data["cijfers"][kind_naam] = [
            {
                "vak": object_data(item.get("vak")).get("code", ""),
                "omschrijving": item.get("omschrijving", ""),
                "waarde": item.get("waarde", ""),
                "weegfactor": item.get("weegfactor", ""),
                "ingevoerd_op": datum(item.get("ingevoerdOp"))
            }
            for item in response_items(c, warnings, "cijfers", "items")
        ]

        # Voortgangscijfers van het huidige schooljaar (actieve aanmelding).
        # /api/aanmeldingen/{id}/cijfers geeft een platte 'items'-lijst; de
        # vak-/toetsgegevens zitten in 'kolom' (naam bv. "ne101", studievakId,
        # weegfactor, periode). Het vak-Id wordt omgezet naar de afkorting die
        # in kolom.naam vervat zit ("ne101" -> "ne").
        voortgang = []
        meld = actieve_aanmelding
        if meld and meld.get("Id"):
            vc = mg.req("aanmeldingen", meld["Id"], "cijfers")
            for cijfer in response_items(vc, warnings, "voortgangscijfers", "items"):
                kolom = object_data(cijfer.get("kolom"))
                kolom_naam = kolom.get("naam") or ""
                vak_match = re.match(r"^([a-z]+)", kolom_naam)
                voortgang.append({
                    "lesperiode": meld.get("Lesperiode", ""),
                    "vak": vak_match.group(1) if vak_match else "",
                    "vak_id": kolom.get("studievakId"),
                    "kolom": kolom_naam,
                    "omschrijving": kolom.get("omschrijving") or kolom.get("kop") or "",
                    "periode": object_data(kolom.get("periode")).get("code", ""),
                    "waarde": cijfer.get("waarde", ""),
                    "cijfer": cijfer.get("cijferGetal"),
                    "weegfactor": kolom.get("weegfactor"),
                    "is_voldoende": bool(cijfer.get("isVoldoende", False)),
                    "telt_mee": bool(cijfer.get("teltMee", True)),
                    "moet_inhalen": bool(cijfer.get("moetInhalen", False)),
                    "vrijstelling": bool(cijfer.get("heeftVrijstelling", False)),
                    "ingevoerd_op": datum(cijfer.get("ingevoerdOp"))
                })
        output_data["voortgangscijfers"][kind_naam] = voortgang

        # Absenties
        abs_van = deltaymd(years=-1)
        abs_tot = deltaymd(weeks=+1)
        abs_data = mg.req("personen", kindid, "absenties", dict(van=abs_van, tot=abs_tot))
        output_data["absenties"][kind_naam] = [
            {
                "start": datum(item.get("Start")),
                "einde": datum(item.get("Eind")),
                "omschrijving": item.get("Omschrijving", ""),
                "afspraak": object_data(item.get("Afspraak")).get("Omschrijving", ""),
                "geoorloofd": bool(item.get("Geoorloofd", False)),
                "code": item.get("Code", ""),
                "lesuur": item.get("Lesuur")
            }
            for item in response_items(abs_data, warnings, "absenties")
        ]

        # Opdrachten (al eerder opgehaald voor huiswerk-filtering)
        output_data["opdrachten"][kind_naam] = [
            {
                "titel": item.get("Titel", ""),
                "vak": item.get("Vak", ""),
                "inleveren_voor": datum(item.get("InleverenVoor")),
                "ingeleverd_op": datum(item.get("IngeleverdOp")),
                "omschrijving": dehtml(item.get("Omschrijving", ""))
            }
            for item in response_items(opdr_data, warnings, "opdrachten")
        ]

        # Activiteiten
        act_data = mg.req("personen", kindid, "activiteiten")
        output_data["activiteiten"][kind_naam] = [
            {
                "titel": item.get("Titel", ""),
                "zichtbaar_vanaf": datum(item.get("ZichtbaarVanaf")),
                "zichtbaar_tot": datum(item.get("ZichtbaarTotEnMet"))
            }
            for item in response_items(act_data, warnings, "activiteiten")
        ]

        # Studiewijzers
        swlist = mg.req("leerlingen", kindid, "studiewijzers")
        output_data["studiewijzers"][kind_naam] = []
        for sw in response_items(swlist, warnings, "studiewijzers", required=("Id",)):
            switem = mg.req("leerlingen", kindid, "studiewijzers", sw["Id"])
            onderdelen = switem.get("Onderdelen")
            items = response_items(onderdelen, warnings, "studiewijzers", required=("Id",))
            if not isinstance(object_data(onderdelen).get("Items"), list):
                continue
            output_data["studiewijzers"][kind_naam].append({
                "titel": switem.get("Titel", ""),
                "van": datum(switem.get("Van")),
                "tot_en_met": datum(switem.get("TotEnMet")),
                "onderdelen": [
                    {
                        "titel": o.get("Titel", ""),
                        "omschrijving": dehtml(o.get("Omschrijving", ""))
                    }
                    for o in studiewijzer_onderdelen(mg, kindid, sw["Id"], items)
                ]
            })

    # Berichten en mededelingen horen bij het account, niet bij een kind.
    output_data["berichten"] = _berichten_samenvatting(mg, warnings) or {}
    output_data["mededelingen"] = _mededelingen_samenvatting(mg, warnings) or {}

    if warnings:
        output_data["data_warnings"] = warnings
    _save_appointment_history(history_path, appointment_history)

    if getattr(args, 'dump_raw', None) and mg._raw_dump is not None:
        with open(args.dump_raw, 'w', encoding='utf-8') as fh:
            json.dump(mg._raw_dump, fh, indent=2, ensure_ascii=False, default=str)
        sys.exit(0)

    print(json.dumps(output_data, ensure_ascii=False, separators=(',', ':')))

def cli():
    try:
        main()
    except AuthCodeError as err:
        print(str(err), file=sys.stderr)
        sys.exit(EXIT_AUTHCODE_FAILED)
    except TimeoutError as err:
        print(str(err), file=sys.stderr)
        sys.exit(75)
    except urllib.error.HTTPError as err:
        if err.code in (401, 403):
            print("Magister authorization failed", file=sys.stderr)
            print(AUTH_FAILED_MARKER, file=sys.stderr)
            sys.exit(EXIT_AUTH_FAILED)
        print(f"Magister HTTP request returned HTTP {err.code}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        detail = f"{type(e).__name__}: {e}" if str(e) else type(e).__name__
        try:
            with open("/config/magister_error.log", "w") as f:
                f.write("FOUT IN MAGISTER SCRIPT:\n")
                f.write(str(e))
                f.write("\n\n")
                f.write(traceback.format_exc())
        except Exception:
            pass
        print(f"FOUT IN MAGISTER SCRIPT: {detail}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    cli()
