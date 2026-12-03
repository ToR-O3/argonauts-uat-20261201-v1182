# Phase 10: wordfreq 結果の並び順選択 — Pattern Map

**Mapped:** 2026-12-04 (JST)
**Files analyzed:** 変更予定5ファイル、維持・回帰参照5ファイル（計10）
**Analogs found:** 変更予定5 / 5、固有の強いanalog 5ファイル

この文書は計画用の既存パターン対応表であり、実装・試験成功・人間受容の証明ではない。CONTEXT D-01〜D-12を固定契約として優先し、RESEARCHの提案はその範囲内だけで使用する。ソース、試験、README、親文書は変更しない。

## File Classification

既存ファイルへの追加なので、同一ファイルの既存機能が最も近いanalogになる。rankは同role+flow → 同role → 同flow → 最近の変更の順。今回はすべて第1基準で決まるため、新旧の推測や履歴によるtie-breakは不要。READMEのroleは指定分類に文書型がないためutility（利用案内）とする。CLIのrequest-responseはローカルargv→結果/診断を指し、HTTPではない。

| New/Modified File | Status | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|---|
| `wordfreq/aggregator.py` | 変更：order_words追加 | utility | transform / batch | 同ファイル filter_counts・top_words | exact（role+flow） |
| `wordfreq/__main__.py` | 変更：sort/help/一回合成 | controller | request-response / file-I/O | 同ファイル build_parser・main | exact（role+flow） |
| `tests/test_aggregator.py` | 変更：純粋関数試験追加 | test | transform / batch | 同ファイル min-count非破壊・top試験 | exact（role+flow） |
| `tests/test_cli.py` | 変更：subprocess・境界・文書試験と既存spy更新 | test | request-response / file-I/O | 同ファイル percent/min-count群 | exact（role+flow） |
| `README.md` | 変更：既存日本語節内への追記 | utility（文書） | request-response（CLI操作説明） | 同ファイル 使い方・Usage | exact（role+flow） |
| `wordfreq/tokenizer.py` | 維持 | utility | transform / streaming（iterator） | 追加analog探索対象外 | 語抽出・casefold所有を確認 |
| `wordfreq/formatters.py` | 維持 | utility | transform | 追加analog探索対象外 | 順序保持・列/キー/丸めを確認 |
| `wordfreq/sources.py` | 維持 | service（取得境界） | file-I/O | 追加analog探索対象外 | InputError境界を確認 |
| `tests/test_formatters.py` | 維持・回帰参照 | test | transform | 追加analog探索対象外 | 既存formatter oracleを確認 |
| `pyproject.toml` | 維持 | config | batch（ビルド定義） | 追加analog探索対象外 | 依存追加不要 |

CONTEXT:48、RESEARCH:144-165,248-258から変更予定を抽出した。新しい本番/試験ファイルは要求されていない。上表の維持ファイルを変更タスクへ膨張させない。

### Tracked-source gate / read ledger

リポジトリルートで `git ls-files -- wordfreq tests README.md pyproject.toml HERMES.md .hermes/HERMES.md .hermes/skills .agents/skills` を実行し、上表10ファイルのパスが出力されることを確認した。以下5つだけを強いanalogとして採択し、探索を停止した。インストール先・runtime mirror・隔離baselineコピーをanalogに使わない。

| Analog | Tracking | 実読範囲 | 採択理由 |
|---|---|---|---|
| `wordfreq/aggregator.py` | tracked | 1-28 全文1回 | 同所有者内の純粋な変換、新オブジェクトとkey sort |
| `wordfreq/__main__.py` | tracked | 1-166 全文1回 | 単一parserと唯一の合成境界 |
| `tests/test_aggregator.py` | tracked | 1-276 全文1回 | 型・値・非破壊・I/O禁止・top境界 |
| `tests/test_cli.py` | tracked | 1-30, 519-624, 1044-1163, 1219-1265, 1393-1491, 1540-1612, 1630-1702, 3334-3363 | 3428行のため先に検索し、非重複の必要範囲だけ取得 |
| `README.md` | tracked | 1-94 全文1回 | 日本語既存節・例・英語節の保存条件 |

