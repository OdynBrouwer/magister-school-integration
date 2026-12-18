"""Regression tests for Magister's login-bundle auth-code formats."""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch
import json


ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components" / "magister_school"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


magister = load_module("magister_authcode_test", INTEGRATION / "script" / "magister.py")
package = types.ModuleType("magister_api_test")
package.__path__ = [str(INTEGRATION)]
sys.modules[package.__name__] = package
api = load_module("magister_api_test.api", INTEGRATION / "api.py")


class AuthCodeTests(unittest.TestCase):
    def setUp(self):
        self.client = magister.Magister.__new__(magister.Magister)
        self.client.args = types.SimpleNamespace(authcode="0" * 32, json=True)

    def test_literal_parts_format(self):
        js = 'return (n=["aaaa","bbbb","cccc"],["2","0"].map(t=>n[t]).join(""))'
        self.assertEqual(self.client.extract_authcode(js), "ccccaaaa")

    def test_separate_variable_format(self):
        js = (
            "Ul=`034d7d85`;gi=`8eb985`;Rl=`52d80a`;Bl=`0c4a`;"
            "function Wl(){let e=[Ul,gi,Rl,Bl];"
            "return[`1`,`2`].map(t=>e[parseInt(t)||0]).join(``)}"
        )
        self.assertEqual(self.client.extract_authcode(js), "8eb98552d80a")

    def test_quoted_indices_and_dollar_identifiers(self):
        js = (
            '$a="1234";var b=\'abcd\';'
            'function f(){let $e=[$a,b];'
            'return["0",\'1\'].map($t=>$e[parseInt($t)||0]).join("")}'
        )
        self.assertEqual(self.client.extract_authcode(js), "1234abcd")

    def test_unrelated_map_is_not_interpreted_as_authcode(self):
        js = 'a=`1234`;let e=[a];return[`0`].map(t=>other[t]).join(``)'
        with self.assertRaises(magister.AuthCodeExtractionError):
            self.client.extract_authcode(js)

    def test_missing_ambiguous_or_out_of_range_parts_fail_explicitly(self):
        for prefix, indices in (
            ("a=`1234`;", "`1`"),
            ("a=`1234`;a=`5678`;", "`0`"),
            ("", "`0`"),
        ):
            with self.subTest(prefix=prefix, indices=indices):
                js = f"{prefix}let e=[a];return[{indices}].map(t=>e[parseInt(t)||0]).join(``)"
                with self.assertRaises(magister.AuthCodeExtractionError):
                    self.client.extract_authcode(js)

    def test_explicit_override_is_preserved_and_reported(self):
        self.client.args.authcode = "custom-code"
        with patch("sys.stderr") as stderr:
            self.assertEqual(self.client.extract_authcode("unsupported"), "custom-code")
        self.assertIn("using configured override", "".join(call.args[0] for call in stderr.write.call_args_list))

    def test_protocol_error_is_not_treated_as_bad_credentials(self):
        process_error = subprocess.CalledProcessError(
            magister.EXIT_AUTHCODE_FAILED, ["python"], stderr="Could not extract Magister auth code"
        )
        client = api.MagisterAPI("school", "username", "password")
        with patch.object(api.subprocess, "run", Mock(side_effect=process_error)):
            with self.assertRaisesRegex(api.MagisterProtocolError, "Could not extract"):
                client.get_data()

    def test_login_sends_extracted_code_to_current_challenge(self):
        js = (
            "a=`1111`;b=`2222`;let e=[a,b];"
            "return[`1`,`0`].map(t=>e[parseInt(t)||0]).join(``)"
        )
        self.client.args.verbose = False
        self.client.magisterserver = "accounts.example.test"
        self.client.schoolserver = "school.example.test"
        self.client.logprint = Mock()
        self.client.extractxsrf = Mock(return_value="xsrf")
        self.client.httpredirurl = Mock(return_value=(
            "https://accounts.example.test/login?sessionId=session&returnUrl=return",
            b"js/account-test.js",
        ))
        self.client.httpreq = Mock(side_effect=[
            {"authorization_endpoint": "https://accounts.example.test/authorize"},
            b"client_id: 'id'\nredirect_uri: 'uri'\nresponse_type: 'code'\nacr_values: 'value'",
            js.encode(),
            RuntimeError("challenge reached"),
        ])
        with self.assertRaisesRegex(RuntimeError, "challenge reached"):
            self.client.login("username", "password")
        args = self.client.httpreq.call_args.args
        self.assertTrue(args[0].endswith("/challenges/current"))
        self.assertEqual(json.loads(args[1])["authCode"], "22221111")

    def test_unknown_bundle_stops_before_challenges(self):
        self.client.args.verbose = False
        self.client.magisterserver = "accounts.example.test"
        self.client.schoolserver = "school.example.test"
        self.client.logprint = Mock()
        self.client.extractxsrf = Mock(return_value="xsrf")
        self.client.httpredirurl = Mock(return_value=(
            "https://accounts.example.test/login?sessionId=session&returnUrl=return",
            b"js/account-test.js",
        ))
        self.client.httpreq = Mock(side_effect=[
            {"authorization_endpoint": "https://accounts.example.test/authorize"},
            b"client_id: 'id'\nredirect_uri: 'uri'\nresponse_type: 'code'\nacr_values: 'value'",
            b"unsupported",
        ])
        with self.assertRaises(magister.AuthCodeExtractionError):
            self.client.login("username", "password")
        self.assertEqual(self.client.httpreq.call_count, 3)

    def test_authcode_rejection_stops_before_next_challenge(self):
        for responses, expected_endpoint in (
            ([{"error": "AuthCodeValidation"}], "/challenges/current"),
            ([{"action": "username"}, {"error": "AuthCodeValidation"}], "/challenges/username"),
        ):
            with self.subTest(endpoint=expected_endpoint):
                self.client.args.verbose = False
                self.client.magisterserver = "accounts.example.test"
                self.client.schoolserver = "school.example.test"
                self.client.logprint = Mock()
                self.client.extractxsrf = Mock(return_value="xsrf")
                self.client.httpredirurl = Mock(return_value=(
                    "https://accounts.example.test/login?sessionId=session&returnUrl=return",
                    b"js/account-test.js",
                ))
                self.client.httpreq = Mock(side_effect=[
                    {"authorization_endpoint": "https://accounts.example.test/authorize"},
                    b"client_id: 'id'\nredirect_uri: 'uri'\nresponse_type: 'code'\nacr_values: 'value'",
                    b'(n=["aaaa"],["0"].map',
                    *responses,
                ])
                with self.assertRaisesRegex(magister.AuthCodeError, "rejected the login auth code"):
                    self.client.login("username", "password")
                self.assertEqual(self.client.httpreq.call_count, 3 + len(responses))
                self.assertTrue(self.client.httpreq.call_args.args[0].endswith(expected_endpoint))

    def test_invalid_credentials_still_return_authentication_failure(self):
        self.client.args.verbose = False
        self.client.magisterserver = "accounts.example.test"
        self.client.schoolserver = "school.example.test"
        self.client.logprint = Mock()
        self.client.extractxsrf = Mock(return_value="xsrf")
        self.client.httpredirurl = Mock(return_value=(
            "https://accounts.example.test/login?sessionId=session&returnUrl=return",
            b"js/account-test.js",
        ))
        for responses in (
            [{"action": "username"}, {"error": "InvalidCredentials"}],
            [{"action": "username"}, {"action": "password"}, {"error": "InvalidCredentials"}],
        ):
            with self.subTest(responses=responses):
                self.client.httpreq = Mock(side_effect=[
                    {"authorization_endpoint": "https://accounts.example.test/authorize"},
                    b"client_id: 'id'\nredirect_uri: 'uri'\nresponse_type: 'code'\nacr_values: 'value'",
                    b'(n=["aaaa"],["0"].map',
                    *responses,
                ])
                self.assertFalse(self.client.login("username", "bad-password"))

    def test_cli_distinguishes_authcode_rejection_from_credential_failure(self):
        for outcome, expected_code, marker in (
            (magister.AuthCodeError("Magister rejected the login auth code"), 78, False),
            (False, 77, True),
        ):
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as temp_dir:
                args = ["magister.py", "--json"]
                with patch.object(sys, "argv", args), patch.object(sys, "stderr") as stderr, \
                        patch.object(Path, "home", return_value=Path(temp_dir)):
                    with patch.object(magister, "Magister") as client_class:
                        if isinstance(outcome, Exception):
                            client_class.return_value.login.side_effect = outcome
                        else:
                            client_class.return_value.login.return_value = outcome
                        with self.assertRaises(SystemExit) as result:
                            magister.cli()
                self.assertEqual(result.exception.code, expected_code)
                output = "".join(call.args[0] for call in stderr.write.call_args_list)
                self.assertEqual(magister.AUTH_FAILED_MARKER in output, marker)


if __name__ == "__main__":
    unittest.main()
