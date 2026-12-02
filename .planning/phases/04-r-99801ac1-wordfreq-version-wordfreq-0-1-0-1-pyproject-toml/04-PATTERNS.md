# Phase 04: wordfreq version - Pattern Map

- Mapped date: 2026-12-02（JST、実時計 2026-12-02T10:16:38+09:00）
- Files analyzed: 7（全文を読んだ実装・試験・設定ファイル。要求・設計文書は別枠）
- Analogs found: 6/7 対象ファイルに割当。採用した既存analogは重複を除いて5ファイル。
- Match counts: exact 2 / role-match 4 / no-analog 1。
- 対象: REQ-01 / REQ-02。ここで行う変更は本書の作成だけ。以下の新規・変更ファイルは後続計画への提案であり、実装済みではない。

## File Classification

exactは同一役割・主要フローを持つ既存変更対象、role-matchは責務または試験構造の部分一致、no-analogは要求の主要フローを実装した例がないもの。部分一致は新要件を既に満たすという意味ではない。

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `wordfreq/__main__.py`（変更） | controller / CLI composition | request-response: argv → 分岐 → resolver → stdout/stderr/終了 | 同ファイル:2-32 | exact（既存CLI骨格のみ。先行走査・binary出力は新規） |
| `wordfreq/versioning.py`（新規） | service / utility、読取り専用取得境界 | file-I/O + transform: 配布所有/TOML → 検証済みstr または VersionError | `wordfreq/sources.py`:1-22 | role-match（取得と専用例外。所有分類のanalogはない） |
| `tests/test_cli.py`（変更） | test、公開CLI回帰 | request-response: 実subprocess → stdout/stderr/status | 同ファイル:2-19,63-69,86-92,152-189 | exact（bytes helper等は追加が必要） |
| `tests/test_versioning.py`（新規提案） | test、resolver境界 | file-I/O + transform: tmp_path/障害注入 → str/専用例外 | `tests/test_sources.py`:7-43、`tests/test_sources_boundary.py`:7-17 | role-match（取得境界の単体試験） |
| `tests/test_version_distribution.py`（新規提案） | test、packaging integration | batch + file-I/O + request-response: 隔離build/install → 別cwd実行 → bytes/status | 完整なanalogなし。部分参照は `tests/test_cli.py`:152-180 | no-analog（実wheel build/installの例なし） |
| `tests/test_version_output.py`（新規提案） | test、CLI stream境界 | file-I/O + request-response: 注入stream/実pipe → 出力/flush/終了 | `tests/test_sources_boundary.py`:7-26、`tests/test_cli.py`:15-19,63-69 | role-match（spy/fake/実process。binary/cleanupの例なし） |
| `tests/conftest.py`（新規・共有fixtureの配置候補） | test / provider | file-I/O + batch: ソース複製/隔離環境 → 複数試験へ提供 | `tests/test_cli.py`:152-174 | role-match（既存はテスト内setup、fixture自体の例なし） |

`tests/conftest.py` はRESEARCH:379の暗黙の共有fixtureを具体的な候補名にしたもの。配置は裁量であり、小さなhelperを各テストへ置く判断も可能。実wheel等の要求を減らす裁量ではない。

### 入力文書に現れる維持・参照対象（変更タスクにしない）

| File | Role | Data Flow | 計画への扱い |
|---|---|---|---|
| `pyproject.toml` | config | file-I/O: 静的版/build定義 → resolver/backend | :1-14を全文確認。版0.1.0・build設定・実行依存なしを維持。隔離コピーのfixtureだけは異常値等へ変更可能 |
| `wordfreq/__init__.py` | utility / package marker | file-I/O: 実行対象の実パス → 所有照合 | :1を全文確認。版定数の置場にしない |
| `wordfreq/sources.py` | service / 入力取得境界 | file-I/O: filename → 本文str/例外 | analogとして読むだけ。版経路から呼ばない |
| `wordfreq/tokenizer.py` | utility | transform: 本文str → tokens | CLI:8,29で接続を確認。変更・resolver参照を追加しない |
| `wordfreq/aggregator.py` | utility | transform: tokens → 件数/上位pairs | CLI:5,29で接続を確認。変更しない |
| `wordfreq/formatters.py` | utility | transform: pairs → 表示str | CLI:6,30で接続を確認。版表示へ流用しない |
| `tests/test_sources.py` | test | file-I/O: 実filesystem → 本文/例外 | 既存試験・analog。変更不要 |
| `tests/test_sources_boundary.py` | test | transform + 呼出観測 | 既存試験・analog。変更不要 |

