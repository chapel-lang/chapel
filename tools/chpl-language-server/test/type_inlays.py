"""
Test that type inlays show up properly, and that they can function as
clickable links. Requires `--resolver`.
"""

import sys

from lsprotocol.types import ClientCapabilities
from lsprotocol.types import HoverParams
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
            "--type-inlays",
            "--no-literal-arg-inlays",
            "--no-param-inlays",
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
            "--type-inlays",
            "--no-literal-arg-inlays",
            "--no-param-inlays",
            "--no-return-type-inlays",
            "--end-markers=none",
            "--hide-more-redundant-type-inlays",
        ],
        client_factory=get_base_client,
    )
)
async def client_hide_more(lsp_client: LanguageClient):
    # Setup
    params = InitializeParams(capabilities=ClientCapabilities())
    await lsp_client.initialize_session(params)

    yield

    # Teardown
    await lsp_client.shutdown_session()


@pytest.mark.asyncio
async def test_type_inlays_prim(client: LanguageClient):
    """
    Ensure that type inlays are shown for primitive types.
    """

    file = """
            var a = 10;
            var b: int = 10;
            var c = a:int(32);
            var d = 0.0;

            var e = "hello";
            var f = true;

            var g;
            if false then
              g = 10;
            else
              g = 20.0;
           """

    inlays = [
        (pos((0, 5)), "int(64)"),
        (pos((2, 5)), "int(32)"),
        (pos((3, 5)), "real(64)"),
        (pos((5, 5)), "string"),
        (pos((6, 5)), "bool"),
        (pos((8, 5)), "real(64)"),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )

        # check that specifying a range works
        await check_type_inlay_hints(
            client, doc, rng((0, 0), (3, 0)), inlays[:2]
        )


@pytest.mark.asyncio
async def test_type_inlays_user_defined_types(client: LanguageClient):
    """
    Ensure that type inlays are shown properly for user-defined types.
    """
    file = """
            {at} Concrete {{
              var x: int;
            }}
            {at} Generic {{
              type t;
              var x: t;
              proc init(type t) {{
                this.t = t;
                this.x = if t != int(64) then new t() else 0;
              }}
            }}
            var a = new Concrete();
            var b = a;

            var c = new Generic(int);
            var d = c;

            var e = new Generic({m}Concrete);
            var f = e;

            var g = new Generic({m}Generic(string));
            var h = g;
           """

    inlay_pos = [
        (pos((11, 5)), "{m}Concrete"),
        (pos((12, 5)), "{m}Concrete"),
        (pos((14, 5)), "{m}Generic(int(64))"),
        (pos((15, 5)), "{m}Generic(int(64))"),
        (pos((17, 5)), "{m}Generic({m}Concrete)"),
        (pos((18, 5)), "{m}Generic({m}Concrete)"),
        (pos((20, 5)), "{m}Generic({m}Generic(string))"),
        (pos((21, 5)), "{m}Generic({m}Generic(string))"),
    ]

    variants = [("record", ""), ("class", "owned ")]

    for at, management in variants:
        async with source_file(client, file.format(at=at, m=management)) as doc:
            inlays = [
                (pos, typename.format(m=management))
                for pos, typename in inlay_pos
            ]
            await check_type_inlay_hints(
                client, doc, rng((0, 0), endpos(file)), inlays
            )
            await save_file(client, doc)
            assert len(client.diagnostics[doc.uri]) == 0


