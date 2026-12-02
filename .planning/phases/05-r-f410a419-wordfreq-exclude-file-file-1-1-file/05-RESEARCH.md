# Phase 05: wordfreq --exclude FILE — Research

<user_constraints>
## User Constraints (from CONTEXT.md)

DATA_09ccd313_START
### Implementation Decisions

### 除外ファイルと照合
- D-01: REQ-03 / FR-101 / RULE-101。UTF-8厳密復号、先頭BOMを1つだけ除去する。LFだけで行分割しCRLFも同じ結果とする。単独CR・U+2028・U+0085は行内では分割しない。
- D-02: 各行にUnicodeのstr.strip()を適用し、空行と先頭#の行を無視する。残る行全体を1項目とし、分割・インラインコメント除去・正規表現解釈・警告を追加しない。途中BOMは保持する。don't、e-mail、two words、apple # memoを展開しない。
- D-03: 既存iter_tokensのUnicode \\w+抽出を変更しない。入力語と除外項目はtokenizerが所有する同じcasefold処理だけで正規化し、完全一致で除外する。lowerへの変更、NFC/NFD変換、部分一致を追加しない。重複項目は結果に影響しない。StraßeとSTRASSEは一致、NFC caféとNFD caféは一致しない。
- D-04: 除外後に計数と上位選択を行う。--top既定10・1以上、件数降順・同数は正規化語昇順、既存text/json形式を維持する。a a a b b c dからaを除き--top 2はb=2、c=1。全除外はtextが空、jsonが[]と末尾改行、終了0。空・コメントだけの除外は指定なしと同じ結果。

### CLI・取得・失敗
- D-05: --excludeは任意単一値。省略時の既存抽出・件数・順序・出力・終了を維持する。重複時は最後のFILEだけ使用し前のパスは検査も読込も併合もしない。
- D-06: FILE不足、--exclude=、--exclude ""は引数エラー2・stderr案内・stdoutなし、取得なし。-は通常ファイル名でstdinではない。ハイフン開始名は--exclude=-x.txtで指定可能。
- D-07: 引数解析、既存--topと空FILE妥当性確認、除外取得、入力取得の順。通常ファイルと通常ファイルへのsymlinkだけを許可し、FIFO・デバイス等は開いて待機・内容読取せず拒否する。
- D-08: REQ-03 / RULE-102。除外の不存在・非通常ファイル・権限不足・復号失敗は除外という役割・指定パス・原因をstderrへ示し終了2、stdout・tracebackなし。入力失敗は既存1を維持する。両方不存在・同一不存在パスも除外失敗2を先に示す。--top 0は除外不存在より優先。
- D-09: REQ-04 / FR-102。helpは用途、--exclude FILE、省略時除外なし・最後の指定優先に加えUTF-8、1行1項目、空行・コメント・前後空白・casefold完全一致を説明する。help表示に到達すればI/Oなしstdout案内・stderr空・終了0。--exclude missing.txt --helpは成功、--exclude --helpは先行FILE不足2・stdoutなし・I/Oなし。

### READMEと受入
- D-10: REQ-05 / FR-103。READMEの使い方に入力apple apple pear、除外APPLE、--excludeと--topのコマンド、pearが1件の再現例を載せる。UTF-8・1行1項目・空行コメント・Unicode前後空白・LF/CRLFだけの境界・BOM1つ・casefold完全一致・NFC/NFD変換なし・行非分割を説明する。
- D-11: READMEは省略・重複・除外後top・全除外時両出力・通常ファイル限定・特殊名-とハイフン開始名・空FILE・help不足優先・除外失敗2と入力失敗1の差も説明する。helpと矛盾させない。
- D-12: SM-101/102。取得、行解釈、集合除外の単体試験と実CLIの両形式・順序・失敗・help・README現物確認を計画する。除外なしの既存試験と親FR-1〜FR-4を退行なく維持する。文書検査と新機能合格を混同しない。

### 設計境界
- D-13: 親AD-1〜AD-4とfeature AD-101〜AD-106を拘束条件とする。CLIのみが合成・引数・stdout/stderr・終了を所有し、sources/tokenizer/aggregator/formattersの葉は相互importもCLI依存もしない。純粋段にI/Oを追加しない。
- D-14: sources.ExclusionFileSource(path: str).read_text() -> strを追加する。改行非変換、厳密UTF-8、先頭BOM1つ除去、OSError/UnicodeDecodeError/非通常拒否をInputErrorへ変換する。既存FileSourceを変更しない。
- D-15: tokenizer.iter_exclusion_words(text: str) -> frozenset[str]を追加する。aggregator.count_words(tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()) -> Counter[str]とし既存1引数互換を維持する。aggregatorは再正規化しない。top_words・formatters契約を維持、渡された集合・Counter・リストを非破壊としプロセス共有キャッシュを設けない。
- D-16: 新規実行依存・DB・API・サーバー・認証・設定保存を追加しない。既存標準ライブラリ構成を継続し対応Python/OSや性能上限を創作しない。