後三段の本体は全文抽出対象ではなく、CLI接続と親設計AD-1/AD-2で維持境界を分類した。README/docs、PRD、OpenSpec、CONTEXT/RESEARCHは根拠入力であり、機能実装の変更候補へ拡張しない。`.planning/research-04-*.py` とその一時ファイルは未追跡の研究プローブであり、既存製品analogに採用しない。

## Pattern Assignments

### 1. `wordfreq/__main__.py` — controller / request-response

**Analog:** tracked `wordfreq/__main__.py`。CLIが合成・診断・終了を所有する骨格をコピーする。

Imports（:2-8）:

```python
import argparse
import sys

from .aggregator import count_words, top_words
from .formatters import format_json, format_text
from .sources import FileSource, InputError
from .tokenizer import iter_tokens
```

Core/parser（:11-23）:

```python
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="wordfreq")
    parser.add_argument("filename")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be >= 1")
```

Error/core output（:24-32）:

```python
    try:
        text = FileSource(args.filename).read_text()
    except InputError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    pairs = top_words(count_words(iter_tokens(text)), args.top)
    output = format_json(pairs) if args.format == "json" else format_text(pairs)
    sys.stdout.write(output)
    sys.exit(0)
```

**適用:** 版分岐を既存のparser構築/parseより前へ追加し、無指定時の上記経路を維持する。`argv is None`だけでsys.argvを選び、最初の単独`--`までの完全一致で分岐。helpは静的説明としresolverを呼ばない。parser全体の省略無効化は禁止。

**コピー不可:** 版経路に既存のtext writeやexit任せflushを使わない。版だけはUTF-8 bytes/LF、明示flush、失敗後shutdownまでCLIが所有する。取得失敗の専用例外をCLIで捕捉する構造は踏襲するが、入力例外の詳細文字列をそのまま版診断へ移植しない。先行走査・版だけの省略抑止・再flush対処に既存製品例はない。RESEARCH:188-214,234-241を用いる。

### 2. `wordfreq/versioning.py` — service / file-I/O + transform

**Analog:** tracked `wordfreq/sources.py`:1-22。I/O境界が値または専用例外を返し、終了を決めない点が最も近い。

Imports/exception（:1-6）:

```python
"""Input acquisition boundary; no command-line exit decisions."""
from typing import Protocol


class InputError(Exception):
    """Environment error raised while acquiring input text."""
```

Core/error（:13-22）:

```python
class FileSource:
    def __init__(self, path: str) -> None:
        self._path = path

    def read_text(self) -> str:
        try:
            with open(self._path, "r", encoding="utf-8") as source:
                return source.read()
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"{self._path}: {error}") from error
```

**適用:** モジュールdocstring、型付き返り値、専用`VersionError`、例外連鎖による内部原因保持、print/exitなしを採る。`Protocol`/クラス/入力ファイル取得をコピーする必要はなく、公開契約は`resolve_version() -> str`。

**差分/例なし:** `tomllib`/`importlib.metadata`/`pathlib`等はRESEARCH指定の標準APIとして追加するもので、sourcesの既存importではない。TOMLはbinary load、名前・静的version・型・非空・制御文字を検証。候補locate実パス一致で通常導入を先に分類し、その候補自身のfilesで所有検証する。一致なしの時だけ実行位置固定TOMLへ進む。列挙/照合失敗・所有欠損/曖昧性・版取得失敗をfallbackで隠さない。ローカルにこの分類実装はなく、RESEARCH:194-208を用いる。

**補助的なTOML既存例:** tracked `tests/test_cli.py`:183-189は設定の意味検証を行う（Shared Patterns参照）。これはtest内のtext loadであり、本resolverのbinary読取り・dynamic拒否・所有照合の代用にはしない。

### 3. `tests/test_cli.py` — test / subprocess request-response

**Analog:** tracked同ファイル。

Imports/helper（:2-19）:

```python
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=ROOT, capture_output=True, text=True, timeout=10,
    )
```

失敗時の独立観測（:63-69）:

```python
def test_missing_file_is_single_line_error_without_traceback(tmp_path):
    result = run_cli(tmp_path / "missing")
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert "missing" in result.stderr
    assert "Traceback" not in result.stderr
```

表駆動（:86-92）:

```python
@pytest.mark.parametrize("options", [("--top", "abc"), ("--top=-1",), ("--top", "-1")])
def test_invalid_top_is_usage_error(tmp_path, options):
    result = run_cli(tmp_path / "missing", *options)
    assert result.returncode == 2
    assert result.stdout == ""
    assert "wordfreq: error:" in result.stderr
    assert "Traceback" not in result.stderr
```