@pytest.mark.asyncio
async def test_type_inlays_tuple(client: LanguageClient):
    """
    Ensure that type inlays are shown for tuples
    """

    file = """
            record R { }
            var a = (10, 20);
            var b = ((10:uint(8), ""), new R());
            var c = b;
            var (d, f) = (1, (2.0, new R()));
            var (e, (g, h)) = (false, (new R(), a));
           """

    inlays = [
        (pos((1, 5)), "(int(64), int(64))"),
        (pos((2, 5)), "((uint(8), string), R)"),
        (pos((3, 5)), "((uint(8), string), R)"),
        (pos((4, 6)), "int(64)"),
        (pos((4, 9)), "(real(64), R)"),
        (pos((5, 6)), "bool"),
        (pos((5, 10)), "R"),
        (pos((5, 13)), "(int(64), int(64))"),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_range(client: LanguageClient):
    """
    Ensure that type inlays are shown for ranges
    """

    file = """
            var r1 = 1..10;
            var r2 = 1..<10;
            var r3 = 1..;
            var r4 = ..10;
            var r5 = ..;

            var r6 = 1..10 by 10;
            var r7 = 1..10 by -10;
            var r8 = 1..10 by -1;
            var r9 = 1..10 by 1;

            var r10 = 1:int(32)..10:int(32);
           """

    inlays = [
        (pos((0, 6)), "range(int(64), boundKind.both, strideKind.one)"),
        (pos((1, 6)), "range(int(64), boundKind.both, strideKind.one)"),
        (pos((2, 6)), "range(int(64), boundKind.low, strideKind.one)"),
        (pos((3, 6)), "range(int(64), boundKind.high, strideKind.one)"),
        (pos((4, 6)), "range(int(64), boundKind.neither, strideKind.one)"),
        (pos((6, 6)), "range(int(64), boundKind.both, strideKind.positive)"),
        (pos((7, 6)), "range(int(64), boundKind.both, strideKind.negative)"),
        (pos((8, 6)), "range(int(64), boundKind.both, strideKind.negOne)"),
        (pos((9, 6)), "range(int(64), boundKind.both, strideKind.one)"),
        (pos((11, 7)), "range(int(32), boundKind.both, strideKind.one)"),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_arrays(client: LanguageClient):
    """
    Ensure that type inlays are shown for arrays
    """

    file = """
            var a = [1, 2, 3];
            var b: [1..10] real;
            var c = b;
           """

    inlays = [
        (pos((0, 5)), "[domain(1, int(64), strideKind.one)] int(64)"),
        (pos((2, 5)), "[domain(1, int(64), strideKind.one)] real(64)"),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_domains(client: LanguageClient):
    """
    Ensure that type inlays are shown for domains
    """

    file = """
            var a = {1..10};
            var b: domain(1, int);
            var c = b;
           """

    inlays = [
        (pos((0, 5)), "domain(1, int(64), strideKind.one)"),
        (pos((2, 5)), "domain(1, int(64), strideKind.one)"),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_loops(client: LanguageClient):
    """
    Ensure that type inlays are shown for loops
    """

    file = """
            for i in 1..10 { }
            forall i in 1..10 { }
            coforall i in 1..10 { }
            foreach i in 1..10 { }
            [i in 1..10] { ; }
           """

    inlays = [
        (pos((0, 5)), "int(64)", False),
        (pos((1, 8)), "int(64)", False),
        (pos((2, 10)), "int(64)", False),
        (pos((3, 9)), "int(64)", False),
        (pos((4, 2)), "int(64)", False),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_zipped_loop_indices_in_called_function(
    client: LanguageClient,
):
    """
    Ensure common inlays do not duplicate tuple loop-index types in a called
    function.
    """
    file = """
            proc foo() {
              for (b, i) in zip(b"roygbv", 0..) do { }
            }
            foo();
           """

    inlays = [
        (pos((1, 8)), "uint(8)"),
        (pos((1, 11)), "int(64)"),
    ]
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_return(client: LanguageClient):
    """
    Ensure that type inlays are inferred from return types on simple functions.
    """

    file = """
            class C { }
            proc bar() do return new C?();
            var b = bar();

            proc foo() do return 1..10;
            for i in foo() { }
           """

    inlays = [
        (pos((2, 5)), "owned C?"),
        (pos((5, 5)), "int(64)", False),
    ]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_yield(client: LanguageClient):
    """
    Ensure that type inlays are inferred from yield types on simple functions.
    """

    file = """
            iter foo() {
              yield 1;
              yield 2;
              yield 3;
            };
            var a = foo();
           """

    inlays = [(pos((5, 5)), "[domain(1, int(64), strideKind.one)] int(64)")]

    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_clickable_def(client: LanguageClient):
    """
    Ensure that type inlays are clickable to their definitions.
    """

    file = """
            record R { }
            class C { }
            enum E { A, B, C }

            var x = new R();
            var y = new C();
            var z = new shared C?();
            var w = y.borrow();
            var e = E.A;
           """

    async with source_file(client, file) as doc:
        inlays = await check_type_inlay_hints(
            client,
            doc,
            rng((0, 0), endpos(file)),
            [
                (pos((4, 5)), "R"),
                (pos((5, 5)), "owned C"),
                (pos((6, 5)), "shared C?"),
                (pos((7, 5)), "borrowed C"),
                (pos((8, 5)), "E"),
            ],
        )
        R_range = rng((0, 7), (0, 8))
        C_range = rng((1, 6), (1, 7))
        E_range = rng((2, 5), (2, 6))

        def check_inlay(inlay, expected_range):
            # the second inlay part is the definition and should be clickable
            assert isinstance(inlay.label, list) and len(inlay.label) == 2

            loc = inlay.label[1].location
            assert loc is not None
            assert loc.uri == doc.uri
            assert loc.range == expected_range

        assert len(inlays) == 5
        check_inlay(inlays[0], R_range)
        check_inlay(inlays[1], C_range)
        check_inlay(inlays[2], C_range)
        check_inlay(inlays[3], C_range)
        check_inlay(inlays[4], E_range)


@pytest.mark.asyncio
async def test_type_inlays_hover_string(client: LanguageClient):
    """
    Ensure that `: string` as a type inlay does not break
    """

    file = """
            var s = "hello";
           """

    async with source_file(client, file) as doc:
        inlays = await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), [(pos((0, 5)), "string")]
        )

        assert len(inlays) == 1
        # the second inlay part is the definition and should be clickable
        assert isinstance(inlays[0].label, list) and len(inlays[0].label) == 2

        loc = inlays[0].label[1].location
        assert loc is not None
        assert loc.uri == internal_module("String").uri

        # try to hover over the inlay/inlay location, make sure it does something
        hover = await client.text_document_hover_async(
            params=HoverParams(internal_module("String"), loc.range.start)
        )
        assert hover is not None


@pytest.mark.asyncio
async def test_type_implicit_this(client: LanguageClient):
    """
    Ensure that no type inlays are shown for implicit this
    """
    file = """
            {} C {{
              var x: int;
              proc init(x: int) {{
                this.x = x;
              }}
              proc foo() {{
                var y = this; // y should have a type inlay
              }}
            }}
           """

    y_inlay_pos = pos((6, 9))

    variants = [("record", "C"), ("class", "borrowed C")]

    for at, typename in variants:
        async with source_file(client, file.format(at)) as doc:
            await check_type_inlay_hints(
                client,
                doc,
                rng((0, 0), endpos(file)),
                [(y_inlay_pos, typename)],
            )


@pytest.mark.asyncio
async def test_split_init_type_inlays(client: LanguageClient):
    """
    Ensure that type inlays are shown properly for split init on generics
    """

    file = """
            record Generic {
              type t;
              var x: t;
              proc init(type t) {
                this.t = t;
              }
            }

            var x: Generic(?);
            x = new Generic(int);
            var y = x; // should be Generic(int)
           """

    y_inlay = (pos((10, 5)), "Generic(int(64))")
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), [y_inlay]
        )


@pytest.mark.asyncio
async def test_type_inlay_type_variable(client: LanguageClient):
    """
    Ensure that type inlays are shown properly for type variables
    """

    file = """
            proc bar(type t) type do return t;
            type t = bar(int);
           """

    formal_inlay = (pos((0, 15)), "int(64)", False)
    var_inlay = (pos((1, 6)), "int(64)")
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), [formal_inlay, var_inlay]
        )