補助読解はtokenizer、formatters、sources、formatter試験、pyprojectの全文各1回。これらは互換性の証拠であり、analog数に加算しない。

## Pattern Assignments

### 1. `wordfreq/aggregator.py` — utility / transform, batch

**Analog:** 同ファイル `filter_counts`（新しい返却値）と`top_words`（keyによる非破壊sort）。REQ-17〜19 / AD-101。

**Imports** — `wordfreq/aggregator.py:1-4`:
```python
"""Pure frequency counting, independent of input and output."""
from collections import Counter
from collections.abc import Iterable, Iterator
from typing import AbstractSet
```
標準ライブラリだけを使用し、CLI・sources・tokenizer・formattersをimportしない。新APIのlist/tuple型注釈に追加依存は不要。

**Core** — `wordfreq/aggregator.py:21-28`:
```python
def filter_counts(counts: Counter[str], min_count: int) -> Counter[str]:
    """Copy counts at or above the validated positive threshold, unchanged."""
    return Counter({word: count for word, count in counts.items() if count >= min_count})


def top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]:
    """Return up to n pairs by descending count, then ascending word."""
    return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
```
新規`order_words(pairs: list[tuple[str, int]], mode: str) -> list[tuple[str, int]]`へ、短いdocstring・型注釈・新オブジェクト返却を踏襲する。countは入力順の新list、wordは単語キーのsortedによる新list。既存top_wordsを変更せず、その選択済み集合だけを並べる。countで再頻度sortしない。空でも元listを返さない。

**Errors / validation:** 既存純粋段はCLI検証済み値を受ける（21-23）。独自stderr/exit/ファイル操作を追加しない。未検証modeはCONTEXT:34により公開CLI契約外であり、無根拠な追加契約を作らない。

**Testing excerpt** — `tests/test_aggregator.py:197-205`:
```python
    counts = Counter(values)
    snapshot = counts.copy()
    result = filter_counts(counts, threshold)
    assert isinstance(result, Counter)
    assert result is not counts
    assert dict(result) == expected
    assert counts == snapshot
    result["caller-mutation"] = 17
    assert counts == snapshot
```
新APIではlist型・両modeの別identity・snapshot・返却後変更の入力非波及へ置き換える。新機能試験はまだ存在しない。

### 2. `wordfreq/__main__.py` — controller / request-response, file-I/O

**Analog:** 同ファイルのparser統合、min-count/percent接続。REQ-17〜20 / AD-101〜103。

**Imports** — `wordfreq/__main__.py:7-11`:
```python
from .aggregator import count_words, filter_counts, filter_short_words, top_words
from .formatters import format_json, format_text
from .sources import ExclusionFileSource, FileSource, InputError
from .tokenizer import iter_exclusion_words, iter_tokens
from .versioning import resolve_version, VersionError
```
`order_words`だけaggregator相対importへ加える。段同士のimportを増やさない。

**Validation** — `wordfreq/__main__.py:94`:
```python
    parser.add_argument("--format", choices=["text", "json"], default="text")
```
これがsortの単一store/choices/defaultに最も近い実例。`choices=["count", "word"]`, `default="count"`を同じparserへ登録し、89-93の複数行helpスタイルで既定・両意味・top後適用を説明する。73-78のpercent限定prefix除外を保持し、全体のallow_abbrevを無効化しない。sort独自scanやcasefoldを作らない。

**Core / insertion seam** — `wordfreq/__main__.py:156-162`:
```python
    counts = count_words(tokens, excluded)
    total = sum(counts.values()) if args.percent else None
    pairs = top_words(filter_counts(counts, args.min_count), args.top)
    formatter = format_json if args.format == "json" else format_text
    output = formatter(pairs, total=total) if args.percent else formatter(pairs)
    sys.stdout.write(output)
    sys.exit(0)
```
158行の直後、159行の分岐より前に一度だけorderを合成する。分母はmin-count/top/order前の全Counterのまま、両形式へ同じorder出力を渡す。CLI内sortedや形式別sortは不可。

**Errors** — `wordfreq/__main__.py:148-152`:
```python
    try:
        text = FileSource(args.filename).read_text()
    except InputError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
```
133-140のparse→top下限→min-count下限→空除外FILE検証、142-147の除外失敗2を保存。sort choices違反はparse内で終了2、左側の型/choices違反とhelpの順を尊重する。116-132の完全一致version先行分岐は別経路のまま。

**Testing:** `tests/test_cli.py:1634-1641`のStoreAction/default/allow_abbrev確認、1651-1658のparse一回観測をsortに適用。wiringの必須更新点は後述4節。

### 3. `tests/test_aggregator.py` — test / transform, batch

**Analog:** 同ファイルの非破壊・pure/isolation・top群。REQ-17〜19。

**Imports** — `tests/test_aggregator.py:2-6`:
```python
from collections import Counter
import importlib
import importlib.util

import pytest
```
製品関数は既存例どおりテスト関数内で`from wordfreq.aggregator import ...`（194-195,260-261）。データ行列は`@pytest.mark.parametrize`（186-194）。

**Core / oracle** — `tests/test_aggregator.py:254-257`:
```python
    counts = Counter({"zoo": 5, "rare": 1, "middle": 3, "apple": 5})
    original = counts.copy()
    assert aggregator.top_words(counts, 3) == [("apple", 5), ("zoo", 5), ("middle", 3)]
    assert counts == original
```
既存top oracleを残す。order単体は意図的に単語順と頻度順が違う入力・空・1件・Unicode・巨大件数を固定期待値で検証する。countの「順序保持」は未整列のpairsでも試験し、再sortを見逃さない。両modeで新list・入力不変・tuple値/件数/選択multiset保存をassertする。

**Errors / purity** — `tests/test_aggregator.py:218-227`:
```python
    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("frequency filtering must not perform I/O")

    with monkeypatch.context() as patcher:
        patcher.setattr(builtins, "open", forbidden)
        patcher.setattr(io, "open", forbidden)
        patcher.setattr(builtins, "input", forbidden)
        patcher.setattr(builtins, "print", forbidden)
        patcher.setattr(sys.stdout, "write", forbidden)
```
製品呼出し区間だけI/O禁止を適用し、236-238のcaptured stdout/stderr空・calls空を踏襲する。別入力・連続呼出しの独立性も208-238が先例。公開CLI外の未知modeに新たな必須エラー仕様を発明しない。

### 4. `tests/test_cli.py` — test / request-response, file-I/O

**Analog:** 同ファイルpercent/min-countの実subprocess + in-process境界spy。REQ-17〜21。

**Imports / runner** — `tests/test_cli.py:2-12`はstdlib（json/os/Path/shutil/socket/stat/subprocess/sys/tomllib）→pytest、製品CLIは試験関数内import（558-559,1046）。byte oracle用helperは24-28:
```python
def run_cli_bytes(*args, cwd=ROOT, env=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *map(str, args)],
        cwd=cwd, env=env, capture_output=True, timeout=10,
    )
```
新群はこのenv引数を使用し、`NO_COLOR=1`、`FORCE_COLOR`除去、`PYTHONIOENCODING=utf-8`を明示。stdout/stderrを混ぜず、終了コードとbytesの独立期待値を維持する。

**Core external oracle** — `tests/test_cli.py:1049-1053,1069-1070`:
```python
    data = b"a a a apple apple banana banana 7 7 2026 2026 cherry"
    path.write_bytes(data)
    exclusion.write_bytes(b"APPLE\n")
    # Independent fixed ordered-pair oracle; never call product formatters here.
    words = [("a", 3), ("2026", 2), ("7", 2), ("apple", 2), ("banana", 2), ("cherry", 1)]
```
```python
    result = run_cli_bytes(*args)
    assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
```
同じ製品order/formatterを期待値生成に使わない。省略/countのbytes等価、wordで選択集合だけ同じ、top後order、両形式、割合有無、空・Unicode・既定10・同数境界・過大topを追加する。割合分母試験は533-552（全6出現に対する固定50.00/33.33/16.67）が先例。