### Claude's Discretion
- 通常ファイル確認とオープンの具体的手段・競合対策、補助関数名、原因が分かる診断の正確な文言、試験fixture配置。確定外部動作と接続APIを変えない範囲で選ぶ。

## Deferred Ideas
- 複数除外ファイル併合、正規表現、GUI、外部連携、語抽出変更、ストリーミング化、配布・運用・対応環境の新規方針は対象外。
- この工程では計画まで。コード・試験・README実装と機能合格判定は後続工程。
DATA_09ccd313_END

上記は拘束条件の原文引用。[VERIFIED: .planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-CONTEXT.md:16-41,68-71]
</user_constraints>

## Summary

**推奨:** 既存CLIの通常集計経路に、専用除外取得→行解釈→集合を渡す計数を接続する。版表示の先行分岐と既存入力取得は触らず、tracerとして実CLIのtext/json成功を先に計画し、その後にUnicode・失敗順序・特殊ファイル・案内の境界を拡張する。接続APIは設計の `ExclusionFileSource(path: str).read_text() -> str`、`iter_exclusion_words(text: str) -> frozenset[str]`、`count_words(tokens: Iterable[str], excluded: AbstractSet[str] = frozenset()) -> Counter[str]` をそのまま用いる。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:45-87]

計画上の難所は機能量でなく、改行非変換、正規化所有、I/O開始前の引数処理、失敗の役割分離である。現在の入力取得は `open(self._path, "r", encoding="utf-8")` なので、同じ入口を除外用に流用すると単独CRが改行へ変換される。通常入力の契約を保つため専用入口にする。[VERIFIED: wordfreq/sources.py:13-22] [CITED: https://docs.python.org/3.14/builtins/functions.html#open]

調査時の既存全体は実行結果 `389 passed in 19.07s`、短縮対象は `197 passed in 6.69s`。これは既存ベースラインであり除外機能の合格ではない。Phase 4は `human_needed`、`four human flags unresolved` のまま、Phase 5の依存は `Phase 4`。研究・計画は可能だが実装開始・受入移行を自動承認しない。[VERIFIED: 本調査 terminal実行 2026-12-02、下記再現コマンド] [VERIFIED: .planning/STATE.md:3-6,61-64] [VERIFIED: .planning/ROADMAP.md:43-48]

## Architectural Responsibility Map

| 能力 | Primary Tier / owner | Secondary | 拘束根拠 |
|---|---|---|---|
| 引数・取得順・役割別終了・出力 | ローカルCLI / `__main__` | sourcesの例外 | `AD-105`、`InputError` を除外 `2` / 入力 `1` に変換する。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:77-81] |
| 除外通常ファイル取得 | ローカルI/O / sources | OS | `ExclusionFileSource(path: str).read_text() -> str`、既存 `FileSource` 不変。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:59-63] |
| 行選別・同一casefold | 純粋変換 / tokenizer | — | `iter_exclusion_words(text: str) -> frozenset[str]`。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:65-69] |
| 完全一致除外・計数・順序 | 純粋変換 / aggregator | — | `count_words` / `top_words(counts, n)`。再正規化しない。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:71-75] |
| text/JSON直列化 | 純粋変換 / formatters | CLIが書込 | 既存 `format_text` / `format_json` を変更せず利用。[VERIFIED: wordfreq/formatters.py:5-13] |
| ヘルプ・READMEの整合 | CLI案内 / 利用文書 | 受入試験 | `AD-106`。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:83-87] |

<phase_requirements>
## Phase Requirements

| ID | 要求（対応原文） | Research Support |
|---|---|---|
| REQ-03 | `r-f410a419/FR-101`：`--exclude FILE` で除外指定して集計できる | 取得・行解釈・集合除外の接続、引数/I/O順、Security Domain、単体＋実CLIマトリクス |
| REQ-04 | `r-f410a419/FR-102`：`--help` で指定方法を確認できる | argparseの値処理を維持、help到達時I/O禁止、案内現物照合 |
| REQ-05 | `r-f410a419/FR-103`：`README.md` の使い方から利用方法を確認できる | 再現例実行と全契約チェックリストを別検証にする |

ID対応の引用 `REQ-03` / `REQ-04` / `REQ-05` と `FR-101` / `FR-102` / `FR-103`。[VERIFIED: .planning/REQUIREMENTS.md:8-10,18-20] 要求内容の原文は「頻度結果に除外単語が含まれない。」「ヘルプに `--exclude FILE` の用途と指定方法が示される。」「使い方に `--exclude FILE` と除外ファイルの記載方法が説明される。」[VERIFIED: _bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md:59-63]
</phase_requirements>

## Project Constraints / Environment Availability

