"""
Test that semantic tokens (type highlighting and dead code) work properly.
"""

import sys

from lsprotocol.types import ClientCapabilities
from lsprotocol.types import SemanticTokensParams, TextDocumentIdentifier
from lsprotocol.types import InitializeParams
import pytest
import pytest_lsp
from pytest_lsp import ClientServerConfig, LanguageClient

from util.utils import *
from util.config import CLS_PATH


async def _setup(lsp_client: LanguageClient):
    params = InitializeParams(capabilities=ClientCapabilities())
    result = await lsp_client.initialize_session(params)
    lsp_client.token_types = (
        result.capabilities.semantic_tokens_provider.legend.token_types
    )


@pytest_lsp.fixture(
    config=ClientServerConfig(
        server_command=[sys.executable, CLS_PATH()],
        client_factory=get_base_client,
    )
)
async def client(lsp_client: LanguageClient):
    await _setup(lsp_client)
    yield
    await lsp_client.shutdown_session()


@pytest_lsp.fixture(
    config=ClientServerConfig(
        server_command=[sys.executable, CLS_PATH(), "--resolver"],
        client_factory=get_base_client,
    )
)
async def resolver_client(lsp_client: LanguageClient):
    await _setup(lsp_client)
    yield
    await lsp_client.shutdown_session()


@pytest_lsp.fixture(
    config=ClientServerConfig(
        server_command=[
            sys.executable,
            CLS_PATH(),
            "--resolver",
            "--no-dead-code",
        ],
        client_factory=get_base_client,
    )
)
async def resolver_no_dead_code_client(lsp_client: LanguageClient):
    await _setup(lsp_client)
    yield
    await lsp_client.shutdown_session()


async def get_semantic_tokens(
    client: LanguageClient, doc: TextDocumentIdentifier
) -> typing.List[typing.Tuple[int, int, int, str]]:
    """
    Request semantic tokens and decode them into absolute
    (line, column, length, token type name) tuples.
    """
    resp = await client.text_document_semantic_tokens_full_async(
        SemanticTokensParams(text_document=doc)
    )
    assert resp is not None

    token_types = client.token_types
    decoded = []
    line, col = 0, 0
    data = resp.data
    for i in range(0, len(data), 5):
        d_line, d_col, length, ty, _ = data[i : i + 5]
        if d_line != 0:
            line += d_line
            col = d_col
        else:
            col += d_col
        decoded.append((line, col, length, token_types[ty]))
    return decoded


def type_tokens(tokens):
    return [(l, c, n) for (l, c, n, ty) in tokens if ty == "type"]


def comment_tokens(tokens):
    return [(l, c, n) for (l, c, n, ty) in tokens if ty == "comment"]


@pytest.mark.asyncio
async def test_type_highlighting(client: LanguageClient):
    """
    Declarations of and references to user-defined types are highlighted
    as types, even without the resolver.
    """
    file = """
            record R { type t; }
            type Alias = R(int);
            enum color { red }
            var x: R(int), c: color = color.red, a: Alias;
            proc foo(type T, y: T) { }
            var notAType = 10;
            """

    async with source_file(client, file) as doc:
        tokens = await get_semantic_tokens(client, doc)
        assert type_tokens(tokens) == [
            (0, 7, 1),  # R
            (0, 16, 1),  # t
            (1, 5, 5),  # Alias
            (1, 13, 1),  # R
            (2, 5, 5),  # color
            (3, 7, 1),  # R
            (3, 18, 5),  # color
            (3, 26, 5),  # color.red
            (3, 40, 5),  # Alias
            (4, 14, 1),  # T
            (4, 20, 1),  # T
        ]