**既存wiring spies：削除で逃げず更新する箇所**

| 既存試験・行 | 現在の観測 | 新契約への拡張 |
|---|---|---|
| test_percent_pipeline_wiring 557-622 | 597のtop直後・top list identity、620のcall列 | order spyをCLI lookupへpatch。top結果を一度受け、mode確認、新list出力を保存。formatterはorder出力identity、call列にorder一回。total=6/未指定kwargsとcounts/pairs snapshotは保持 |
| test_min_count_composition 1044-1161 | 1132の選択値、1136のtop→format直結、1151-1154のcall列/非破壊 | 選択oracleと並びoracleを分ける。top→order→format、選択元snapshotと新list別identity、除外/短語/閾値・ファイル非破壊と独立bytesは維持 |
| test_min_count_pipeline_wiring 1396-1450 | top spyまでを観測、1450はcount/filter/top列 | 既存3段spyだけなら列は変わらず自動的に失敗するとは限らない。全段契約を観測する場合にorderもspy化し列を拡張。既存出力oracleは弱めない |
| _min_count_terminal_main 1453-1488 | 1477-1479の到達禁止段一覧 | order_wordsを禁止対象に加え、help/引数終端から新段にも非到達を検証 |

**必須更新の実excerpt** — `tests/test_cli.py:589-601`:
```python
    def top_words(counts, n):
        assert calls[-1] == "filter" and counts is saved["filtered"] and n == 1
        calls.append("top")
        saved["pairs"] = original_top(counts, n)
        saved["pair_snapshot"] = saved["pairs"].copy()
        return saved["pairs"]

    def formatter(pairs, **kwargs):
        assert calls[-1] == "top" and pairs is saved["pairs"]
        assert pairs == [("apple", 3)]
        assert kwargs == ({"total": 6} if enabled else {})
        calls.append("format")
        return original_formatter(pairs, **kwargs)
```
これは現在のコードの引用であり新契約ではない。top結果とorder結果を同じidentityにする修正はD-04違反。既存count試験でも必ず新listを観測する。

**Errors / validation** — `tests/test_cli.py:1554-1563`:
```python
    result = run_cli_bytes(*args)
    observed = _min_count_terminal_main(args, {str(path), ""}, monkeypatch, capsysbinary)
    assert observed == (result.returncode, result.stdout, result.stderr)
    assert observed[:2] == (2, b"")
    errors = [line for line in result.stderr.splitlines() if line.startswith(b"wordfreq: error:")]
    assert errors == [b"wordfreq: error: " + diagnostic]
    assert result.stderr.splitlines()[-1] == errors[0]
    assert b"usage:" in result.stderr
    for forbidden in (b"No such file", b"exclusion file:", b"Traceback"):
        assert forbidden not in result.stderr
```
1540-1548の左右型違反行列、1588-1609の重複指定、1661-1700のhelp順序・折返し検証を踏襲。sortは各choices違反をparseで検出するため、先行invalidを後続wordで救済しない。min-countの下限0が後続で救済される例をそのままsortへコピーしない。不正値/欠落/空文字/WORD/w、--so、top下限との優先、左右のtop型/format choices違反、help順序、入力不存在/不正UTF-8をspec全文に対応付ける。

### 5. `README.md` — utility（文書） / request-response

**Analog:** 同ファイルの日本語使い方と英語Usage。REQ-21 / D-10。

**Imports:** 文書なので非該当。実行例は既存`-m wordfreq`形式を踏襲するが、新sort例の表記は固定契約どおり`python -m wordfreq <file> --sort count` / `python -m wordfreq <file> --sort word`。