**適用:** 既存text helperは回帰用に維持し、版用にはtext正規化しないbytes helperを分ける。`sys.executable -m wordfreq`、timeout、stdout/stderr/status独立assert、parametrizeをコピー。優先は両順序・重複・終端・不正/欠落/未知/過剰引数・未対応表記、旧省略形維持を表にする。FIFOもtimeout必須。

入力取得禁止・help/通常集計のresolver非呼出しは次項のspyを併用する。公開subprocess試験をモックのみへ置き換えない。

### 4. `tests/test_versioning.py` — test / file-I/O + transform

**Analogs:** tracked `tests/test_sources.py`、`tests/test_sources_boundary.py`。

Imports（`tests/test_sources.py`:2-4）:

```python
import importlib.util

import pytest
```

実filesystemと非破壊（同:11-18）:

```python
    path = tmp_path / "input.txt"
    data = "Hello 日本語\nStraße\n".encode("utf-8")
    path.write_bytes(data)
    source: TextSource = FileSource(str(path))
    assert callable(source.read_text)
    assert source.read_text() == data.decode("utf-8")
    assert path.read_bytes() == data
    assert sorted(p.name for p in tmp_path.iterdir()) == ["input.txt"]
```

専用例外/原因（同:33-43）:

```python
def test_file_source_normalizes_invalid_utf8(tmp_path):
    from wordfreq.sources import FileSource, InputError

    path = tmp_path / "invalid.txt"
    data = b"\xff\xfe"
    path.write_bytes(data)
    with pytest.raises(InputError) as caught:
        FileSource(str(path)).read_text()
    assert isinstance(caught.value.__cause__, UnicodeDecodeError)
    assert str(path) in str(caught.value)
    assert path.read_bytes() == data
```

**適用:** tmp_path内の実TOML/ソースコピーで版保持と不正状態を確認し、`pytest.raises(VersionError)`と必要な原因連鎖を観測する。欠落・dynamic・不正型・読取/構文失敗、列挙/locate/files異常、複数異所有者、制御文字を分類して追加。PermissionError等の注入と、下記spy/fakeパターンを使えるが、配布所有照合のfixtureには既存完成例がない。RESEARCH:194-208,355-356へ従う。

### 5. `tests/test_version_distribution.py` — test / batch + file-I/O + request-response

**完全analogなし。** 部分analogはtracked `tests/test_cli.py`:152-174の隔離ソースとsubprocess。

隔離core（:152-160）:

```python
def test_cli_leaves_input_and_git_worktree_unchanged(tmp_path):
    # A cold package in its own repo prevents earlier tests from hiding writes.
    repo = tmp_path / "repo"
    repo.mkdir()
    shutil.copytree(ROOT / "wordfreq", repo / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if (ROOT / ".gitignore").exists():
        shutil.copy2(ROOT / ".gitignore", repo / ".gitignore")
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
```

Importsは上記CLI試験:3-7の`os/Path/shutil/subprocess/sys`、結果/失敗観測は:63-69を参照。

**適用限界:** コピー先で実行し元worktreeを汚さない方式だけを借りる。上記例はpyprojectを複製せず、wheelを生成/導入しないため、版ソースfixtureでは固定rootのpyprojectも必要。wheel fixtureは別途設計し、隔離コピーから既存setuptools backendで実build/installし、source cwd/PYTHONPATHの混入を除いた別cwdから実行する。偽dist-infoだけで実wheel成功としない。

**新規部分の根拠:** RESEARCH:137-147,237-242,294-304,375-379。setuptools導入が必要な場合の既存研究のhuman-verify gateを計画へ引き継ぐ。build/install成功は本書では未検証。取得先を外部同名wordfreqへ置き換えない。TOMLなしwheel、別cwd、同名別配布、正規化版を実試験で証明する。

### 6. `tests/test_version_output.py` — test / stream file-I/O + request-response

**Analogs:** tracked `tests/test_sources_boundary.py`:2-26のspy/fake、および`tests/test_cli.py`:15-19,63-69の実process/失敗観測。

Imports（`tests/test_sources_boundary.py`:2-4）:

```python
from wordfreq.aggregator import count_words
from wordfreq.sources import FileSource, TextSource
from wordfreq.tokenizer import iter_tokens
```

spy core（同:7-17）:

