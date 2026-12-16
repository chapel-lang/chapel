"""
Test param inlays for param expressions. Requires `--resolver`.
"""

import sys

from lsprotocol.types import ClientCapabilities
from lsprotocol.types import InitializeParams
import pytest
import pytest_lsp
from pytest_lsp import ClientServerConfig, LanguageClient

from util.utils import *
from util.config import CLS_PATH


@pytest_lsp.fixture(
    config=ClientServerConfig(
        server_command=[
            sys.executable,
            CLS_PATH(),
            "--resolver",
            "--param-inlays",
            "--no-type-inlays",
            "--no-literal-arg-inlays",
            "--no-return-type-inlays",
            "--end-markers=none",
        ],
        client_factory=get_base_client,
    )
)
async def client(lsp_client: LanguageClient):
    # Setup
    params = InitializeParams(capabilities=ClientCapabilities())
    await lsp_client.initialize_session(params)

    yield

    # Teardown
    await lsp_client.shutdown_session()


@pytest_lsp.fixture(
    config=ClientServerConfig(
        server_command=[
            sys.executable,
            CLS_PATH(),
            "--resolver",
            "--param-inlays",
            "--type-inlays",
            "--no-literal-arg-inlays",
            "--no-return-type-inlays",
            "--end-markers=none",
        ],
        client_factory=get_base_client,
    )
)
async def client_with_types(lsp_client: LanguageClient):
    params = InitializeParams(capabilities=ClientCapabilities())
    await lsp_client.initialize_session(params)
    yield
    await lsp_client.shutdown_session()


@pytest.mark.asyncio
async def test_param_inlays_prim(client: LanguageClient):
    """
    Ensure that param inlays are shown.
    """

    file = '''
            param a = 10;
            param b = (a + 10) * 20;
            param c = sqrt(((a + 10) * 20): real):int;

            proc foo(type t) param {
              return t == int;
            }
            param d = if foo(int) then 1 else 10;
            param e = if foo(string) then 1 else 10;

            param f = "hello" + "";

            param g = false;
            param h = true;
            param gh = g && h;

            param i = "hello\\nworld" + "";
            param j = b"Lots of weird bytes in here \\t\\n\\r" + b"";
            param k = """this is a long
            long string""" + "";
            param l = "hello\\nworld";
            param m = b"Lots of weird bytes in here \\t\\n\\r";
            param n = """this is a long
            long string""";
           '''

    inlays = [
        (pos((1, 7)), "400"),
        (pos((2, 7)), "20"),
        (pos((7, 7)), "1"),
        (pos((8, 7)), "10"),
        (pos((10, 7)), '"hello"'),
        (pos((14, 8)), "false"),
        (pos((16, 7)), '"hello\\nworld"'),
        (pos((17, 7)), 'b"Lots of weird bytes in here \\t\\n\\r"'),
        (pos((18, 7)), '"this is a long\\nlong string"'),
    ]

    async with source_file(client, file) as doc:
        await check_param_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )

        await check_param_inlay_hints(client, doc, rng((0, 0), (1, 0)), [])