@pytest.mark.asyncio
async def test_formal_type_inlay_is_not_insertable(client: LanguageClient):
    file = """
            proc foo(x = 1) {}
            foo();
           """
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client,
            doc,
            rng((0, 0), endpos(file)),
            [(pos((0, 10)), "int(64)", False)],
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["var", "const", "param"])
async def test_common_enum_param_type_inlays(client: LanguageClient, kind: str):
    file = f"""enum E {{ first, second }}
proc foo(param x) {{
  {kind} value = x;
  return value;
}}
foo(E.first);
foo(E.second);
"""
    async with source_file(client, file) as doc:
        inlays = await check_type_inlay_hints(
            client,
            doc,
            rng((0, 0), endpos(file)),
            [
                (pos((1, 16)), "E", False),
                (pos((2, len(kind) + 8)), "E", False),
            ],
        )
        for inlay in inlays:
            assert isinstance(inlay.label, list)
            location = inlay.label[1].location
            assert location is not None
            assert check_dst(doc, location, pos((0, 5)), "enum E")


@pytest.mark.asyncio
async def test_instantiated_formal_type_inlay_is_not_insertable(
    client: LanguageClient,
):
    file = """module Main {
  module Shapes { record R {} }
  proc identity(x) do return x;
  identity(new Shapes.R());
}
"""
    async with source_file(client, file) as doc:
        lenses = await check_generic_code_lenses(
            client, doc, [(pos((2, 7)), 2)]
        )
        for index in [None, 1, 0]:
            if index is not None:
                command = lenses[(2, 7)][index].command
                assert command is not None
                await execute_command(client, command)
            inlays = await check_type_inlay_hints(
                client,
                doc,
                rng((0, 0), endpos(file)),
                [(pos((2, 17)), "R", False)],
            )
            assert isinstance(inlays[0].label, list)
            location = inlays[0].label[1].location
            assert location is not None
            assert check_dst(doc, location, pos((1, 25)), "record R")