- 実探索で `HERMES.md`、`.hermes/HERMES.md`、`.hermes/skills`、`.agents/skills` は各 `False`。project instructions/skillsの追加読込み対象は検出されなかった。`query agent-skills gsd-phase-researcher --skills-only` は空出力。これはプロジェクト内探索の結果であり、製品の機能不存在の推論ではない。[VERIFIED: 本調査 filesystem probe / agent-skills query]
- 設定の原値は `"commit_docs": true`、`"nyquist_validation": true`、`"security_enforcement": true`、`"security_asvs_level": 1`、`"auto_advance": false`。したがって検証・セキュリティ節を省略しない。[VERIFIED: .planning/config.json:3,25-26,50-52]
- 観測値は `Python 3.14.9`、`pytest 9.2.0`、`uv 0.12.5`、`Linux 6.18.58.1-microsoft-standard-WSL2`、`uid=1000(Yuki)`。`O_NONBLOCK`、`O_NOFOLLOW`、`O_CLOEXEC`、`mkfifo`、`symlink` は各 `True`。これは今回の環境だけの実測でありPython/OSの製品対応範囲ではない。[VERIFIED: 本調査 terminal version / uname / id / filesystem probe]
- 公式Python配信文書の表示は `3.14.10`。作業版との差を保持し更新要求にはしない。[CITED: https://docs.python.org/3.14/library/os.html]

## Standard Stack

| 区分 | 既存値・用途 | 計画への適用 |
|---|---|---|
| 配布定義 | `name = "wordfreq"`、`version = "0.1.0"`、`dependencies = []` | 新規runtime依存の導入なし。[VERIFIED: pyproject.toml:5-8] |
| ビルド | `requires = ["setuptools>=61"]`、`build-backend = "setuptools.build_meta"`、`packages = ["wordfreq"]` | 既存維持、更新/再導入をPhase 5の前提にしない。[VERIFIED: pyproject.toml:1-3,13-14] |
| 試験 | `dev = ["pytest"]` | 既存pytest fixture・subprocessを使う。版固定は行わない。[VERIFIED: pyproject.toml:10-11] |
| CLI | `argparse.ArgumentParser`、`default=10`、`choices=["text", "json"]`、`default="text"` | 通常単一値optionを追加し、引数中にファイルを開かない。[VERIFIED: wordfreq/__main__.py:73-82] |
| 純粋処理 | `re.compile(r"\w+", re.UNICODE)`、`token.casefold()`、`Counter(tokens)`、`json.dumps(items, ensure_ascii=True) + "\n"` | 抽出と直列化を維持し集合フィルターだけ挿入。[VERIFIED: wordfreq/tokenizer.py:6-18] [VERIFIED: wordfreq/aggregator.py:2-13] [VERIFIED: wordfreq/formatters.py:10-13] |
| 除外取得用stdlib | os/stat/io または組込みopen | 通常性確認、descriptor管理、厳密復号に限定する。[CITED: https://docs.python.org/3.14/library/os.html#os.open] [CITED: https://docs.python.org/3.14/builtins/functions.html#open] |

**Installation / Package Legitimacy:** 本フェーズの新規インストールは不要。既存開発環境で試験を実行済み。新規外部packageの採用がないのでregistry照合を導入条件にしない。宣言の欠落から対応Python版・対応OS・性能保証を作らない（D-16）。[VERIFIED: pyproject.toml:1-14] [VERIFIED: .planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-CONTEXT.md:38]

## Architecture Patterns / Dataflow

```text
argv → 既存の完全一致version走査 → 選択時は既存終端（解析/取得なし）
   └→ argparse → help到達ならstdout案内で終端
              → top/空FILE検証
              → exclude指定? ─ no → 空集合
                    └ yes → 通常性確認 → 厳密復号/BOM1つ除去/改行保持
                                           → LF分割/strip/コメント除去/casefold → frozenset
              → 入力取得 → 既存語抽出/casefold ─┐
                  除外集合 ────────────────────┴→ 完全一致で計数除外
                                                   → Counter → top → formatter → stdout
              失敗 → 役割別stderr・終了（途中結果なし）
```

既存version走査は `token == "--"` で止まり、それ以前の `token == "--version"` により通常解析より先に選択する。今回もこの分岐を迂回させず、除外引数との併用試験を追加する。[VERIFIED: wordfreq/__main__.py:14-20,85-103] 通常経路の追加順は設計の「`--top` と空文字FILEの妥当性を確認してから、除外ファイル、入力ファイルの順」である。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:81]

### 計画分割の推奨（実装は後続）

1. **tracer:** 3つの設計API、CLIの合成、`a a b b c` / `a` の両形式をRED→GREENで通す。葉間importは追加しない。
2. **取得の境界:** 改行保持、厳密UTF-8、BOM、通常ファイル/symlink、失敗変換をsources単体と実CLIで固定する。
3. **意味と優先順:** tokenizer共通casefold、行非分割、非破壊、一引数互換、重複・空値・help・両方不存在・特殊名を固定する。
4. **案内と全体回帰:** help/READMEの全項目とREADME再現例を確認し、既存全試験を再実行する。各検証は要件別に証跡を残す。

この分割は研究上の推奨であり、設計の拘束範囲 `AD-101`〜`AD-106` と受入 `SM-101` / `SM-102` を落とさないための配置である。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:45-87] [VERIFIED: _bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md:78-81]

### 通常ファイル検査・競合対策（裁量内推奨）

通常パスをまずstatし、通常でない対象はopen自体を呼ばず拒否する。symlinkは追跡して通常ファイルを許可する。検査後の差替えに対しては、利用可能な環境では非待機の読取専用openとfstatを併用し、descriptorの通常性・必要ならstatとの同一性を確認した後だけ本文を読む。所有descriptorは例外経路でも閉じる。無条件 `O_NOFOLLOW` は仕様の通常ファイルsymlink許可と衝突するため採用しない。通常性の事前検査とdescriptor再検査は役割が違い、一方だけで代替しない。[CITED: https://docs.python.org/3.14/library/os.html#os.stat] [CITED: https://docs.python.org/3.14/library/os.html#os.fstat] [VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:105-131]

**保証を分ける:** 既知のFIFO/deviceの「open未実行」はspyで証明し、通常ファイル→FIFO差替えはbounded childで待機しないこととread未実行を証明する。`O_NONBLOCK` はUnix固有であり、あらゆるdeviceのopen副作用や全プラットフォームの競合排除を保証するものとして記載しない。非対応環境のnative保証は本フェーズで新設しない。[CITED: https://docs.python.org/3.14/library/os.html#os.open] この限界を試験設計の注記として残し、製品の対応環境決定へ拡張しない（D-16）。[VERIFIED: .planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-CONTEXT.md:38-41]

## Don't Hand-Roll

| 問題 | 避ける独自実装 | 使用するもの・理由 |
|---|---|---|
| CLI解釈 | argvのhelp先行一括判定、ファイルを開くtype関数 | 通常のargparse単一値option＋解析後の空値検証。help/不足順を保つ。[CITED: https://docs.python.org/3.14/library/argparse.html] |
| Unicode照合 | lower、独自小文字表、Unicode正規化 | tokenizerの同一 `casefold()`。抽出は既存 `\w+` のまま。[VERIFIED: wordfreq/tokenizer.py:6-18] [VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:40-57] |
| LF限定分割 | splitlines、汎用正規表現行分割 | LFによる分割後に `str.strip()`。splitlinesはCR、U+0085、U+2028も分割する。[CITED: https://docs.python.org/3.14/builtins/stdtypes.html#str.splitlines] |
| JSON | 文字列連結、形式ごとの除外 | 既存 `json.dumps(items, ensure_ascii=True) + "\n"`。[VERIFIED: wordfreq/formatters.py:10-13] |
| 順序 | Counter.most_commonへの置換 | `sorted(counts.items(), key=lambda wc: (-wc[1], wc[0]))[:n]` を維持する。[VERIFIED: wordfreq/aggregator.py:11-13] |

## Common Pitfalls

- **既存FileSource改変:** `newline=None` 相当の入力動作を変えてしまう。専用取得とし、除外のraw改行単体試験を置く。[VERIFIED: wordfreq/sources.py:17-22] [CITED: https://docs.python.org/3.14/builtins/functions.html#open]
- **BOMをstrip対象へ追加:** 途中BOM、二重BOMまで消す。先頭1つだけをsourcesで除去し、tokenizerはBOMに触れない。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:10,28-38]
- **除外行をiter_tokensへ渡す:** `don't`、`e-mail`、`two words`、`apple # memo` を展開して誤除外する。行全体で保持し警告も出さない。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:18-22]
- **NFDのoracleを誤る:** 仕様の比較方向は入力NFC `café` / 除外NFD `café`。逆向きでは既存 `\w+` が結合文字を含めない場合があり、対称性を新たに約束しない。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:54-57] [VERIFIED: wordfreq/tokenizer.py:6-11]
- **読込をargparseへ埋め込む:** 重複の前のファイルを開く、helpでI/Oする。pathは文字列として保持し最後の値だけを後段で検査する。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:79-98,138-152]
- **空FILEをfalse扱いで省略する:** 省略と空文字を分ける。調査probeではargparseが空値を `{'filename': 'f', 'exclude': ''}` と受理したため、明示的な解析後検証が必要。[VERIFIED: 本調査 argparse probe] [VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:96-98]
- **権限試験をchmodだけで合格扱い:** 今回の非root実環境では `PermissionError` を実測したが、実行者の権限により結果が変わる。実権限拒否と注入による例外変換を別の証拠として持ち、skipは合格件数へ水増ししない。[VERIFIED: 本調査 filesystem probe] [VERIFIED: tests/test_sources.py:33-52]
- **stdoutが空だけでI/Oなしと推測:** help、引数不足、top不正、重複前pathの未検査は取得入口spyと実subprocessを併用して確認する。既存試験にも `calls == []` とtimeoutの両パターンがある。[VERIFIED: tests/test_cli.py:120-169]
- **Phase 4への退行:** `--version` の先行完全一致走査や既存省略形を変更しない。既存値 `parser.allow_abbrev is True`、`["--t", "--to", "--top"]` は試験で固定済み。[VERIFIED: tests/test_cli.py:251-260,327-338]

## Code Examples

以下は計画時の既存/公式APIパターンと受入oracleだけであり、機能実装ではない。

### 既存subprocess検証パターン（原文抜粋）

```python
return subprocess.run(
    [sys.executable, "-m", "wordfreq", *map(str, args)],
    cwd=ROOT, capture_output=True, text=True, timeout=10,
)
```

原文値 `"-m"`, `"wordfreq"`, `timeout=10` を含めそのまま引用した。[VERIFIED: tests/test_cli.py:15-19] byte単位の末尾改行確認には既存の `capture_output=True, timeout=10` の `run_cli_bytes` パターンを用いる。[VERIFIED: tests/test_cli.py:22-26]

### 値による受入oracle

仕様の原文値 `a a b b c`、除外 `a`、`--top 2` に対するtextは `2\tb\n1\tc\n`、jsonは `[{"word": "b", "count": 2}, {"word": "c", "count": 1}]` と末尾改行。jsonの意味比較だけでなく空結果の `[]`＋末尾改行もbyte比較する。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:68-77]

### probeで確認したstdlibの挙動

`open(..., encoding='utf-8-sig', newline='')` のprobe結果は `'apple\rpear\r\n\ufeffpear'`。先頭BOMを除去して途中BOMとCRを残した。これは取得方式の候補の実測であり、新APIが存在する証拠ではない。二重先頭BOM・不正UTF-8は後続取得単体試験に明示する。[VERIFIED: 本調査 raw-newlines-and-BOM probe] [CITED: https://docs.python.org/3.14/builtins/functions.html#open]

## Validation Architecture

### Test Framework / proven commands

| Property | Value |
|---|---|
| Framework | 実測 `pytest 9.2.0` / `Python 3.14.9`。開発依存は `dev = ["pytest"]`。[VERIFIED: 本調査 version出力] [VERIFIED: pyproject.toml:10-11] |
| 設定 | 専用設定の新設を前提にしない。現行pyprojectはbuild/project/optional-dependencies/setuptools定義。[VERIFIED: pyproject.toml:1-14] |
| Quick | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider --basetemp "$TMPDIR/phase05-baseline" tests/test_sources.py tests/test_sources_boundary.py tests/test_tokenizer.py tests/test_aggregator.py tests/test_formatters.py tests/test_cli.py` |
| Full | `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider --basetemp "$TMPDIR/phase05-full-baseline"` |

上記2コマンドをrepo rootで実行し、quick `197 passed in 6.69s`、full `389 passed in 19.07s`、いずれも終了 `0` を観測した。basetempはこの研究専用のscratchを使用し、後続実行では専用名へ変更する。新機能試験の実行結果ではない。[VERIFIED: 本調査 terminal実行 2026-12-02]

### Phase Requirements → Test Map

以下の追加ケース名・fixture配置は**計画推奨**（未作成）。コマンドの対象ファイルは既存であり、追加後の実行時間は未測定。

| 要求 | 振舞い | 層 / 追加先 | Automated command | 現在の充足 |
|---|---|---|---|---|
| REQ-03 | UTF-8 strict、BOM1つ/途中/二重、raw LF/CRLF/CR、通常/不在/dir/permission/decode、symlink | unit / 既存sources試験を拡張 | `python3 -m pytest -q tests/test_sources.py` | 既存取得のみ。除外ケースWave 0 |
| REQ-03 | Unicode空白、コメント、空集合、非分割、casefold、NFC/NFD不一致 | unit / 既存tokenizer試験を拡張 | `python3 -m pytest -q tests/test_tokenizer.py` | 既存抽出のみ。除外ケースWave 0 |
| REQ-03 | 一引数互換、集合非破壊、入力iterator一度消費、完全一致、再正規化なし、top前除外 | unit / 既存aggregator試験を拡張 | `python3 -m pytest -q tests/test_aggregator.py tests/test_sources_boundary.py` | 既存計数のみ。集合ケースWave 0 |
| REQ-03 | 両形式・全除外・省略・重複・空/不足・特殊名・両方不存在/同一パス・top優先 | real CLI + spies / 既存CLI試験拡張 | `python3 -m pytest -q tests/test_cli.py` | 新option未実装。Wave 0 |
| REQ-03 | FIFO/deviceのopen/read禁止、symlink、差替え競合、descriptor解放 | bounded subprocess + unit spy / sources・CLI試験拡張 | `python3 -m pytest -q tests/test_sources.py tests/test_cli.py` | Wave 0。OS条件付きは理由と証拠範囲を明記 |
| REQ-04 | help全説明、stdout/stderr/終了、missing+help成功とFILE不足優先、両取得未実行 | real CLI + monkeypatch / 既存CLI試験拡張 | `python3 -m pytest -q tests/test_cli.py -k help` | version helpは既存、excludeの案内とI/O禁止はWave 0 |
| REQ-05 | README再現例を隔離fixtureで実行＋全文の規則対照 | real CLI + 文書現物確認 / 既存CLI試験拡張 | `python3 -m pytest -q tests/test_cli.py -k readme` | 既存はREADMEを入力として読める確認のみ。説明受入ではない |
| SM-102 | 既存FR-1〜FR-4、version/help、葉独立性/非破壊 | regression | 上記Full | 調査時の既存ベースラインのみ合格 |

既存試験の定義と値の根拠：sourcesの `InputError` と原因確認、tokenizerのUnicode/注入、aggregatorの一引数とCounter非破壊、CLIの `timeout=10`、README試験 `test_readme_runs_as_json_from_repository_without_installation`。[VERIFIED: tests/test_sources.py:7-61] [VERIFIED: tests/test_tokenizer.py:6-60] [VERIFIED: tests/test_aggregator.py:7-42] [VERIFIED: tests/test_cli.py:15-26,511-515]

### 詳細ケース割当と合格基準

- 取得: 無BOM/単BOM/二重BOM/途中BOM、LF/CRLFと行内CR/U+2028/U+0085を区別する。通常symlink成功、broken symlink失敗、FIFO・deviceの既知対象はopen spy未呼出しを確認。実権限拒否とPermissionError注入の両方を採る。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:9-38,105-136]
- 純粋段: 大文字/`Straße`/重複、`p.*`/部分一致禁止、NFC入力/NFD除外、`don't`等の非分割、空/コメントのみを確認。excluded/Counter/listの前後比較と連続呼出しの独立性を確認。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:18-57] [VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:69-75]
- CLI: `--exclude missing.txt --exclude valid.txt` は前pathのstatもopenもゼロ、`--exclude=` / `--exclude ""` は取得ゼロ、`--top 0` は除外不存在に優先。除外失敗 `2` と入力失敗 `1` を同一pathでも区別する。help不足は `2`、help到達は `0`。成功/失敗とも入力と除外ファイル不変を確認する。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:79-152] [VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:91]
- README: `apple apple pear`、`APPLE`、`--exclude`＋`--top`、`pear`が1件の実例を隔離環境で実行。説明チェックリストはD-10/D-11と仕様の全項目を一対一で照合し、helpとの矛盾も目視する。自動の文字列存在検査だけで文意の正しさを代替しない。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:154-162]

### Sampling Rate / Wave 0 Gaps

各taskでは対象unit＋関連CLI、各waveではQuick、phase gateではFullとhelp/README現物照合。これは推奨検証配置であり、現時点の新機能合格宣言ではない。

- [ ] 既存sources/tokenizer/aggregator/CLI試験へ上記の除外ケースを追加する。研究工程では追加しない。
- [ ] 通常ファイル・symlink・FIFO・device・permission/decode・競合fixtureを後続で用意する。FIFO/競合のchildにtimeoutとfinally cleanupを付ける（既存CLI試験に同パターンあり）。[VERIFIED: tests/test_cli.py:120-136]
- [ ] help/引数エラー/重複前pathに対するI/O禁止spyを追加する。
- [ ] README現物チェックリストと再現例実行の証跡を別に残す。現物は `# argonauts-uat public` / `Argonauts v1.10 acceptance test repository.` だけであり、使い方の追記が必要。[VERIFIED: README.md:1-3]
- Framework install gapはなし（本環境で既存全試験を実行済み）。新テストの件数・実行時間・合否は後続工程で測定する。[VERIFIED: 本調査 pytest実行]

## Security Domain

### 境界とASVSの扱い

設定値 `"security_asvs_level": 1` を尊重するが、ASVSはweb application/service向けであり本件ローカルCLIを「ASVS認証済み」とは扱わない。公式安定版表示は `ASVS 5.0.0`、`Published 30 May 2025`。ASVS 4のV2認証/V5入力検証等の番号を5の名称へ混在させない。[VERIFIED: .planning/config.json:50-52] [CITED: https://asvs.owasp.org/]

以下のコントロール番号・Levelは公式v5.0.0 CSV本文で確認し、適用判断はこのphaseのローカルファイル処理への限定マッピングとする。[CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv]

| ASVS 5.0.0 category / control | 適用 | 標準制御・検証 |
|---|---|---|
| V2 Validation and Business Logic / V2.1.1, V2.2.1（L1） | 適用する考え方 | README/helpに入力規則を明記。CLIのtop/空FILE検証、sourcesの通常性/strict復号、tokenizerの仕様どおりの行解釈を層別に試験する。自由な行内容は仕様上有効なので単語形の追加拒否はしない。 |
| V2.3.1（L1） | 順序検証へ準用 | 引数→除外→入力→集計→出力を飛ばさず、失敗後に下流へ進まない。 |
| V5 File Handling | 一部関連、upload/downloadは非該当 | 通常ファイルのみを読む。V5.2.1のサイズDoS観点は残留リスクとして記録するが、性能上限/サイズ制限を本件で創作しない。拡張子制限やsymlink一律拒否も追加しない。 |
| V16 Security Logging and Error Handling / V16.5.1–V16.5.3（L2） | 防御指針として準用 | stack traceを出さず、除外役割・指定path・原因の必要情報だけstderrへ、stdoutなしでfail-closed。L1必須controlだとは記載しない。 |
| V6 Authentication / V7 Session Management / V8 Authorization | アプリ機構として非該当 | 認証・session・serverを追加しない。実行者のOS権限の読取拒否は尊重する。 |
| 暗号・秘密管理 | 新規機構非該当 | 鍵・暗号・永続秘密・ネットワークを追加しない。 |

上表のphase動作の拘束根拠は「DB、外部API、サーバー、認証、ホスティング、追加の設定保存は新設しない。」および `InputError` の役割別変換である。[VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:63,81,91]

### STRIDE（調査上の脅威整理・計画推奨）

| STRIDE | この境界での脅威 | 対策・試験 |
|---|---|---|
| Spoofing | 同一pathの入力/除外役割混同、通常性検査後の差替え | CLIで役割を付与。stat＋descriptor再検査、通常symlink許可と競合ケースを別試験にする。 |
| Tampering | shared set/Counterの破壊、入力/除外本文への書込 | read-only取得、frozenset、非破壊比較、連続呼出し独立性、ファイルbyte前後比較。 |
| Repudiation | 失敗原因や役割が見えず受入再現不能 | path・役割・原因・終了値・取得順を別assert。永続監査ログ要件は追加しない。 |
| Information Disclosure | traceback・ファイル本文を診断へ混入 | 既知取得失敗をInputErrorへ集約し、stderrの必須要素/traceback不在/空stdoutを検査。本文を独自にechoしない。 |
| Denial of Service | FIFO待機、device無限読取、大きな通常ファイル | 既知特殊対象はopen前拒否、競合再検査、bounded child。大きな通常ファイルの全件メモリ使用は残留リスク（サイズ上限/streaming追加は対象外）。 |
| Elevation of Privilege | パスをshellコマンド化、実行者権限を越える読取 | OSの読取APIのみを用いshell実行しない。権限失敗を正常化。OS権限変更や権限昇格を実装しない。 |

脅威表は新しい製品要件ではなく、既存契約「非通常ファイルは開いて待機・読み取りをせず拒否」「トレースバックは出さない」「入力・除外ファイルは読取り専用」の検証配置である。[VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:105-136] [VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:91]

## Assumptions Log

| # | 未検証の仮定 | 影響 / 処置 |
|---|---|---|
| A1 | [ASSUMED] 任意の攻撃者制御device/ネットワークFSを含む全OSで、stat＋非待機open＋fstatだけであらゆるopen副作用/待機を排除できる | **採用しない仮定。** 本調査はその保証をしていない。既知特殊対象のopen禁止とread禁止/競合のbounded試験を分け、対応環境の新規保証へ拡張しない。 |

それ以外の実装配置・試験配置は「推奨」と明示した裁量内の提案であり、承認済み製品要件へ昇格させない。Python/OS対応、native Windows実測、サイズ上限は未宣言のまま保持する。[VERIFIED: .planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-CONTEXT.md:38-41,68-71]

## Open Questions — Resolution Record

1. **RESOLVED — Phase 4の人間確認待ちの引継ぎ方針（既存ゲート）:** 解決対象は引継ぎ方針だけであり、人間判断そのものの受容ではない。状態の原文 `verification human_needed; four human flags unresolved` を保持し、実装開始承認の原記録がなければ停止して親へ返す。Phase 5実装へ自動遷移せず、既存STATE/UATを書き換えない。REQ-03/04/05のedge3件はunresolved/unclassified、descriptor-less prohibition2件はflagged-unverified、実装承認はpendingのまま引き継ぐ。追加の必須人間選択はない。[VERIFIED: .planning/STATE.md:3-6,61-64] [VERIFIED: _bmad-output/initiative-r-f410a419/architecture-r-f410a419/architecture-r-f410a419.md:129-131] [計画根拠: 05-01-PLAN.md「実行境界・予算」、05-04-PLAN.md「依存・予算・flag」および05-04-02]
2. **RESOLVED — 競合対策の限界の扱い:** D-07/D-14の通常性・取得契約を維持し、補助API/fixtureは既存裁量内で決める。既知FIFO/deviceのopen前拒否と、差替え後のread防止・bounded child・descriptor解放を別証拠にする。A1の全OS/任意device/ネットワークFSに関する保証仮定は採用せず、D-16に従い対応環境保証を新設しない。これは検証範囲と保証限界の処置の確定であり、競合対策の実装・実証完了や全プラットフォーム保証の証明ではない。将来その保証が要求される場合は要求判断へ戻す。[VERIFIED: .planning/phases/05-r-f410a419-wordfreq-exclude-file-file-1-1-file/05-CONTEXT.md:25,35-41] [研究根拠: 本書「通常ファイル検査・競合対策」「Assumptions Log」A1] [計画根拠: 05-03-PLAN.md「依存・裁量・見積」および05-03-01]

本節の研究上の未解決論点は0件。後続の実装・試験・人間受容は未実施であり、上記RESOLVEDと分離する。

## Sources / Metadata

### 内部一次資料（本セッションで本文を読んだもの）

- CONTEXTのD-01〜D-16、裁量、deferred（冒頭原文）。要求・STATE・ROADMAP・configを読み、Phase 5とPhase 4の状態を分離した。[VERIFIED: .planning/REQUIREMENTS.md:8-20] [VERIFIED: .planning/STATE.md:3-6,61-64] [VERIFIED: .planning/ROADMAP.md:43-48]
- 集約PRD全文を読んだ後、canonical PRD/spec/feature architectureと親PRD/architecture本文を個別に読んだ。PRDの初期handoffより、確定仕様と `AD-101`〜`AD-106` を具体的契約として使用した。[VERIFIED: .planning/argonauts/r-f410a419-prd.md:1-414] [VERIFIED: _bmad-output/initiative-r-f410a419/prd/prd-r-f410a419.md:93-111] [VERIFIED: openspec/changes/r-f410a419/specs/word-exclusion/spec.md:1-162] [VERIFIED: _bmad-output/product/architecture-product/architecture-product.md:40-87] [VERIFIED: _bmad-output/product/prd/prd-product.md:58-97]
- 実コードの取得/抽出/計数/整形/CLI、pyproject、README、既存sources/boundary/tokenizer/aggregator/formatters/CLI試験本文。値の出典は各節に行範囲つきで示した。

### 外部一次資料・取得経路

- Python 3.14公式 `open`、`os.open`/`os.fstat`、`str.splitlines`/`str.strip`、`argparse` をweb_extractで取得し、省略された本文はcacheの該当箇所をread_fileで追加読解。open/osは公式web_search結果とも照合した。[CITED: https://docs.python.org/3.14/builtins/functions.html#open] [CITED: https://docs.python.org/3.14/library/os.html] [CITED: https://docs.python.org/3.14/builtins/stdtypes.html#str.splitlines] [CITED: https://docs.python.org/3.14/library/argparse.html]
- OWASP公式overviewとversion固定CSVでASVSカテゴリ/Levelを確認。推測した章URLは404だったため根拠にせず、公式overviewのCSVリンクへ切替え、curlで取得した本文をread_fileで読んだ。[CITED: https://asvs.owasp.org/] [CITED: https://raw.githubusercontent.com/OWASP/ASVS/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv]

### Seam / Confidence

`query research-plan --input` を実行。open/os/stdtypes/argparseには `provider: jina` が返ったが、実際のJina toolもctx7 CLIも利用できなかったため、公式URLのweb_extract、およびopen/osの公式web_searchへfallbackした。ASVSは `cache.hit: true, stale: false` のdigestを `research-store get` で読んだ上で公式本文を確認した。取得成功を装ったprovider表記は使わない。[VERIFIED: 本調査 research-plan / research-store / tool取得結果]

confidence seam実値は `webfetch → LOW`、`code --verified → LOW`、`websearch --verified → MEDIUM`。unknown providerのLOWを隠さず、全体は**MEDIUM**とする。内部本文の直接確認にはユーザー指定の `[VERIFIED: path:lines]` を用いるが、provider tierをHIGHへ偽装しない。stdlibの直接extract2件はLOW、search+公式照合2件はMEDIUMとして実provider名でdigestをcacheへ保存した。[VERIFIED: 本調査 classify-confidence / research-store put出力]

cache保存先は `node_path_1.default.join(cwd, '.planning', 'research', '.cache')`（`source=web`）。別profileのskill/記憶は変更していない。[VERIFIED: /home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib/research-store.cjs:62-70]

| Area | Confidence | 根拠と限界 |
|---|---|---|
| Standard Stack | MEDIUM | 現物定義/稼働版/全既存試験、公式stdlib本文。対応環境保証はしない。 |
| Architecture | MEDIUM | 確定設計と実コードを直接照合。新APIの実装は未着手。 |
| Pitfalls / security | MEDIUM | 改行・argparse・権限の実probe＋公式資料。native他OS/任意device競合保証なし。 |

**Research date:** 2026-12-02（実測JST）。**再確認条件:** source/spec変更時、または実装着手時に環境と既存ベースラインを再実行する。外部cacheはseamのTTLに従う。graphifyは `disabled: true` だったためグラフ根拠を付与していない。[VERIFIED: 本調査 date / graphify status / research-store出力]

**Completion boundary:** この成果物は研究のみ。コード・試験・READMEは未変更、除外機能の実装・受入合格・公開・親タスク完了は主張しない。