@pytest.mark.asyncio
async def test_param_and_type_inlays_in_called_function(
    client_with_types: LanguageClient,
):
    """
    Keep both param-value and type hints, but do not duplicate either one
    through common inlays.
    """
    file = """
            proc foo() {
              param n = 1 + 2;
            }
            foo();
           """

    inlays = [
        (pos((1, 9)), "param value is 3", None),
        (pos((1, 9)), ": int(64)", None),
    ]
    async with source_file(client_with_types, file) as doc:
        await check_inlay_hints(
            client_with_types, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("second", [1, 2])
async def test_common_param_value_and_type_inlays(
    client_with_types: LanguageClient, second: int
):
    file = (
        "proc foo(param x) {\n  param value = x;\n}\n" f"foo(1); foo({second});"
    )
    expected = []
    if second == 1:
        expected = [
            (pos((0, 16)), "param value is 1", None),
            (pos((1, 13)), "param value is 1", None),
        ]
    expected.extend(
        [
            (pos((0, 16)), ": int(64)", None),
            (pos((1, 13)), ": int(64)", None),
        ]
    )
    expected.sort(key=lambda hint: hint[0])

    async with source_file(client_with_types, file) as doc:
        await check_inlay_hints(
            client_with_types, doc, rng((0, 0), endpos(file)), expected
        )


@pytest.mark.asyncio
async def test_common_param_inlays_in_param_function(
    client_with_types: LanguageClient,
):
    file = """\
param x = 10;
param y: int(64) = 20;

proc foo(param x, param y) param {
  param z = x:string + y:string;
  return z;
}
foo(x, y);
foo(10, "20");
"""
    expected = [
        (pos((0, 7)), ": int(64)", None),
        (pos((3, 16)), "param value is 10", None),
        (pos((3, 16)), ": int(64)", None),
        (pos((4, 9)), 'param value is "1020"', None),
        (pos((4, 9)), ": string", None),
    ]
    async with source_file(client_with_types, file) as doc:
        await check_inlay_hints(
            client_with_types, doc, rng((0, 0), endpos(file)), expected
        )


@pytest.mark.asyncio
async def test_common_param_inlays_independent_of_type_inlays(
    client: LanguageClient,
):
    file = """\
proc foo(param x, param z) {
  param y = x;
  param zz = z + "z";
}
foo(1, "z");
foo(2.0, "z");
"""
    expected = [(pos((0, 25)), '"z"'), (pos((2, 10)), '"zz"')]
    async with source_file(client, file) as doc:
        await check_param_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), expected
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "values, shared_type",
    [
        (("1:int(8)", "1:int(16)"), None),
        (("0.12345671", "0.12345672"), "real(64)"),
    ],
)
async def test_common_param_inlays_same_printed_value(
    client_with_types: LanguageClient,
    values: tuple[str, str],
    shared_type: str | None,
):
    file = f"""\
proc foo(param x, param n: int) {{
  param y = x;
  param parity = n % 2;
}}
foo({values[0]}, n=2);
foo({values[1]}, n=4);
"""
    expected = [
        (pos((2, 14)), "param value is 0", None),
        (pos((2, 14)), ": int(64)", None),
    ]
    if shared_type is not None:
        expected[:0] = [
            (pos((0, 16)), f": {shared_type}", None),
            (pos((1, 9)), f": {shared_type}", None),
        ]
    async with source_file(client_with_types, file) as doc:
        await check_inlay_hints(
            client_with_types, doc, rng((0, 0), endpos(file)), expected
        )


@pytest.mark.asyncio
async def test_common_param_inlays_through_generic_calls(
    client_with_types: LanguageClient,
):
    file = """\
proc inner(param x) param {
  param doubled = x * 2;
  return doubled;
}
proc outer(param n, param offset) {
  param result = inner(n) + offset;
}
outer(2, 3);
outer(3, 1);
"""
    expected = [
        (pos((0, 18)), ": int(64)", None),
        (pos((1, 15)), ": int(64)", None),
        (pos((4, 18)), ": int(64)", None),
        (pos((4, 32)), ": int(64)", None),
        (pos((5, 14)), "param value is 7", None),
        (pos((5, 14)), ": int(64)", None),
    ]
    async with source_file(client_with_types, file) as doc:
        await check_inlay_hints(
            client_with_types, doc, rng((0, 0), endpos(file)), expected
        )


@pytest.mark.asyncio
async def test_common_param_inlays_skip_unresolved_branch(
    client_with_types: LanguageClient,
):
    file = """\
proc foo(param flag) {
  if flag {
    param onlyTrue = flag;
  }
  param always = !flag || flag;
}
foo(true);
foo(false);
"""
    expected = [
        (pos((0, 19)), ": bool", None),
        (pos((4, 14)), "param value is true", None),
        (pos((4, 14)), ": bool", None),
    ]
    async with source_file(client_with_types, file) as doc:
        await check_inlay_hints(
            client_with_types, doc, rng((0, 0), endpos(file)), expected
        )


@pytest.mark.asyncio
async def test_param_inlays_split_init(client: LanguageClient):
    """
    Ensure that param inlays are shown properly for split init
    """

    file = """
            param a;
            if false then
              a = 10;
            else
              a = 20;
           """

    inlays = [(pos((0, 7)), "20")]
    async with source_file(client, file) as doc:
        await check_param_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_param_inlays_obvious(client: LanguageClient):
    """
    Ensure that param inlays are suppressed when the value is a literal
    already visible in source, but still shown for non-literal inits.
    """

    file = """
            proc getValue() param do return 42;
            param x = 1;
            param y = getValue();
           """

    inlays = [
        (pos((2, 7)), "42"),
    ]
    async with source_file(client, file) as doc:
        await check_param_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )
