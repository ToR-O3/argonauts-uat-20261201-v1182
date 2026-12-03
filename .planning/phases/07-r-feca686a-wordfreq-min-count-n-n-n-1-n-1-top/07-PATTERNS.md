# Phase 07: wordfreq --min-count - Pattern Map

- **Mapped date:** 2026-12-03（`date -I` 実測）
- **Files analyzed:** 変更候補5ファイル。製品の新規ファイルは不要。
- **Analogs found:** 追跡済みの実ソース5ファイル。下記の現物を各1回全文読取し、ここで探索を終了した。
- **Scope:** REQ-08〜REQ-11 / FR-101〜FR-104。CONTEXT D-01〜D-11を固定条件として扱う。これは実装計画・実装・機能合格・受容判定ではない。

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `wordfreq/aggregator.py`（Modified、新関数追加） | utility / 純粋ドメイン集計 | インメモリCounter変換（非CRUD、非I/O） | 同ファイル `count_words` L14–18、`top_words` L21–23、`filter_short_words` L7–11 | Exact: 同役割・同集計フロー。ただし閾値Counter変換そのものは新規 |
| `wordfreq/__main__.py`（Modified） | controller / CLI composition | request-response（argv→取得→純粋段→stdout/exit） | 同ファイル `build_parser` L73–95、`main` L115–139 | Exact: 同parser・同パイプライン |
| `tests/test_aggregator.py`（Modified） | test / unit | 純粋変換の契約・非破壊性・状態分離 | 同ファイル L28–54、L57–83、L138–170、L183–208 | Exact: 同役割・同ドメインフロー |
| `tests/test_cli.py`（Modified、README検証を含む） | test / integration | subprocess request-response、file I/O、main境界観測 | 同ファイル L24–28、L159–238、L241–369、L501–538、L1617–1644 | Exact: 同CLI・同境界フロー |
| `README.md`（Modified、英語 `Usage` 追加） | documentation（utility利用契約、configではない） | file I/Oを伴うCLI request-responseの利用例 | 同ファイル L5–24、L44–62 | Role: 同用途の説明と実行例。英語Usageと生出力ブロックの完全一致契約は未存在 |

役割分類の定型（controller/component/service/model/middleware/utility/config/test）に文書は含まれないため、READMEだけはdocumentationを明示した。無関係なconfigに分類しない。実装時の配置は既存2ソース・2試験・1文書への追加で足りる。テスト名の確定や別ファイルへの分割は計画者の裁量だが、新framework・共通fixture・sample.txtの追跡追加を必要条件にしない。

### Tracked-source gate

リポジトリルートで `git ls-files -- wordfreq/aggregator.py wordfreq/__main__.py tests/test_aggregator.py tests/test_cli.py README.md` を実行し、以下5パスすべてに非空の追跡結果を確認した。

```text
README.md
tests/test_aggregator.py
tests/test_cli.py
wordfreq/__main__.py
wordfreq/aggregator.py
```

アナログはすべて上記ルート内の追跡ファイルであり、runtime/install mirrorやsubmoduleの中身を候補にしていない。`HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills`、`.agents/skills` は存在確認で未検出。追加のプロジェクト指示・skill indexはない。

## Pattern Assignments

### 1. `wordfreq/aggregator.py` — 純粋な新Counter段

**Closest analog:** `wordfreq/aggregator.py:2–4,7–23`（同役割＋同集計フロー）。

**Imports / core の現物抜粋:**

```python
# wordfreq/aggregator.py:2–4
from collections import Counter
from collections.abc import Iterable, Iterator
from typing import AbstractSet

# wordfreq/aggregator.py:14–18
 def count_words(
     tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()
 ) -> Counter[str]:
     """Count tokens not exactly present in the normalized exclusion set."""
     return Counter(token for token in tokens if token not in excluded)
```

上の関数抜粋は表示用の先頭1空白を除けば現物の内容。既存APIは `count_words(tokens, excluded)` であり、第2引数を落とさない。新段でも既存の `Counter` import、型注釈、短いdocstring、ローカルな選別を倣い、共有可変状態と外部I/Oを持ち込まない。

**選別・順序の現物抜粋:**

```python
# wordfreq/aggregator.py:7–11
 def filter_short_words(tokens: Iterable[str]) -> Iterator[str]:
     """Yield normalized tokens of at least two code points, unchanged."""
     for token in tokens:
         if len(token) >= 2:
             yield token

# wordfreq/aggregator.py:21–23
 def top_words(counts: Counter[str], n: int) -> list[tuple[str, int]]:
     """Return up to n pairs by descending count, then ascending word."""
     return sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]
```

**適用境界:** `filter_counts(counts: Counter[str], min_count: int) -> Counter[str]` は固定API。閾値はCLIで検証済みの1以上を前提にし、新しいCounterを返す。短語フィルタから借りるのは包含境界と語を変更しない選別の責務であり、Iterator返却や遅延性はコピーしない。`top_words` の件数降順・同数時語昇順を維持し、`most_common` に置き換えない。

**Guard / errors / validation:** この純粋段にparser、exit、InputError処理、再casefoldを追加しない。空・全除外でも空Counterで成功する。APIの新しい下限例外を創作しない。

**Testing analog:** 下記2ではなく、Assignment 3のCounterスナップショット・別呼出し分離・I/O禁止を使う。

### 2. `wordfreq/__main__.py` — 同一parserへの追加と段接続

**Closest analog:** `wordfreq/__main__.py:7–10,73–95,115–139`。

**Imports / parser guard の現物抜粋:**

```python
# wordfreq/__main__.py:7–10
from .aggregator import count_words, filter_short_words, top_words
from .formatters import format_json, format_text
from .sources import ExclusionFileSource, FileSource, InputError
from .tokenizer import iter_exclusion_words, iter_tokens

# wordfreq/__main__.py:79–81
    parser.add_argument("filename")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--format", choices=["text", "json"], default="text")

# wordfreq/__main__.py:115–120
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be >= 1")
    if args.exclude == "":
        parser.error("--exclude requires a non-empty FILE")
```

**適用:** `--top` の標準 `type=int` / storeを最も近いアナログとし、同じparserへ `--min-count` を `type=int`, `default=1`, `metavar="N"` で追加する。解析は1回。下限検証はtop→min_count→既存空FILE検証→取得の順とし、min_countの診断は `parser.error("--min-count must be >= 1")`。独自正整数型、先読み、二重parseは作らない。

**Core / error boundary の現物抜粋:**

```python
# wordfreq/__main__.py:128–139
    try:
        text = FileSource(args.filename).read_text()
    except InputError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    tokens = iter_tokens(text)
    if args.exclude_short:
        tokens = filter_short_words(tokens)
    pairs = top_words(count_words(tokens, excluded), args.top)
    output = format_json(pairs) if args.format == "json" else format_text(pairs)
    sys.stdout.write(output)
    sys.exit(0)
```

既存の除外ファイル取得はL121–127で入力取得より先、失敗2の独立した境界。入力取得失敗1と混同しない。新段は `count_words(tokens, excluded) → filter_counts(..., args.min_count) → top_words(..., args.top)` とCLIだけで合成し、省略時にも1を渡す。既存 `--exclude-short` を飛ばさない。整形後に一度stdoutへ渡す現在の責務を維持する。

**互換guard:** L14–20 / L98–114の完全一致version分岐は既存責務であり、新引数の走査を追加しない。標準help actionと一意prefixを維持する。help説明の継続文字列はL82–94の既存オプションを倣えるが、文言はCONTEXT D-07に固定。

**Testing analog:** Assignment 4の実subprocess＋同じargvのmain境界観測を使う。出力一致だけで段順の証拠としない。

### 3. `tests/test_aggregator.py` — Counterの非破壊・分離・純粋性

**Closest analog:** `tests/test_aggregator.py:2–6,28–54,57–83,138–170,183–208`。

**Imports / core assertions の現物抜粋:**

```python
# tests/test_aggregator.py:2–6
from collections import Counter
import importlib
import importlib.util

import pytest

# tests/test_aggregator.py:183–189
 def test_top_words_sorts_frequency_then_word():
     aggregator = importlib.import_module("wordfreq.aggregator")
     assert callable(getattr(aggregator, "top_words", None)), "top_words is required"
     counts = Counter({"zoo": 5, "rare": 1, "middle": 3, "apple": 5})
     original = counts.copy()
     assert aggregator.top_words(counts, 3) == [("apple", 5), ("zoo", 5), ("middle", 3)]
     assert counts == original
```

**適用:** `pytest.mark.parametrize` の入力・期待値・idの表（L9–27、L86–93）を使い、未満/一致/超過、min_count=1、空Counter、全除外を独立期待値で示す。コピー前後一致に加えて新APIでは `result is not counts` を確認する必要がある。これは追加すべき固定契約であり、現物の既存assertとは区別する。

**状態分離の現物抜粋:**

```python
# tests/test_aggregator.py:67–74
    saved = result.copy()
    assert count_words(iter(tokens)) == Counter({"apple": 2, "pear": 1, "plum": 1})
    assert count_words(iter(tokens), other) == Counter({"apple": 2, "plum": 1})
    assert count_words(iter(tokens), first) == saved
    assert result == saved
    assert first == snapshots[0]
    assert other == snapshots[1]
    assert tokens == snapshots[2]
```

**Guard / I/O禁止の現物抜粋:**

```python
# tests/test_aggregator.py:148–157
    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("short filtering must not perform I/O")

    # Only the actual filter creation/consumption interval forbids I/O.
    with monkeypatch.context() as patcher:
        patcher.setattr(builtins, "open", forbidden)
        patcher.setattr(io, "open", forbidden)
        patcher.setattr(builtins, "input", forbidden)
        patcher.setattr(builtins, "print", forbidden)
```

対象関数を呼ぶ区間だけpatchし、L167–170の出力空・禁止呼出し空・スナップショット一致を踏襲する。Counter変換には短語Iteratorの遅延性試験（L105–135）を移植しない。大きいcount値を壊さない既存試験L202–208も参考になるが、新しい製品上限は設けない。

**Error / validation:** 1以上が関数の前提。引数エラー2やhelpは単体試験へ持ち込まずCLI側で検証する。

### 4. `tests/test_cli.py` — バイト・優先順・READMEの統合試験

**Closest analog:** `tests/test_cli.py` の既存短語・除外機能試験。以下は同一ファイル内の抜粋であり、別アナログ数には数えない。

**Imports / subprocess core の現物抜粋:**

```python
# tests/test_cli.py:24–28
 def run_cli_bytes(*args, cwd=ROOT, env=None):
     return subprocess.run(
         [sys.executable, "-m", "wordfreq", *map(str, args)],
         cwd=cwd, env=env, capture_output=True, timeout=10,
     )

# tests/test_cli.py:532–538
 def test_short_output_bytes_matrix(tmp_path, data, options, expected):
     path = tmp_path / "input.txt"
     path.write_bytes(data)
     result = run_cli_bytes(path, "--exclude-short", *options)
     # Compare the entire stream, including JSON spaces, ASCII escapes and LF.
     assert (result.returncode, result.stdout, result.stderr) == (0, expected, b"")
     assert path.read_bytes() == data
```

トップレベルimportはL2–12にjson/os/Path/shutil/subprocess/sys/pytest等があり、ROOTはL14。`run_cli`（L17–21）はtextモードなので、text/JSONの厳密出力とREADME期待ブロックにはbytes版を使う。L514–530は空text `b""` と空JSON `b"[]\n"` の固定オラクル。

**引数guard / main観測の現物抜粋:**

```python
# tests/test_cli.py:204–209
        with monkeypatch.context() as patcher:
            patcher.chdir(tmp_path)
            patcher.setattr(cli.FileSource, "read_text", forbidden if argument_error or
                            case.startswith("exclude-") else read_input)
            patcher.setattr(cli.ExclusionFileSource, "read_text",
                            forbidden if argument_error else read_exclusion)

# tests/test_cli.py:223–231
            with pytest.raises(SystemExit) as caught:
                cli.main(args)
        captured = capsysbinary.readouterr()
        assert_result(caught.value.code, captured.out, captured.err)
        assert (caught.value.code, captured.out, captured.err) == (
            result.returncode, result.stdout, result.stderr)
        assert calls == ([] if argument_error else ["exclude"] if case.startswith("exclude-")
                         else ["exclude", "input"] if uses_exclusion else ["input"])
        assert forbidden_calls == []
```

対象パスだけstat/openを禁止するguardはL124–137 / L210–213。locale探索まで禁止しない理由はL1083–1085に明記されている。L159–176の共通判定は成功0・両ストリーム、失敗時stdout空・診断句・Tracebackなしを分ける。usage内のオプション名ではなく最終診断の内容を比較する。

**適用する試験群:**

- 数値表記、欠落、等号/分離、4種prefix、重複、help到達順は既存parametrize（L241–280、L942–976）を構成の手本にする。各期待はCONTEXT D-04〜D-07 / 確定仕様から採る。除外ファイルの「最後だけ取得」は参考になるが、整数変換は各出現で実施され、途中の変換失敗は後続で救済されない点が異なる。
- help説明の空白正規化の現物はL309–317の `text = " ".join(stdout.decode().split())`。新契約ではその前にANSI除去が必要。生出力の比較へこの正規化を流用しない。
- `allow_abbrev is True` はL336、連続mainによる状態漏れ検知はL346–357、version迂回はL397–410を踏襲する。新段も禁止対象へ加える必要があるが、本資料では変更しない。
- 段順観測の手本はL149–157の `calls.append(...)` と事前順序assert。新しくcount結果・filter戻り値・top受渡しを観測する場合も実処理をdelegateし、元Counterと新Counterの境界を確認する。閾値とtopは逆順でも出力一致し得るため、出力例だけでは固定接続を証明できない。
- 実権限拒否のskipと別のPermissionError注入はL178–200、必ず復元するfinallyはL232–238。skipを権限境界の合格と数えない。

**README検証の現物抜粋:**

```python
# tests/test_cli.py:1621–1629
 def test_readme_exclude_example(tmp_path, output_format, expected):
     readme = (ROOT / "README.md").read_text(encoding="utf-8")
     assert "## 使い方" in readme
     assert "```sh\n" in readme
     example = readme.split("```sh\n", 1)[1].split("```", 1)[0]
     assert "apple apple pear" in example
     assert "APPLE" in example
     command = "python3 -m wordfreq input.txt --exclude exclude.txt --top 2"
     assert command in example
```

L1631–1639はREADMEから抜いた例をtmp_pathで実行し、終了・両ストリーム・生成内容を照合する。これは原文を実行する方針のアナログ。ただし既存の最初のshフェンス抽出やshell全文実行を新機能へそのまま使わない。新試験は英語Usage節内の固定単独コマンドと期待出力を抽出し、コマンドを作り直さず、期待ブロックの実タブ・末尾LFを保って比較する。既存日本語節と最初のshフェンスを保持する。

READMEで要求される `python3 -m wordfreq sample.txt --min-count 2 --top 5` はsys.executableへの置換ではなく原文のpython3を検証する。既存sample.txtは上書きせず、必要なら隔離したリポジトリ作業コピーを用いる。隔離コピーの近い手本はL1405–1429の `shutil.copytree`＋cwd指定。作成sampleは成否によらずfinallyで削除し、既存sampleを削除しない。

### 5. `README.md` — 英語Usageを独立追加

**Closest analog:** `README.md:5–24,44–62`（文書の同役割、完全な新契約の一致ではない）。import/関数guardは非該当。

**説明・原文コマンドの現物抜粋:**

```markdown
## 使い方

リポジトリのルートから `python3 -m wordfreq 入力ファイル` で単語頻度を集計します。
`--top` は1以上（既定10）、`--format text`（既定）または `--format json` を指定できます。
入力からはUnicodeの連続した単語文字（`\w+`）を抽出します。
```

上記は `README.md:5–9`。現行例の実行行は `README.md:20` の次の原文。

```sh
python3 -m wordfreq input.txt --exclude exclude.txt --top 2
```

**Guard / validation / errors:** L14–16は同名ファイル不存在の前提と入力非破壊、L23–24は出力バイトとJSON、L53–62は引数エラー/取得エラー/優先順を説明している。説明→入力→ルートでの原文実行→期待出力という形を新Usageにも使うが、旧例の「バイト表現だけ」は今回の実出力フェンス契約を満たさない。

新節はCONTEXT D-08/D-09の必須英語句、対応Pythonとリポジトリ実行の前提、sample不存在と保護・後始末、固定入力・固定コマンド・実タブ2行の期待出力を同じ `Usage` 節へ収める。既存 `## 使い方`、最初のshフェンス、除外契約の本文を壊さない。L57の検証順に新min_count検証を反映する必要があっても、既存試験が要求する句（`tests/test_cli.py:1665`）を不用意に失わせない。