@pytest.mark.asyncio
async def test_common_inlays(client: LanguageClient):
    """
    Ensure that type inlays are shown properly for type variables
    """

    file = """
            proc foo(x) {
              var y = x;
              var z = (x, x);
              var xStr = x : string;
              var zStr = z : (string, string);
            }
            foo(42);
            foo(42.0);
           """

    inlays = [
        (pos((3, 10)), "string", False),
        (pos((4, 10)), "(string, string)", False),
    ]
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_common_inlays_single_instantiation(client: LanguageClient):
    """
    Ensure that type inlays are shown properly for type variables
    """

    file = """
            proc foo(x) {
              var y = x;
              var z = (x, x);
              var xStr = x : string;
              var zStr = z : (string, string);
            }
            foo(42);
           """

    inlays = [
        (pos((0, 10)), "int(64)", False),
        (pos((1, 7)), "int(64)", False),
        (pos((2, 7)), "(int(64), int(64))", False),
        (pos((3, 10)), "string", False),
        (pos((4, 10)), "(string, string)", False),
    ]
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_common_inlays_do_not_duplicate_concrete_local_type(
    client: LanguageClient,
):
    """
    A concrete local type should appear once even when its enclosing function
    has a call-site instantiation.
    """
    file = """
            proc returnIt() { return 1; }
            proc testit() {
              var x = returnIt();
            }
            testit();
           """

    inlays = [(pos((2, 7)), "int(64)")]
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_common_inlays_crossfile(client: LanguageClient):
    """
    Ensure that type inlays are shown properly for type variables
    """

    modA = """
            module A {
              proc foo(x) {
                var y = x;
                var z = (x, x);
                var xStr = x : string;
                var zStr = z : (string, string);
              }
            }
           """
    modB = """
            module B {
              use A;
              foo(42);
              foo(42.0);
            }
           """

    inlays = [
        (pos((4, 12)), "string", False),
        (pos((5, 12)), "(string, string)", False),
    ]
    async with source_files(client, A=modA, B=modB) as docs:
        await check_type_inlay_hints(
            client, docs("B"), rng((0, 0), endpos(modB)), []
        )
        await check_type_inlay_hints(
            client, docs("A"), rng((0, 0), endpos(modA)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_obvious(client: LanguageClient):
    """
    Ensure that type inlays are suppressed when the type is obvious from
    the init expression (plain identifier), but still shown for function calls.
    """

    file = """
            use List;
            proc getType() type do return int;
            type t1 = int(64);
            type t2 = int;
            type t3 = bool;
            type t4 = getType();
            type t5 = list(bool, /* parSafe = */ false);
            type t6 = range;
           """

    inlays = [
        (pos((3, 7)), "int(64)"),
        (pos((5, 7)), "int(64)"),
        (pos((7, 7)), "range(int(64), boundKind.both, strideKind.one)"),
    ]
    async with source_file(client, file) as doc:
        await check_type_inlay_hints(
            client, doc, rng((0, 0), endpos(file)), inlays
        )


@pytest.mark.asyncio
async def test_type_inlays_obvious_more(client_hide_more: LanguageClient):
    """
    Ensure that type inlays are suppressed when the type is obvious from
    the init expression (plain identifier), but still shown for function calls.
    """

    file = """
            use List;
            proc getType() type do return int;
            type t1 = int(64);
            type t2 = int;
            type t3 = bool;
            type t4 = getType();
            type t5 = list(bool, /* parSafe = */ false);
            type t6 = range;
            type t7 = real;
           """

    inlays = [
        (pos((5, 7)), "int(64)"),
    ]
    async with source_file(client_hide_more, file) as doc:
        await check_type_inlay_hints(
            client_hide_more, doc, rng((0, 0), endpos(file)), inlays
        )