@pytest.mark.asyncio
async def test_type_highlighting_method_receivers(client: LanguageClient):
    file = """\
            record struct { proc foo() {} }
            proc type struct.foo() {}
            var struc = new struct();
            struct.foo();
            struc.foo();
            """

    async with source_file(client, file) as doc:
        tokens = await get_semantic_tokens(client, doc)
        assert type_tokens(tokens) == [
            (0, 7, 6),  # Record declaration
            (1, 10, 6),  # Secondary method receiver type
            (2, 16, 6),  # Constructor
            (3, 0, 6),  # Type method call (not the instance call)
        ]


@pytest.mark.asyncio
async def test_type_query_highlighting(client: LanguageClient):
    """
    Type query declarations and references are highlighted as types.
    """
    file = """\
            proc foo(A: [?D] int) {
              var d: D;
            }
            proc bar(x: ?T) {
              var t: T;
              type TT = T;
            }
            proc baz(Arr: [?Dom] ?eltType) {
              var newArray: [Dom] eltType;
            }
            """

    async with source_file(client, file) as doc:
        tokens = await get_semantic_tokens(client, doc)
        assert type_tokens(tokens) == [
            (0, 14, 1),  # D in ?D
            (1, 9, 1),  # D in the type annotation
            (3, 13, 1),  # T in ?T
            (4, 9, 1),  # T in the type annotation
            (5, 7, 2),  # TT type alias
            (5, 12, 1),  # T in the alias
            (7, 16, 3),  # Dom in ?Dom
            (7, 22, 7),  # eltType in ?eltType
            (8, 17, 3),  # Dom in the array type
            (8, 22, 7),  # eltType in the array type
        ]


@pytest.mark.asyncio
async def test_type_query_type_inlays(resolver_client: LanguageClient):
    """
    Type query tokens coexist with generic return-type inlays.
    """
    file = """\
            use List;
            proc infer(x: list(?eltType)) {
              return x.first;
            }
            """

    async with source_file(resolver_client, file) as doc:
        tokens = await get_semantic_tokens(resolver_client, doc)
        assert type_tokens(tokens) == [(1, 14, 4), (1, 20, 7)]
        await check_type_inlay_hints(
            resolver_client,
            doc,
            rng((0, 0), endpos(file)),
            [(pos((1, 29)), "eltType", False)],
        )


@pytest.mark.asyncio
async def test_type_highlighting_not_in_dead_code(
    resolver_client: LanguageClient,
):
    """
    Type tokens must not overlap dead code tokens.
    """
    file = """
            record R { }
            if false {
              var x: R;
            }
            var y: R;
            """

    async with source_file(resolver_client, file) as doc:
        tokens = await get_semantic_tokens(resolver_client, doc)
        assert type_tokens(tokens) == [(0, 7, 1), (4, 7, 1)]
        assert any(ty == "comment" and l == 2 for (l, _, _, ty) in tokens)


@pytest.mark.asyncio
async def test_dead_code_highlighting(resolver_client: LanguageClient):
    """
    Compile-time false and true conditions highlight their unreachable branch.
    """
    file = """\
            if false {
              var deadThen = 1;
            } else {
              var liveElse = 2;
            }
            if true {
              var liveThen = 3;
            } else {
              var deadElse = 4;
            }
            """

    async with source_file(resolver_client, file) as doc:
        tokens = await get_semantic_tokens(resolver_client, doc)
        assert comment_tokens(tokens) == [
            (0, 9, 1),
            (1, 0, 19),
            (2, 0, 1),
            (7, 2, 6),
            (8, 0, 19),
            (9, 0, 1),
        ]


@pytest.mark.asyncio
async def test_dead_code_highlighting_disabled(
    resolver_no_dead_code_client: LanguageClient,
):
    """
    The --no-dead-code flag disables dead-code semantic tokens.
    """
    file = """\
            if false {
              var unreachable = 1;
            }
            """

    async with source_file(resolver_no_dead_code_client, file) as doc:
        tokens = await get_semantic_tokens(resolver_no_dead_code_client, doc)
        assert comment_tokens(tokens) == []