**Testing:** Assignment 4のREADME抽出・実行テストを同ファイルに追加するのが最も近い。既存 `test_readme_exclude_example` と文言在庫L1647–1673も回帰対象として保持する。

## Shared Patterns

1. **単一CLI境界:** importsと合成は `wordfreq/__main__.py:7–10,115–139`。純粋段へsources/formatters/CLI依存を持ち込まない。取得・整形・正規化を新段で再実装しない。
2. **Validationの二段階:** `type=int`（同:80）で出現順の変換、parse後の `parser.error`（同:115–120）で最終値の下限を検査。新下限はtop直後。標準help終端・prefix・最後のstore値を維持する。
3. **Error / exit:** 引数2、入力取得1、成功0は同:115–139。既存除外ファイル取得失敗2（同:122–127）は別契約として維持。新段による診断やstdout部分出力を増やさない。
4. **非破壊・状態分離:** Counterコピー比較は `tests/test_aggregator.py:183–189`、呼出し間分離は同:57–83、I/O禁止は同:138–170。新APIは値一致だけでなく別Counterという同一性条件も必要。
5. **実バイトを独立オラクルで照合:** `tests/test_cli.py:24–28,501–538`。終了値・stdout・stderrを組でassert。製品formatterで期待値を作らず、README期待出力をstripしない。
6. **非到達性と順序:** 同:204–231 / 334–367の局所monkeypatch＋capsysbinaryと実subprocessを組み合わせる。新filterもエラー/help/version時の禁止対象に含める。新段順は受渡し観測で裏付ける。
7. **文書を実行対象にする:** 同:1621–1644の原文抽出を踏襲し、英語Usage内に限定する。sample既存時保護とfinally掃除は今回の追加要件。利用例の仮生成をREADME検証の代用にしない。
8. **既存短語・除外を保持:** `wordfreq/__main__.py:121–136` と `tests/test_cli.py:440–585`。新段追加で `excluded` 第2引数、短語フィルタ、両形式、既定top=10、同数順を落とさない。

## No Analog Found

ファイル単位でアナログなしは **0**。ただし以下の細部には、確認した5ファイル内で完全一致の既存実装はない。既存例を満たしたと誤認せず、固定契約を新たに検証する。

- **Counter→閾値選別→別Counter:** 同モジュールに計数とトークン選別はあるが、新APIと新Counter同一性の試験は未存在。
- **4300上限環境での5000桁min_count:** 実subprocess helperと環境コピーの手本はあるが、子の整数変換上限を明示・確認する専用試験は未存在。製品へ固定上限や制限解除を追加しない。
- **helpのANSI除去:** 既存help試験は連続空白正規化のみ。ANSI除去を新しく補う必要がある。
- **Usage内の生期待ブロックとsample保護＋finally削除:** 既存README例は日本語・エスケープしたバイト表現であり、既存試験も入力ファイルを残す。この点はコピーせず、CONTEXT D-08/D-09を満たす新しい抽出・再現境界を設ける。

## Metadata

- **Scope:** 5変更候補 = ソース2 + 試験2 + 文書1。新規製品ファイル0。tracked analogファイル5。
- **Coverage:** Exact 4 / Role 1 / No match 0（ファイル単位、各1分類）。READMEのRole一致は完全契約一致を意味しない。
- **Date:** 2026-12-03。
- **Inputs read:** `07-CONTEXT.md` → `07-RESEARCH.md`（必須初回順）。続いてプロジェクト指示の存在確認とtracked gate、上記5ファイル全文を各1回読取。最大1711行であり、2000行超の全文取得・同じ範囲の再読取なし。
- **Verification:** ソース・試験・READMEの追跡状態と引用を現物確認。今回テストは実行していない。RESEARCHの既存788 passを新機能の合格証拠として転用しない。
- **Writes:** この `07-PATTERNS.md` のみ。実装・試験・README・受容状態・kanban lifecycle・branch・commit・push・PR・mergeは操作しない。作業開始時から存在する変更は保持する。
- **Planning boundary:** パターン参照の準備完了。Phase06のhuman_needed/未受容事項やPhase07依存を解除しない。
