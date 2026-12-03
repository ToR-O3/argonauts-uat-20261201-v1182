---
phase: 09-r-a42f35be-wordfreq-text-json
plan: "01"
subsystem: cli
tags: [python, argparse, percentage, tdd]
requires:
  - phase: 07-r-feca686a-wordfreq-min-count-n-n-n-1-n-1-top
    provides: 現物min-count経路（human_neededの受容状態は変更しない）
provides:
  - 選択済みpairsへ全Counter分母を条件付き伝達する割合CLI
  - text/jsonで共有する整数half-upとkeyword-only total API
  - 編集前bytes oracleと境界・段順・除外合成の回帰試験
affects: [09-02, 09-03]
actuals:
  tokens: 6110
  diff_chars: 24437
  tasks: 2
  commits: 3
plan_head_before: 6c2c3c501b7d5d58d60435094536d8c6991012d4
plan_head_after: efa3630ca91167fbf543cabc40619e5bbcf433d2
tech-stack:
  added: []
  patterns: [conditional-total-keyword, exact-integer-half-up]
key-files:
  created: []
  modified: [wordfreq/__main__.py, wordfreq/formatters.py, tests/test_cli.py, tests/test_formatters.py]
key-decisions:
  - 変更前oracleは本番編集より先に採取し、初回GREENをcharacterizationとして分離する。
  - task2はtracerで既に成立しておりtest-onlyとし、偽REDや不要な本番変更を作らない。
patterns-established:
  - 全Counterのvalues合計はfilter/top前、total keywordは有効時だけ。
requirements-completed: [REQ-12, REQ-13, REQ-14, REQ-15]
coverage:
  - id: D1
    description: 全Counter分母のtext/json割合CLIと既定text
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_tracer_outputs", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_denominator", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_pipeline_wiring", status: pass}
    human_judgment: false
  - id: D2
    description: 共有half-up・数値型・空結果・非破壊API
    verification:
      - {kind: unit, ref: "tests/test_formatters.py#test_percent_formatter_contract", status: pass}
      - {kind: unit, ref: "tests/test_formatters.py#test_percent_rounding_helper", status: pass}
      - {kind: unit, ref: "tests/test_formatters.py#test_percent_empty_without_helper", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_rounding_cli", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_empty_cli", status: pass}
    human_judgment: false
  - id: D3
    description: 編集前oracleとのbytes/失敗互換と短語・FILE除外合成
    verification:
      - {kind: integration, ref: "tests/test_cli.py#test_percent_omitted_bytes", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_omitted_failures", status: pass}
      - {kind: integration, ref: "tests/test_cli.py#test_percent_composition", status: pass}
    human_judgment: false
duration: 8min08s
completed: "2026-12-03"
status: complete
---

# Phase 09 Plan 01: 全Counter分母と共有half-upの割合出力 Summary

**`--percent`によるtext中央列／JSON数値percentageを接続し、未指定時の編集前bytesを保持した。**

## Performance

- Started: 2026-12-03T20:58:50Z
- Completed: 2026-12-03T21:06:58Z（最終task検証時点）
- Tasks: 2/2。製品・試験の変更は指定4ファイルのみ。
- Actual tokens: 実現diffの24,437文字÷4を切上げ6,110。harness token数ではない。
- Commits: ledgerの元HEADからSUMMARY作成前HEADまで`git rev-list --count`実測3。SUMMARY自身のcommitはこの測定に含めない。

## Start Gate / Preserved Acceptance

`.argonauts-line/framework-answers.json`のI1原回答を直接照合した。

- question: 「Phase07のhuman_neededを維持したままPhase09の実装着手を明示許可しますか。それともPhase07の受容/記録整合まで実装を停止しますか。」
- options: [未受容を残して明示着手許可, 受容/記録整合まで停止]
- choice: `1`、answer/source_answer: `未受容を残して明示着手許可`
- notes: 「前のフェーズの人が確かめる項目は、その PR のマージの時に依頼者が見た。この依頼を止める理由にしない。」

これはPhase09開始許可のみ。07-VERIFICATIONの`human_needed`、STATE/ROADMAPのstale記述差分、旧UAT、A1/OQ-4を変更しない。E-09-02/03はunclassified/unresolved、verification/resolution/reason=nullを保持。P-09-01はdescriptor-less unresolved / unverified / flagged、未受容。frontmatterのrequirements-completed配列はPLANからの必須転記であり、要件の受容や全phase受容の宣言ではない。REQUIREMENTSのPendingを変更していない。

## Accomplishments

- 一度だけ計数したCounterの全valuesをmin-count/top前に合計し、有効時のみformatterへ`total`を渡す。未指定は一引数呼出しを維持する。
- 共通`_percentage_hundredths`が整数half-upを確定。textは商/余りで2桁、JSONは確定q/100の数値。両formatterは順序・元pairsを保持し、空pairsではhelper未呼出し。
- 実CLI両形式で3.13/1.01/0.01/0.00/33.33/100、Unicode/casefold、分母不変、短語/FILE合成、ゼロ分母と正分母の空表示を確認。

## Task Commits

1. Task 09-01-01 RED/legacy oracle: `3983f05a0b62ad003b6caf0af51caf833c8e831f` — test(09-01): capture legacy bytes and failing percentage tracer
2. Task 09-01-01 GREEN: `334fc90851f8a20a9c9dd5d172f7da30d54b1bd9` — feat(09-01): connect optional percentages with exact shared rounding
3. Task 09-01-02 test-only: `efa3630ca91167fbf543cabc40619e5bbcf433d2` — test(09-01): cover percentage boundaries and pipeline composition

## Files Created/Modified

- `wordfreq/__main__.py`: percentだけの省略候補を除く局所parser、値なしflag、条件付きtotal伝達。
- `wordfreq/formatters.py`: keyword-only APIと共有整数演算、中央列・percentage追加。
- `tests/test_cli.py`: 編集前16成功＋18失敗oracle、3 tracer、分母24、配線4、合成32、丸め12、空10。
- `tests/test_formatters.py`: 契約14、helper11、空4。旧4試験を維持。
- このSUMMARY。ignored `.gsd/tdd-evidence/09-01/`には採取・REDの実測記録がある（製品／試験モジュールの新設なし）。

## Oracle — Raw Before Production Edits

元HEAD `6c2c3c501b7d5d58d60435094536d8c6991012d4`、採取時点 `2026-12-03T21:00:11.884801+00:00`。Python `3.14.9 (main, Oct 21 2026, 17:48:02) [Clang 23.1.3 ]`、LANG=`C.UTF-8`、LC_ALL/LC_CTYPE未設定。既存`run_cli_bytes`をimportして同じ`sys.executable -m wordfreq`を使用。子processはscratch内の一時cwd、`PYTHONPATH`は明示ROOT。下表は全raw stdout bytes。全16件ともexit=0、stderr=`b''`。argsは各行`['input.txt','--format',fmt]`、top=1行だけ`['--top','1']`を追加。下表入力識別子は次の実入力bytesを指す。

```python
A = b'apple apple banana'
B = b'bb aa 12'
U = b'Stra\xc3\x9fe STRASSE \xe6\x97\xa5\xe6\x9c\xac\xe8\xaa\x9e'
E = b''
```

|input|fmt|top|raw stdout bytes|
|---|---|---|---|
|A|text|省略|`b'2\tapple\n1\tbanana\n'`|
|A|text|1|`b'2\tapple\n'`|
|A|json|省略|`b'[{"word": "apple", "count": 2}, {"word": "banana", "count": 1}]\n'`|
|A|json|1|`b'[{"word": "apple", "count": 2}]\n'`|
|B|text|省略|`b'1\t12\n1\taa\n1\tbb\n'`|
|B|text|1|`b'1\t12\n'`|
|B|json|省略|`b'[{"word": "12", "count": 1}, {"word": "aa", "count": 1}, {"word": "bb", "count": 1}]\n'`|
|B|json|1|`b'[{"word": "12", "count": 1}]\n'`|
|U|text|省略|`b'2\tstrasse\n1\t\xe6\x97\xa5\xe6\x9c\xac\xe8\xaa\x9e\n'`|
|U|text|1|`b'2\tstrasse\n'`|
|U|json|省略|`b'[{"word": "strasse", "count": 2}, {"word": "\\u65e5\\u672c\\u8a9e", "count": 1}]\n'`|
|U|json|1|`b'[{"word": "strasse", "count": 2}]\n'`|
|E|text|省略|`b''`|
|E|text|1|`b''`|
|E|json|省略|`b'[]\n'`|
|E|json|1|`b'[]\n'`|

失敗採取は同じ時点、同じcwd内相対filename `input.txt`、同locale。各行をfmt=text/jsonそれぞれで観測した計18件で、stdoutは全て`b''`。正常入力はA、不正UTF-8だけ`b'hello\xff'`。permission-realはchmod(0)後の実openがPermissionErrorになることを採取・試験双方で実測、finallyで元modeへ復元。skip=0。permission-injectedは対象`input.txt`のopenだけを拒否した別対照であり実権限証拠とは混同しない。

旧引数エラーで採取したusageのraw bytesは全条件で次の値だった。

```python
usage = b'usage: wordfreq [-h] [--top TOP] [--min-count N] [--format {text,json}]\n                [--exclude FILE] [--exclude-short]\n                filename\n'
```

|case（両fmt）|args（fmtは各実行値）|exit|raw stderr（code2は上記usage + このbytes）|
|---|---|---|---|
|missing|`['input.txt','--format',fmt]`|1|`b"input.txt: [Errno 2] No such file or directory: 'input.txt'\n"`|
|permission-real|`['input.txt','--format',fmt]`|1|`b"input.txt: [Errno 13] Permission denied: 'input.txt'\n"`|
|permission-injected|`['input.txt','--format',fmt]`|1|`b'input.txt: injected permission denied\n'`|
|utf8|`['input.txt','--format',fmt]`|1|`b"input.txt: 'utf-8' codec can't decode byte 0xff in position 5: invalid start byte\n"`|
|no-file|`['--format',fmt]`|2|`b'wordfreq: error: the following arguments are required: filename\n'`|
|extra-file|`['input.txt','--format',fmt,'extra.txt']`|2|`b'wordfreq: error: unrecognized arguments: extra.txt\n'`|
|top-text|`['input.txt','--format',fmt,'--top','abc']`|2|`b"wordfreq: error: argument --top: invalid int value: 'abc'\n"`|
|top-zero|`['input.txt','--format',fmt,'--top','0']`|2|`b'wordfreq: error: --top must be >= 1\n'`|
|format-xml|`['input.txt','--format','xml']`（text/json各枝で採取）|2|`b"wordfreq: error: argument --format: invalid choice: 'xml' (choose from 'text', 'json')\n"`|

全raw取得レコードは`.gsd/tdd-evidence/09-01/oracle.json`。このSUMMARYの表にも引数・入力・終了値・全stdout・全stderr（usage含む）を保持した。期待値はこの観測からリテラル固定し、変更後formatterでは生成していない。引数エラーの比較だけusage先頭から最初の`wordfreq: error:`直前を分離し、残りは無正規化比較。InputErrorは全stderr厳密比較。

## TDD Gate Compliance / Actual Test Runs

共通prefix `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest`、共通suffix `-q -p no:cacheprovider`。以下すべて実測。全GREEN runはexit0、skip/xfail=0。

|順序・対象|実出力|
|---|---|
|本番編集前 `tests/test_cli.py::test_percent_omitted_bytes tests/test_cli.py::test_percent_omitted_failures`|`34 passed in 1.85s`（characterization、REDではない）|
|RED `tests/test_cli.py::test_percent_tracer_outputs tests/test_formatters.py::test_percent_formatter_contract --junitxml=.gsd/tdd-evidence/09-01/red.xml`|exit1、`5 failed in 0.47s`|
|本番編集後 omitted両node|`34 passed in 1.74s`|
|GREEN tracer + formatter全file|`9 passed in 0.31s`|
|tracer commit後／拡張前 omitted両node再実行|`34 passed in 1.75s`|
|同時点 tracer再実行|`3 passed in 0.31s`|
|task2 formatter全file・初回|`33 passed in 0.04s`|
|task2 denominator/pipeline初回|`28 passed in 1.51s`|
|task2 composition初回|`32 passed in 1.68s`|
|task2 rounding_cli/empty_cli初回|`22 passed in 1.27s`|
|PLAN task2 automated原文selector（下記）|`127 passed, 780 deselected in 4.79s`|
|percent全群 `tests/test_formatters.py tests/test_cli.py -k percent`|`148 passed, 759 deselected in 5.79s`|
|task2 automated最終再実行|`127 passed, 780 deselected in 4.81s`|

Task2 selector原文:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_formatters.py tests/test_cli.py -k 'percent_formatter_contract or percent_rounding_helper or percent_empty_without_helper or percent_denominator or percent_pipeline_wiring or percent_composition or percent_rounding_cli or percent_empty_cli or percent_omitted_bytes' -q -p no:cacheprovider
```

REDの期待/実際と意味検査:

- targetFile=`tests/test_formatters.py`、targetTest=`test_percent_formatter_contract[text]`。
- expected=`keyword-only total API present`、actual=`assert 'total' in signature.parameters`で不在を検出。
- text/json両formatterは実行されたassertionで失敗。CLIの3targetも実行され、期待exit0に対しexit2、実診断`wordfreq: error: unrecognized arguments: --percent`を検出した。import/収集/fixture例外ではない。
- 実JUnit全文・未加工console・command・exitCode・target・expected/actual・semanticAssessmentを`.gsd/tdd-evidence/09-01/red.json`へ保存。
- `node "$GSD_TOOLS" check tdd-red-evidence .gsd/tdd-evidence/09-01/red.json --raw`の実結果: `passed=true, block=false, verdict=RED_EVIDENCE_OK, reason=target_test_failed, tests=5, pass=0, fail=5, format=junit, report_errors=[]`。
- 機械判定と上記の意味検査を両方終えてから本番編集した。RED test commit → GREEN feat commitの祖先順を確認済み。
- Task2は各群初回GREENのtest-only characterization。本番変更0、真正不一致0、偽RED0、refactor不要。
- 短周期checkは全件30秒以内。隔離focusedは別枠。

## Isolated Wave Regression

09-SOURCE-AUDITのmktemp/tar手順を使用し、HEAD archiveでなく現bytesの追跡fileを複製。元rootでは全CLI file／README再現試験を実行していない。

- ROOT: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/plugin-data/agent-plugin-argonauts-55aeafc7/line/r-a42f35be/work`
- COPY・実行cwd: `/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/cache/scratch/09-regression-HBkrr7`
- `PYTHONPATH`解除、`PYTHONDONTWRITEBYTECODE=1`、コピー内TMPDIR/pytest basetempを明示。
- 原文focused: `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest tests/test_aggregator.py tests/test_cli.py -q -p no:cacheprovider`
- 実結果: **906 passed in 48.32s、exit0、skip/xfail=0**。
- 元rootの対象パスについてbefore/afterのbinary diff＋untracked含むstatusが一致し`ROOT_UNCHANGED_PASS`。
- full/distributionは09-03専用のため未実行（このPLANで要求されていない）。新依存・package追加／導入なし。既存限定build承認を拡張していない。

## Decisions Made

確定D-01〜05/D-07、AD-101〜103をそのまま実装。新製品判断なし。private候補tupleの長さを固定せず先頭actionだけでpercentを除外する。新help説明の受入はこのPLANの対象外で、09-02へ残す。

## Deviations from Plan

製品・試験scope逸脱なし。

- 手順上の差分: commit ledgerは最初のRED commit直前に保存し忘れ、その直後に、oracleと開始時git出力で実測済みの元HEAD `6c2c3c501b7d5d58d60435094536d8c6991012d4`をgit-dir ledgerへ保存した。baseの推定や履歴書換えはせず、測定commits=3と祖先関係を照合した。
- STATE/ROADMAP/REQUIREMENTS更新は行わない。委譲の09-01限定・既存dirty保持・次PLANへ進めない契約とSOURCE-AUDITのread-only境界を優先し、親へ結果を返す。既存状態を受容に書き換えない。

## Issues Encountered

- 複合guard付きcommitコマンド1回はcommand parser guardに拒否された。個別のpwd/root/branch/protected判定を出力するコマンドへ分割して通常commitした。hooks無効化なし。
- 算術確認用`python3 -c`はguardに拒否された。製品実装・試験・oracleは許可済みfileとpytestで実行し、依存導入や設定変更はしていない。
- 完了前のverification-before-completion skill追加読込はexecute-phaseのscope guardに拒否。既に読込済み公式executorのself-checkとPLAN実コマンドで確認した。

## User Setup Required

None — 新しい外部サービス・設定なし。

## Next Phase Readiness

09-01の2taskだけを完了。09-02/09-03、phase検証、phase完了、push/PR/merge、board操作は実行していない。全phase／要求分類／禁止事項の受容を主張しない。既存dirtyはstageせず保持。

## Self-Check: PASSED

- 指定4fileのみがtask commit rangeで変更された。承認済みPLAN/context/仕様/設計は無変更。
- 3task関連commitは全て現在枝のHEAD祖先。evaluation-scope 09-01はstatus=resolved/source=plan-subjects、3commitを返した。
- 全named群は正の件数で収集、最終127件・percent集約148件・隔離focused906件GREEN。
- 新規stub/TODO/FIXME・新network/file-access境界・依存追加なし。git diff --check成功、製品・試験のworking-tree差分なし。
- SUMMARYはこのfileに保存し、この後metadata commitへ渡す。skip契約ならforce-addしない。