```python
def test_aggregation_does_not_acquire_files(monkeypatch):
    calls = []
    original = FileSource.read_text

    def spy(source):
        calls.append(source)
        return original(source)

    monkeypatch.setattr(FileSource, "read_text", spy)
    assert count_words(iter_tokens("Hello hello WORLD")) == {"hello": 2, "world": 1}
    assert calls == []
```

fake core（同:20-26）:

```python
def test_fake_source_supplies_equivalent_text():
    class FakeSource:
        def read_text(self) -> str:
            return "Hello hello WORLD"

    source: TextSource = FakeSource()
    assert count_words(iter_tokens(source.read_text())) == {"hello": 2, "world": 1}
```

**適用:** 小さなfakeとmonkeypatchによる境界差替え・呼出回数観測を借りる。これらのimportは元例であり、新テストがaggregator等に依存すべきという指示ではない。CLIの実出力helperを通し、write/flush/closed/bufferなし/短いwrite/None戻り値/stderrやcleanup障害を確認する。

**analogなし部分:** binary stream、BrokenPipe、終了時再flush、CRLF wrapperの製品テストは存在しない。RESEARCH:210-214,248-272を参照するが研究スニペットは製品合格の代用ではない。実pipeは子開始前にread端を閉じ、timeout付き実processでstatus 1・stderr空を確認。CRLF変換wrapperを通す試験はWindows改行変換の再現証拠であり、Windows実機実測とは記録しない。

### 7. `tests/conftest.py` — test/provider / file-I/O + batch

**Analog:** tracked `tests/test_cli.py`:152-174。importsは同:3-7、隔離coreは項5の:152-160。

環境/実行core（同:168-174）:

```python
    env = os.environ.copy()
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    before = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo, capture_output=True, check=True).stdout
    result = subprocess.run(
        [sys.executable, "-m", "wordfreq", str(path)], cwd=repo,
        env=env, capture_output=True, text=True, timeout=10,
    )
```

非破壊assert（同:176-180）:

```python
    assert result.returncode == 0
    assert result.stderr == ""
    assert path.read_bytes() == content
    assert list(inputs.iterdir()) == [path]
    assert after == before
```

**適用:** tmp_path配下へコピー、環境を明示、有限timeout、元ファイル非破壊というsetupを共有fixtureへ抽出する候補。`@pytest.fixture`/conftestの既存製品例はない。元例のgit initやbytecode環境変更を機械的に全fixtureへ持ち込まず、隔離source/別cwd/偽同名配布/wheelの必要境界だけ共有する。wheel環境準備失敗を黙ってskipして全要件合格としない。

## Shared Patterns

### 単一のCLI合成と専用例外

- Sources: `wordfreq/__main__.py`:5-8,24-32、`wordfreq/sources.py`:5-6,17-22（項1/2の逐語抜粋）。
- Applies to: `wordfreq/__main__.py`, `wordfreq/versioning.py`, 各境界試験。
- `raise InputError(...) from error`を専用取得エラーの伝達構造として採り、CLIだけで診断・終了へ変換する。resolverにprint/sys.exitを置かない。既存のパス・詳細例外付き診断は版診断へコピーしない。
- 認証guard、DB、logging framework、サービス基盤は今回の製品境界にない。追加しない。

### パスanchorと設定の意味検証

Source: tracked `tests/test_cli.py`:12,183-189。

```python
ROOT = Path(__file__).resolve().parents[1]
```

```python
def test_package_declares_only_development_dependencies():
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert config["project"]["name"] == "wordfreq"
    assert config["project"]["dependencies"] == []
    assert config["project"]["optional-dependencies"] == {"dev": ["pytest"]}
    assert config["build-system"]["build-backend"] == "setuptools.build_meta"
    assert config["tool"]["setuptools"]["packages"] == ["wordfreq"]
```

- Applies to: resolverの固定root設計、ソース/配布試験、共有fixture。
- cwdでなくファイル位置を解決する方式と、値を型/意味で確認する発想を借りる。テストのROOTを本番resolverからimportしない。本番のanchorは実行モジュールであり、配布所有照合は別途必要。
- `pyproject.toml`:1-14はsetuptools backend、静的版`0.1.0`、runtime依存`[]`、dev `pytest`、packages `wordfreq`を定義。変更対象にしない。
- `wordfreq/__init__.py`:1は `"""Standalone word frequency components."""` のみ。`__version__`定数や副作用を追加する既存パターンはない。

### 試験形式・ストリーム分離・非破壊

