"""
Test that the linter is working properly from CLS. These tests are not meant to be exhaustive of the linter's capabilities, rather they are meant to ensure that the integration between CLS and chplcheck is working properly.
"""

import sys
from collections.abc import Mapping
from pathlib import Path

from lsprotocol.types import (
    ClientCapabilities,
    CodeAction,
    CodeActionContext,
    CodeActionParams,
    InitializeParams,
    TextDocumentContentChangeEvent_Type1,
)
from pygls.workspace import TextDocument
import pytest
import pytest_lsp
from pytest_lsp import ClientServerConfig, LanguageClient

from util.config import CLS_PATH
from util.utils import (
    depos,
    endpos,
    get_base_client,
    rng,
    save_file,
    source_file,
    strip_leading_whitespace,
)


@pytest_lsp.fixture(
    config=ClientServerConfig(
        server_command=[sys.executable, CLS_PATH(), "--chplcheck"],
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


@pytest.mark.asyncio
async def test_lint_warnings(client: LanguageClient):
    """
    Test that lint warnings are reported properly
    """
    file = """
            for i in {1..10} do { }
           """
    async with source_file(client, file, 3) as doc:
        pass


async def check_fixit_actions(
    client: LanguageClient,
    source: str,
    rule: str,
    expected_sources: Mapping[str, str],
) -> None:
    """Check that each expected action produces the given source and clears the warning."""
    async with source_file(client, source, None) as doc:
        await save_file(client, doc)
        diagnostics = client.diagnostics[doc.uri]
        assert [diagnostic.code for diagnostic in diagnostics] == [rule]

        actions = await client.text_document_code_action_async(
            CodeActionParams(
                doc, rng((0, 0), endpos(source)), CodeActionContext(diagnostics)
            )
        )
        assert actions is not None
        assert sorted(action.title for action in actions) == sorted(
            expected_sources
        )

        original = strip_leading_whitespace(source)
        for action in actions:
            assert isinstance(action, CodeAction)
            assert action.edit is not None
            assert action.edit.changes is not None
            assert set(action.edit.changes) == {doc.uri}

            edited = TextDocument(doc.uri, source=original)
            edits = action.edit.changes[doc.uri]
            # The edit ranges all refer to the original source.
            for edit in reversed(
                sorted(edits, key=lambda edit: depos(edit.range.start))
            ):
                edited.apply_change(
                    TextDocumentContentChangeEvent_Type1(
                        range=edit.range, text=edit.new_text
                    )
                )
            assert edited.source == expected_sources[action.title], action.title

            Path(edited.path).write_text(edited.source, encoding="utf-8")
            await save_file(client, doc)
            assert client.diagnostics[doc.uri] == [], action.title


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "source, rule, expected_sources",
    [
        pytest.param(
            "for i in {1..10} { i; }\n",
            "SimpleDomainAsRange",
            {
                "Apply Fix for SimpleDomainAsRange": "for i in 1..10 { i; }\n",
                "Apply Fix for SimpleDomainAsRange (Ignore this warning)": (
                    '@chplcheck.ignore("SimpleDomainAsRange")\n'
                    "for i in {1..10} { i; }\n"
                ),
            },
            id="domain-as-range",
        ),
        pytest.param(
            "var x = 1;\nif x > 0 then {\n  writeln(x);\n}\n",
            "ThenKeywordAndBlock",
            {
                "Apply Fix for ThenKeywordAndBlock "
                "(Remove the redundant 'then' keyword before a curly brace '{'.)": (
                    "var x = 1;\nif x > 0 {\n  writeln(x);\n}\n"
                ),
            },
            id="redundant-then",
        ),
    ],
)
async def test_lint_fixits(
    client: LanguageClient,
    source: str,
    rule: str,
    expected_sources: Mapping[str, str],
):
    await check_fixit_actions(client, source, rule, expected_sources)