**Core** — `README.md:5-9`:
```markdown
## 使い方

リポジトリのルートから `python3 -m wordfreq 入力ファイル` で単語頻度を集計します。
`--top` は1以上（既定10）、`--format text`（既定）または `--format json` を指定できます。
入力からはUnicodeの連続した単語文字（`\w+`）を抽出します。
```
**出力説明の先例** — `README.md:23-24`:
```markdown
結果は `pear` が1件だけです。textの出力バイト表現は `1\tpear\n`（件数、タブ、語、改行）です。
同じコマンドに `--format json` を足すと `[{"word": "pear", "count": 1}]` と末尾改行を返します。
```
既存日本語節末尾（現在62-64の境界、英語`## Usage`直前）へ小見出しと説明・両例を挿入する案が最小差分。見出し・既存説明・空行は消さず同名節を増やさない。49行の旧頻度順説明は書き換えず、追記側で「省略/countでは従来頻度順、wordは同じ上位集合を単語順」と適用範囲を明記する。既定count、同数時単語昇順、top後並替えも説明する。

**Errors / safety:** README:14-16の既存ファイル保護案内、93-94の自作sampleのみ削除方針を保存。実装後にUTF-8 `z z a`で両例を実行し、count=`2\tz\n1\ta\n`、word=`1\ta\n2\tz\n`、stderr空・終了0を確認する。このmapperでは未実行。

**Testing / safe example runner** — `tests/test_cli.py:1252-1263`:
```python
    created = False
    try:
        with sample.open("xb") as stream:
            created = True
            stream.write(data)
        result = runner(shlex.split(command), shell=False, cwd=root,
                        capture_output=True, timeout=10)
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
        return root
    finally:
        if created:
            sample.unlink()
```
新例は独立したargv期待値で検証してからshellなし実行。placeholder置換と隔離入力を使用し、既存sampleを上書きしない。READMEの更新前全bytesから挿入以外の一致を確認する（単純なprefix比較では節内追記を扱えない）。

**既存文書試験を壊さない:** `tests/test_cli.py:3342`は`readme.split("```sh\n", 1)[1]`で最初の除外例を抽出する。新shブロックを既存最初の例より前に置かない。1219-1238は英語Usage内textフェンス2個・shフェンス1個・単独min-countコマンドと期待bytesを固定する。新sort説明を英語Usage内へ入れない。3338-3361の旧shell例は保存対象の歴史的試験であり、新runnerでshell実行を踏襲する理由にはしない。

## Shared Patterns

### 純粋段と単一合成

aggregator:1-28のI/Oなし標準ライブラリ関数、CLI:7-11,153-162の一方向importと合成を全追加処理へ適用。値の流れは既存除外・tokenize・任意短語選別・count → 割合指定時の全Counter分母保存 → filter_counts → top_words → **追加order一回** → 共通formatter → stdout。再casefold・再集計・形式別orderは不可。

### 出力・割合は既存投影を保存

互換性の実物抜粋（analog追加ではない）:

`wordfreq/formatters.py:12-18`:
```python
    if total is None:
        return "".join(f"{count}\t{word}\n" for word, count in pairs)
    lines = []
    for word, count in pairs:
        q = _percentage_hundredths(count, total)
        lines.append(f"{count}\t{q // 100}.{q % 100:02d}%\t{word}\n")
    return "".join(lines)
```
`wordfreq/formatters.py:23-29`:
```python
    if total is None:
        items = [{"word": word, "count": count} for word, count in pairs]
    else:
        items = [{"word": word, "count": count,
                  "percentage": _percentage_hundredths(count, total) / 100}
                 for word, count in pairs]
    return json.dumps(items, ensure_ascii=True) + "\n"
```
割合ありの三列/三キー、5-7の整数half-up helper、全Counter分母を保つ。旧二列/二キー規範は割合なし、旧頻度順規範は省略/countに限定適用する（D-05）。`tests/test_formatters.py:43-56`は呼出し順、入力非破壊、キー順`["word", "count", "percentage"]`を検証する。wordでも割合を消したり分母を表示集合合計へ変えたりしない。

