# r-a42f35be

## _bmad-output/initiative-r-a42f35be/prd/prd-r-a42f35be.md

---
title: "wordfreq 割合表示の追加要求"
template: prd
version: 1.1.0
status: final
created: "2026-12-03"
updated: "2026-12-03"
---

# wordfreq 割合表示の追加要求

## Table of Contents

- [Document purpose — 目的と入力](#document-purpose)
- [Vision — 割合表示の価値](#vision)
- [Users and journeys — 利用者と用途](#users-and-journeys)
- [Glossary — 件数・割合・分母](#glossary)
- [Features and requirements — FR-101〜FR-105](#features-and-requirements)
- [Non-goals — 対象外](#non-goals)
- [MVP scope — 今回の範囲](#mvp-scope)
- [Success metrics — SM-101〜SM-102](#success-metrics)
- [Change boundary — 変更と維持](#change-boundary)
- [Developer experience — helpと試験](#developer-experience)
- [Assumptions — 未確認の仮定なし](#assumptions)
- [決定の記録](#決定の記録)
- [Open questions — 未決なし](#open-questions)

## Document purpose

依頼者と仕様・実装・品質担当に向けた、割合表示追加のfeatureレベルPRD。入力は `.argonauts-line/inputs.json` が示す依頼文 `.argonauts-line/request.md` と製品要求 `_bmad-output/product/prd/prd-product.md`。`.argonauts-line/learnings.json` は空。今回の更新では `.argonauts-line/answers.json` の個別回答を反映した。

親の FR-1〜FR-4 を継承し、新規要求だけを定義する。RULE-1・RULE-2に従い推測を承認扱いせず、RULE-3のコード照合・受入条件の具体化は後続の要求整理・仕様担当へ引き継ぐ。

## Vision

wordfreqの各単語の件数に割合を併記し、比率を結果から確認できるようにする。割合表示は選択制とし、指定しない時の出力は変えない。textとjsonの両方を対象とする。依頼者の個別回答により、分母は数えた全単語の数、小数点以下は2桁とする。

## Users and journeys

対象は親文書で確定した受入試験の実施者。個人の体験談は創作しない。実施者はhelpで選択肢を確認し（FR-105）、ファイルを指定して割合付きの結果を得る（FR-101〜FR-103）。割合未指定なら従来の結果を得る（FR-104）。

## Glossary

| 用語 | 意味 |
|---|---|
| 件数 | 既存の集計方法で求める単語ごとの出現回数。 |
| 表示対象 | 既存の上位結果選択を経て出力に含まれる単語。 |
| 割合 | 単語の件数を、数えた全単語の数に対して表した値。小数点以下は2桁とする（OQ-101・OQ-102の回答）。 |
| 数えた全単語の数 | 表示対象の選択前に集計した全単語の出現回数の合計。単語の種類数ではない。 |
| 表示した単語の回数の合計 | 表示対象となった単語だけの出現回数の合計。今回の分母には採用しない。 |
| text / json | 既存のテキスト出力形式 / JSON出力形式。 |

## Features and requirements

各要求は依頼文の選択制、両形式、互換性、helpに対応する。

| ID | 要求 | 確認できる結果 |
|---|---|---|
| FR-101 | 受入試験の実施者は、コマンドラインで割合表示の有効化を選択できる。 | 選択肢を指定した実行で割合表示が有効になる。 |
| FR-102 | 受入試験の実施者は、割合表示を有効にしたtextの結果で、各表示対象の件数に加えて割合を確認できる。 | 表示対象の各単語に、数えた全単語の数を分母とし小数点以下2桁とした割合が併記される。 |
| FR-103 | 受入試験の実施者は、割合表示を有効にしたjsonの結果で、各表示対象の件数に加えて割合を取得できる。 | 表示対象の各単語に、数えた全単語の数を分母とし小数点以下2桁とした割合が含まれる。 |
| FR-104 | 受入試験の実施者は、割合表示を指定せずに従来と同じ出力を得られる。 | 同じ入力と既存の指定に対するtext・jsonの出力が変更前と一致する。 |
| FR-105 | 受入試験の実施者は、`--help`で割合表示の選択肢の説明を確認できる。 | helpに割合表示を有効にする選択肢の説明が載る。 |

## Non-goals

割合以外の統計、新形式、GUI、外部連携は対象外。分母や桁数を実行時に選ぶ機能も依頼されていないため追加しない。

選択肢名や出力契約、端の場合の動作は仕様工程で具体化する。Developer experienceにレビューの引継ぎ事項を残し、詳細化・検証前に実装完了とは扱わない。レビュー中のコード例は実装案であり、承認済み要求ではない。

## MVP scope

FR-101〜FR-105と追加試験を対象とし、片方の形式を後回しにはしない。時期・配布方法は約束しない。分母と小数桁数は回答済みであり、後続仕様ではこの決定を用いて出力契約と試験の期待値を具体化する。

## Success metrics

| ID | 成功判定 | 対応要求 |
|---|---|---|
| SM-101 | 回答を反映した追加試験で、有効化、text・json各単語の割合、helpの説明を確認できる。 | FR-101、FR-102、FR-103、FR-105 |
| SM-102 | SM-101の対抗指標として、割合未指定時のtext・jsonが変更前と一致する回帰試験に合格する。 | FR-104 |

現状は追加依頼段階で、本書では動作試験の合格を主張しない。後続の実装・品質工程で両指標を検証する。文書検査の合格は機能の合格・受入とは別。

## Change boundary

既存の抽出・正規化・集計・表示対象の選択は変えず、割合指定時の出力、help、試験だけを追加する。親の要求番号は再定義しない。このカードの変更は `_bmad-output/initiative-r-a42f35be/prd` 配下の文書・記録のみで、コード・試験・製品PRDは変えない。

## Developer experience

helpを利用入口とし、READMEや開発環境の変更は追加しない。`.argonauts-line/review.json` の8件は下表へ引き継ぐ。要求整理・仕様担当が回答済みの全単語基準・小数2桁を前提に既存コードと照合して詳細を決め、試験担当が期待値を具体化する。下表は確認事項であり、案の採択や追加の依頼者判断を意味しない。

| 対応要求 | 仕様工程で決め、試験で確認する事項 |
|---|---|
| FR-102、FR-103 | 空ファイル・語のない入力で分母が0になる場合の空結果と、0除算を避ける扱い。レビューのtext空出力・json空配列案も既存動作との照合対象とする。 |
| FR-102、FR-103 | 小数2桁にする丸め方式と境界値。四捨五入・偶数丸め・切捨てを混同しない。 |
| FR-102、FR-103 | 丸め後の合計が100%にならない場合の扱い。合計一致を保証しない案を検討し、期待値にも採用した方針を適用する。 |
| FR-103 | jsonのキー名・型・単位（0〜1か0〜100か）と、小数2桁の値を表現する方法。textとの関係と数値精度を定義する。 |
| FR-102 | textの列順・区切り・%記号の有無。語を最後の列に保つ案と既存の読取処理への影響を確認する。 |
| FR-102、FR-103 | その他の桁数を選んだ場合の妥当性・上限の検討は、2桁の回答により今回不要。依頼にない実行時の桁数指定機能は追加しない。 |
| FR-102、FR-103 | 正の件数でも丸め後に0となる場合、0表示か閾値未満表記かを定義し、選んだ表記を試験する。 |

## Assumptions

未確認の仮定はない。OQ-101・OQ-102は `.argonauts-line/answers.json` の個別回答で確定した。以前の推奨理由は採択の根拠とせず、表示対象の合計を分母とする案とその他の桁数は採用しない。

## 決定の記録

| 未決の番号 | 問い | 選んだ選択肢 | 補足 | 日付 |
|---|---|---|---|---|
| OQ-101 | 割合を何に対する割合とするか。 | 1) 数えた全単語の数 |  | 2026-12-03 |
| OQ-102 | 割合の小数点以下を何桁まで出すか。 | 3) 2桁 |  | 2026-12-03 |

## Open questions

| ID | 問い | 選択肢 | 推奨 | 止まる物 |
|---|---|---|---|---|

## openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md

# Spec Delta

## Purpose

wordfreqの受入試験実施者が、既存の語と件数に加えて全単語に対する百分率を選択して確認できるようにする。textとjsonで同じ計算規則を適用し、指定しない利用者の既存出力を維持する。

## ADDED Requirements

### Requirement: 割合表示の明示的な有効化

CLIは値を取らない `--percent` フラグを提供し、指定時のみ割合表示を有効にしなければならない（MUST）。既定は無効とし、既存のfilename、`--top`、`--format`と併用できなければならない（MUST）。

出典：r-a42f35be/FR-101

#### Scenario: 両形式で有効化する
- **WHEN** 有効なファイルを指定し、`--percent`と`--format text`または`--format json`で実行する
- **THEN** 選んだ形式で件数に割合が付加され、終了コード0となりstderrは空となる

#### Scenario: 既定の形式で有効化する
- **WHEN** 有効なファイルと`--percent`を指定し、`--format`を省略する
- **THEN** 割合付きtext形式で出力する

#### Scenario: 既存の引数検証を維持する
- **WHEN** `--percent`を付けた実行で、filename欠落、余分な位置引数、非整数または1未満の`--top`、未対応の`--format`のいずれかを指定する
- **THEN** 既存と同じく引数エラーとして終了コード2、stdout空、stderrに診断を出す

#### Scenario: 値付きの割合フラグを拒否する
- **WHEN** 有効なfilenameに`--percent=1`または`--percent=value`を付けて実行する
- **THEN** 値を取らないフラグへの不正な指定として終了コード2、stdout空、stderrに引数の診断を出さなければならない（MUST）

#### Scenario: 新しいフラグの短縮形を拒否する
- **WHEN** 有効なfilenameに`--percent`の代わりに`--p`、`--per`など`--percent`の真の接頭辞である長いオプションを指定する
- **THEN** 割合表示を有効にせず、未認識の引数として終了コード2、stdout空、stderrに診断を出さなければならない（MUST）
- **AND** 既存の`--top`と`--format`の短縮形の受理は変更しない

#### Scenario: 割合付きでも入力失敗を維持する
- **WHEN** 不存在・読み取り不可・不正UTF-8の入力を`--percent`付きでtext/json各形式で実行する
- **THEN** 終了コード1、stdout空とし、stderrには同じ入力の割合未指定時と同じInputErrorの診断を出さなければならない（MUST）
- **AND** 割合の部分出力やトレースバックを出さない

### Requirement: 全単語基準の百分率と丸め

システムは上位選択前の全語の出現回数の合計を分母Nとし、各表示語の件数cから100×c/Nを算出しなければならない（MUST）。数学的な値を小数第3位で四捨五入（非負値のhalf-up）して小数2桁にし、各語を独立に丸めなければならない（MUST）。合計100への補正や閾値未満の特別表記をしてはならない（MUST NOT）。

出典：r-a42f35be/FR-102、r-a42f35be/FR-103

#### Scenario: 上位選択で分母を縮めない
- **WHEN** 複数の語を含む同じ入力に対し、`--percent --top 1`と全種類を表示する指定で実行する
- **THEN** 同じ語の割合は両実行で一致し、非表示語の件数も分母に含む
- **AND** 分母は語の種類数ではなく、既存の抽出とcasefoldによる集計後の全出現回数の合計である

#### Scenario: 丸めのちょうど半分
- **WHEN** 全出現回数32の入力で件数1の語を割合付きで表示する
- **THEN** その語のtextの割合は`3.13%`、jsonのpercentageの数値は`3.13`となり、偶数丸めや切捨てを適用しない

#### Scenario: 二進浮動小数点で誤差が生じる半分の境界
- **WHEN** 全出現回数20000の入力で、件数201の語と件数1の語を割合付きで表示する
- **THEN** 数学的な百分率`1.005`と`0.005`をhalf-upで丸め、textは`1.01%`と`0.01%`、jsonの数値は`1.01`と`0.01`としなければならない（MUST）
- **AND** 中間表現の誤差を理由に`1.00`や`0.00`へ丸めない

#### Scenario: 丸め後の合計を補正しない
- **WHEN** 複数の語を割合付きで表示し、独立に丸めた百分率の合計が100と一致しない
- **THEN** 合計を合わせるためにいずれの語の値も増減しない

#### Scenario: 微小な正の割合
- **WHEN** 正の件数の語について百分率が四捨五入後に0となる
- **THEN** textは`0.00%`、jsonは数値0を出力し、`<0.01%`等の文字列に置き換えない

### Requirement: 割合付きtextの出力契約

有効時のtextは各行を `件数\t百分率%\t語\n` とし、百分率をASCII小数点と固定小数2桁で出力しなければならない（MUST）。見出し・合計行は追加せず、件数と語、選択対象、件数降順・同数時の語昇順を維持しなければならない（MUST）。

出典：r-a42f35be/FR-102

#### Scenario: 列順と改行
- **WHEN** 全出現回数32の入力で件数1の語`rare`を割合付きtextに含める
- **THEN** その行の文字列は正確に`1\t3.13%\trare\n`となり、語は最後の列に残る

#### Scenario: 選択と順序を維持する
- **WHEN** 同じ入力と`--top`で割合あり・なしのtextを比較する
- **THEN** 出力する語・件数・行順は一致し、割合ありの場合だけ中央列が追加される

### Requirement: 割合付きjsonの出力契約

有効時のjsonは既存のword（文字列）とcount（整数）を保ち、キーをword、count、percentageの順に出力しなければならない（MUST）。percentageは0〜100を単位とする百分率のJSON数値とし、小数2桁へ丸めた値を表すが末尾ゼロの字句的保持は要求しない。配列の対象・順序、ASCIIエスケープ、末尾LFを維持しなければならない（MUST）。

出典：r-a42f35be/FR-103

#### Scenario: 数値と単位
- **WHEN** 全出現回数32の入力で件数1の語`rare`を割合付きjsonに含める
- **THEN** 対応オブジェクトはwordが`rare`、countが整数1、percentageが数値`3.13`となる
- **AND** percentageは文字列でも0〜1の比率でもなく、percentという別キーを追加しない
- **AND** オブジェクトのキーの出現順はword、count、percentageとする

#### Scenario: 整数となる百分率の数値比較
- **WHEN** 1種類だけの入力、または丸め後の百分率が0となる語を含む入力を割合付きjsonで出力する
- **THEN** 対象のpercentageをJSONとして解析し、それぞれ数値100、数値0と等しいことを確認する
- **AND** `100`と`100.0`、`0`と`0.0`はそれぞれ同じ合格結果とし、percentageの数値トークンのバイト比較は要求しない

#### Scenario: 対象と順序を維持する
- **WHEN** 同じ入力と`--top`で割合あり・なしのjsonを比較する
- **THEN** 配列長、word/count、配列順序は一致し、割合ありの場合だけ各オブジェクトにpercentageが追加される

### Requirement: 語のない入力での空結果

割合有効時に語が0件なら、システムは除算せず、textは0バイト、jsonは`[]\n`を出し、終了コード0、stderr空としなければならない（MUST）。ダミーの語、合計行、NaN、Infinityを出してはならない（MUST NOT）。

出典：r-a42f35be/FR-102、r-a42f35be/FR-103

#### Scenario: 空または語のないファイル
- **WHEN** 空ファイル、または空白と句読点だけのファイルを`--percent`付きでtext/json各形式で実行する
- **THEN** 各形式で上記の空結果となり、0除算エラーを起こさない

### Requirement: 割合未指定時の既存互換性

`--percent`を省略した場合、システムは同じ入力と既存引数に対する変更前のstdoutをバイト単位で維持しなければならない（MUST）。textの件数・語の2列、jsonのword/countのみの配列、空結果、改行・空白・エスケープ、既定値、選択順序を変えてはならない（MUST NOT）。既存の入力失敗・引数エラーの扱いも維持する。

出典：r-a42f35be/FR-104

#### Scenario: 未指定の回帰比較
- **WHEN** 同じ非空入力・同数件数の入力・Unicode入力・空入力について、変更前と変更後を`--percent`なしで、text/json各形式、既定topと明示topで実行する
- **THEN** stdoutのバイト列、stderr、終了コードが変更前と一致し、割合列やpercentageキーは追加されない

#### Scenario: 既存の失敗の回帰比較
- **WHEN** `--percent`なしで不存在・読み取り不可・不正UTF-8の入力、または不正な既存引数を変更前と変更後で実行する
- **THEN** stdout、終了コード、stderrの原因を示す診断本文は変更前と一致する
- **AND** 引数エラーのstderrにあるusage部分だけは`--percent`の案内追加による差分を許容する

### Requirement: helpによる選択肢の案内

`--help`は `--percent` が割合表示を有効にする選択肢であることを説明し、全単語の出現回数を分母とする百分率・小数2桁・text/json対応を案内しなければならない（MUST）。

出典：r-a42f35be/FR-105

#### Scenario: 入力なしでhelpを確認する
- **WHEN** filenameなしで`--help`を実行する
- **THEN** 終了コード0、stderr空でstdoutに`--percent`と上記の説明を表示する

#### Scenario: 百分率記号を含むhelpが正常に表示される
- **WHEN** filenameなしで`--help`、または`--percent --help`を実行する
- **THEN** 百分率の単位を表す`%`記号をstdoutの説明に表示し、終了コード0、stderr空となる
- **AND** 書式展開エラーやトレースバックを出してはならない（MUST NOT）

## _bmad-output/initiative-r-a42f35be/architecture-r-a42f35be/architecture-r-a42f35be.md

---
name: wordfreq 割合表示
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: FR-101〜FR-105の割合表示追加
status: final
created: '2026-12-03'
updated: '2026-12-03'
binds: [FR-101, FR-102, FR-103, FR-104, FR-105]
sources:
  - ../prd/prd-r-a42f35be.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-a42f35be/specs/word-frequency-percentage/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/formatters.py
  - ../../../tests/test_cli.py
  - ../../../pyproject.toml
---

# Architecture Spine — wordfreq 割合表示

## Design Paradigm

**Pipes-and-filters**を継承する。CLIが段を合成し、割合は既存の集計・選択に影響しない出力投影とする。要求の入口はfeature PRD、具体的な受入契約は確定OpenSpecとする。

## Inherited Invariants

親は `_bmad-output/product/architecture-product/architecture-product.md`。以下は読取専用であり再定義しない。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 | 合成と依存方向 | CLIのみ合成。下位段同士のimport禁止、取得以外は純粋変換 |
| AD-2 | 段間データと意味の所有 | Counterと(word,count)リストの維持、非破壊、下流の再集計・再ソート禁止 |
| AD-3 | 入出力・失敗・終了の単一所有 | CLIのみ引数検証・書込み・終了。入力失敗に部分結果を出さない |
| AD-4 | 記録と承認・検証の境界 | 本書は設計。実装・受入合格を主張しない。コード変更は後続工程 |

## Invariants & Rules

### AD-101 — 分母の伝達と出力投影の単一所有

- **Binds:** FR-101〜FR-104、CLIと両formatterの接続。
- **Prevents:** 上位結果からの分母再計算、件数データの拡張による段間不一致、形式ごとの別計算。
- **Rule:** CLIは一度だけ集計した全Counterを保持し、上位選択前の全件数合計Nを取得する。集計・選択の責務と返り値は変更しない。`format_text`と`format_json`の共通呼出し契約は既存の`pairs: list[tuple[str, int]]`にkeyword-onlyの`total: int | None = None`を追加するものとする。`None`は割合無効、整数は割合有効を表す。CLIは`--percent`指定時のみNを渡す。両formatterはformatters内の同じ純粋helperで割合を計算し、受け取ったpairsを変更・再ソート・再集計しない。入力本文やCounterをformatterに渡さない。

```mermaid
flowchart TD
    CLI[__main__ 合成・全件数保持] --> S[sources 読取り]
    CLI --> T[tokenizer 抽出・正規化]
    CLI --> A[aggregator 集計・上位選択]
    CLI --> F[formatters text/json・共通割合計算]
```

矢印は許可するプロジェクト内依存。formatterへの値は選択済みpairsとtotalだけであり、下位段間の依存を追加しない。

### AD-102 — 整数で確定する共通丸めと形式契約 [ADOPTED]

- **Binds:** FR-102、FR-103、formatters内の共有計算と直列化。
- **Prevents:** 二進浮動小数点誤差・偶数丸め、形式間の割合差、空入力の0除算、単位やキーの分岐。
- **Rule:** 共有helperは非負整数cと正整数Nから、百分率をさらに100倍した整数`q = (20000*c + N) // (2*N)`を返す。これは数学的な100×c/Nの非負half-up小数2桁を表し、計算前・途中でfloatへ変換しない。textはqの整数商と余りで固定小数2桁を作り、`件数\t百分率%\t語\n`を返す。jsonはword、count、percentageのキー順で、percentageにq/100のJSON数値を出す。JSONで末尾ゼロの字句保持は不要。両形式で語・件数・順序を保持し、JSONのASCIIエスケープと末尾LFも維持する。各語を独立に丸め、合計補正・閾値文字列・合計行は追加しない。空pairsかつN=0はhelperを呼ばずtext空文字列、json`[]\n`。CLIが保証する有効入力は、空pairsとN=0、または正のNと0<c≤Nのpairsである。

### AD-103 — 明示的有効化と既存CLI互換性 [ADOPTED]

- **Binds:** FR-101、FR-104、FR-105、CLI検証・help・無指定経路。
- **Prevents:** 新フラグの短縮受理、既存引数の短縮拒否、無指定時の出力変更、help書式展開エラー。
- **Rule:** CLIのみが値なし`--percent`を既定無効で解釈し、有効化状態をtotalへ変換する。値付き指定と新フラグの真の接頭辞は引数エラー2とする一方、既存`--top`/`--format`の短縮受理を維持する。一括`allow_abbrev=False`による旧契約変更は禁止する。引数検証後に入力を読み、整形完了後にのみstdoutへ書く。無指定は既存formatter経路の出力バイトを維持し、引数エラー2・入力失敗1・成功0、診断本文と空stdoutの契約を変えない。usageへのフラグ案内追加のみ仕様が許容する。helpはfilename不要で成功し、全単語の出現回数を分母とする百分率・小数2桁・text/json対応を説明する。`--help`と`--percent --help`の両方で文字`%`を安全に表示する。

## Technology Baseline

新規技術、starter、実行依存、版固定は採択しない。現物`pyproject.toml`のwordfreq **0.1.0**、実行依存なし、`setuptools>=61`と開発用pytest未固定を確認した。既存の標準ライブラリによる実装を継続し、最新バージョンの推奨はしない。丸めは整数演算で完結する。

## Structural Seed

CLIがCounterをローカル変数で保持し、選択済みpairsと任意totalをformattersへ渡す。新しい永続モデルや共有状態は持たない。実行は既存のローカル1プロセス、入力は読取りのみ、stdout/stderrを分離する。本文、Counter、出力文字列の一過性メモリという構成を維持する。新しいファイル出力、外部サービス、DB、認証、プロバイダー、環境分割・監視は導入しない。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101 選択制 | __main__ parser・合成 | AD-101、AD-103、親AD-3 |
| FR-102 text割合 | __main__の全件数、formatters | AD-101、AD-102、親AD-2 |
| FR-103 json割合 | 同上、format_json | AD-101、AD-102、親AD-2 |
| FR-104 無指定互換 | CLI・両formatter・回帰試験 | AD-101、AD-103、親AD-3 |
| FR-105 help | __main__ parser | AD-103 |

## Deferred

- **詳細実装と試験配置:** helper名、parserの厳密名判定方法、試験関数名は後続実装が決める。共有引数・数値単位・責務は上記で固定済み。確定OpenSpec全scenarioを受入条件とし、丸め境界・topで不変の分母・空結果・JSONキー順と数値・Unicode・既存引数と入力失敗・helpを実試験する。特にN=32,c=1とN=20000,c=201/1を両形式で検証し、無指定のstdoutバイト回帰を取る。
- **環境・配布・運用:** OS/Python対応範囲、CI、ビルド版固定、性能上限は本featureで新しく保証しない。親のDeferredを維持し、配布・サービス化・大規模入力が要求化された時に再検討する。
- **対象外の拡張:** 分母・精度の実行時選択、別統計、新形式、GUI、外部連携は追加要求時に再検討する。既存抽出・casefold・上位選択・順序は変更しない。

## Open Questions

依頼者判断が必要な未決、未確認の製品仮定、親決定との衝突はない。文書検査は公式lint、独立reviewer gate、`hermes argonauts line check`で行い、機能の試験合格とは区別する。