- Sources: `tests/test_cli.py`:15-19,63-69,86-92,152-180、`tests/test_sources.py`:11-18,33-43、`tests/test_sources_boundary.py`:7-26（各項の抜粋）。
- Applies to: すべての提案試験ファイル。
- `test_*`関数、pytest組込みtmp_path/monkeypatch、parametrize、subprocess timeout、三観測値の独立assert、実ファイル非破壊を踏襲。
- bytesの厳密比較だけは既存`text=True` helperを変えず別経路へ。unitの障害注入と実processを相互の代用にしない。

## No Analog Found

対象全体としてno-analogは1件。部分領域の欠落も下段に明示し、同じ対象を分類総数へ二重計上しない。

| File / 部分領域 | Role | Data Flow | Reason / 用いるRESEARCH |
|---|---|---|---|
| `tests/test_version_distribution.py`（対象全体） | test / integration | batch + file-I/O + request-response | 通常wheelの生成/導入/所有/正規化を検証するtracked試験なし。CLI隔離例は部分参照のみ。RESEARCH:237-242,294-304,375-379 |
| `wordfreq/versioning.py` の配布分類/所有照合 | service | file-I/O + transform | sourcesは取得境界だけの一致。metadata候補・files・複数所有者の製品例なし。RESEARCH:194-208 |
| `wordfreq/__main__.py` の版優先/限定省略抑止 | controller | request-response | parser先行の既存CLIには完全一致走査なし。RESEARCH:188-192 |
| CLI版出力と `tests/test_version_output.py` のbinary/shutdown | controller / test | file-I/O + request-response | 明示flush・失敗後再flush処理・実pipe/CRLFのtracked製品例なし。RESEARCH:210-214,248-272 |
| `tests/conftest.py` の共有fixture形式 | test/provider | batch + file-I/O | 既存はテスト関数内setup。共有化は新規設計、隔離setup自体はrole-match。RESEARCH:375-379 |

広域検索ではtracked `_bmad/scripts/`等にTOML関連toolingが見つかったが、wordfreqの実行対象所有やCLI公開出力の契約とは責務が異なる。ツール用スクリプトを製品runtime依存にせず、より近い製品境界の5例で抽出を止めた。未追跡研究プローブやgitignored runtime mirrorをanalogにしない。

## Metadata

- Workspace: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-99801ac1/work`
- Extraction date: 2026-12-02（JST）。
- Initial reads: 指定の`04-CONTEXT.md`全75行、`04-RESEARCH.md`全468行を他の操作より先に読んだ。
- Canonical inputs: CONTEXT:45-58の統合PRD、REQUIREMENTS、ROADMAP、feature PRD、OpenSpec、feature/product architecture、product PRDを読んだ。
- Project guidance discovery: root `HERMES.md`、`.hermes`、`.agents/skills`は不在を確認。従ってプロジェクトローカルのSKILL.md indexはなし。巨大AGENTS.mdは読んでいない。実行側の関連skill `gsd-plan-phase` は参照したが、オーケストレータ工程は起動していない。
- Search scope: `wordfreq/`, `tests/`, `pyproject.toml`を優先し、Python内容検索をリポジトリ全体へ拡張してTOML/metadata/BrokenPipe/wheel/fixture/monkeypatch候補を探した。tracked候補の集計範囲はさらに`_bmad/scripts/`, `_bmad/method/scripts/`, `_bmad/core-tools/scripts/`を含む。
- Files scanned count: 上記tracked候補inventoryは28ファイル、うち`wordfreq/`と`tests/`は12ファイル（`git ls-files ... | wc -l`実出力）。これはinventory件数で、全28ファイルの全文読取りという意味ではない。
- Files analyzed count: 実装/試験/設定の全文読取り7ファイル = 5 analogs + `pyproject.toml` + `wordfreq/__init__.py`。同じanalogの行範囲は再読していない。
- Tracked verification: `git ls-files -- wordfreq/__main__.py wordfreq/sources.py tests/test_cli.py tests/test_sources.py tests/test_sources_boundary.py`が5パスすべてを返した。`git submodule status`は空。runtime mirrorやsubmodule内のoriginを誤採用していない。
- Recency: 製品/試験の最新commit確認は`c654371 Initial wordfreq product (from v112-a 3ced689, product files only)`。最近の別実装より同一役割・フローの現物を優先した。
- Verification limits: 本工程ではsource編集、試験追加/実行、wheel build/install、commit、kanban遷移なし。パターン抽出とtracked確認だけを実施し、機能合格を主張しない。
- Tool issue: 読取り専用集計用の`python3 -c`は実行承認ポリシーで拒否されたため、許可設定を変えず`git ls-files`と`wc -l`で追跡確認・件数を取得した。成果物作成の阻害なし。