### Validation / error ownership

CLI:133-152がparser/検証/取得順と終了を所有する。`wordfreq/sources.py:19-24`は次の取得例外変換だけを所有し、sort追加で変更しない:
```python
    def read_text(self) -> str:
        try:
            with open(self._path, "r", encoding="utf-8") as source:
                return source.read()
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"{self._path}: {error}") from error
```
argparse失敗は2、入力失敗は1、除外失敗は2、成功は0を維持し、取得失敗時にorderへ到達しないことを試験する。認証guard、DB、HTTP例外wrapper、ログ/監視基盤はこのローカルCLIのパターンではなく追加しない。

### 語の意味・依存は不変

`wordfreq/tokenizer.py:6,14-15,18-22`の`re.compile(r"\w+", re.UNICODE)`と`return word.casefold()`を唯一の抽出/正規化とする。追加NFC/NFD・locale・自然順なし。`pyproject.toml:5-11`はversion `0.1.0`、`dependencies = []`、dev `pytest`であり、sortに新依存/版固定は不要。

## No Analog Found

変更予定ファイル単位では該当なし（5/5に同role+flowの追記先あり）。ただし以下の**新しい契約そのもの**の完成済みanalogはない。既存コードの一部をそのままコピーして実装済みと扱わない。

| File / capability | Role | Data Flow | 不在部分・計画で補う内容 |
|---|---|---|---|
| aggregatorのorder_words | utility | transform | count/word二mode、両方新listのAPIは未存在。既存copy/sorted先例＋D-04で追加 |
| CLIのsort専用引数/合成 | controller | request-response | --sort登録とtop後order一回は未存在。既存format choices/parserと合成seamへ追加 |
| sort固有試験 | test | transform / file-I/O | 全specのsort oracle、order identity spyは未存在。既存試験構造を拡張する |
| README追記以外の全bytes保存試験 | test | file-I/O | 引用した既存README試験にはこの一般的な保存assertがない。D-10に基づき新規検証を設計 |

未知modeの公開エラー設計、認証、DB、ネットワーク、migration、streaming化のanalogは探索しない（要求外）。

## Metadata

- **Pattern extraction date:** terminal実測 `2026-12-04T08:10:48+09:00`。
- **Scope:** 指定workspaceのtrackedな`wordfreq/`、`tests/`、README.md、pyproject.toml。変更予定5、維持参照5、固有analog5、exact5、role-only0、flow-only0、ファイル単位no-analog0。
- **Files scanned:** 実コード/試験/README/configは10ファイル。うちCLI試験だけは検索後の8非重複範囲、他9ファイルは全文各1回。canonical文書・初期CONTEXT/RESEARCH・role定義はこのコード数に含めない。
- **Primary inputs read:** 10-CONTEXT、10-RESEARCH、指定gsd-pattern-mapper role全文。CONTEXT canonical_refsの合成PRD、feature PRD/spec/spine、親PRD/spine、ROADMAP、REQUIREMENTSも全文読解した。
- **Project directives discovery:** HERMES.md、.hermes/HERMES.md、.hermes/skills、.agents/skillsはいずれもread_fileでnot found。したがってproject-local SKILL.mdは発見されず、巨大AGENTS.mdは読んでいない。上位環境設定まで不存在という主張ではない。
- **Authority / caveat:** feature PRD/spec/spineに残るREADME節「新設」・二列/二キー表現は、最新CONTEXT D-05/D-10の限定改訂を適用する。親文書を更新せず、回答済み事項を新たな未決に戻さない。Phase9依存と過去人間受容の記録は変更しない。
- **Verification boundary:** tracked gateと実読・行番号付き抜粋を確認。RESEARCHの既存baseline成功は本mapperの再実行でもsort機能成功でもない。新機能実装、pytest、README例実行、受入は未実施。
- **Write scope:** この10-PATTERNS.mdだけ。ソース/試験/README編集、commit、board transition、phase state更新は行わない。作業開始時から存在するdirty/untracked資産には触れない。
