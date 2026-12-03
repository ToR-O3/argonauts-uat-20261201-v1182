# r-feca686a

## _bmad-output/initiative-r-feca686a/prd/prd-r-feca686a.md

---
title: "wordfreq 最小出現回数による結果の絞り込み"
template: prd
version: 1.1.0
status: final
created: "2026-12-02"
updated: "2026-12-02"
---

# wordfreq 最小出現回数による結果の絞り込み

## Table of Contents

- [Document purpose — 目的と入力](#document-purpose)
- [Vision — 最小出現回数で絞り込む](#vision)
- [Users and journeys — 利用者と用途](#users-and-journeys)
- [Glossary — 用語](#glossary)
- [Features and requirements — FR-101〜FR-104](#features-and-requirements)
- [Rules — 仕様へ渡す制約 RULE-101〜RULE-103](#rules)
- [Non-goals — 対象外](#non-goals)
- [MVP scope — 今回の範囲](#mvp-scope)
- [Success metrics — 判定基準 SM-101〜SM-102](#success-metrics)
- [Change boundary — 変えるものと維持するもの](#change-boundary)
- [Review disposition — 指摘の反映と仕様への引き継ぎ](#review-disposition)
- [Assumptions — 仮定](#assumptions)
- [Open questions — 未決事項](#open-questions)

## Document purpose

後続の仕様・計画・実装・検証担当が、`wordfreq` に `--min-count N` を追加する範囲を共有するためのfeatureレベルのPRD。今回ここで決めるのは能力と依頼に明記された制約であり、内部設計、試験コード、細かなエラー文は決めない。

根拠は `.argonauts-line/inputs.json` が指す `.argonauts-line/request.md` と親文書 `_bmad-output/product/prd/prd-product.md`、追加依頼を記録した `.argonauts-line/answers.json`。追加依頼は「README.md の使い方にも、--min-count の説明と例を足してください。」であり、FR-104 に反映する。親文書の RULE-1、RULE-2 に従い、入力にない製品判断や利用者像を追加しない。親文書の RULE-3 が要求する詳細化は次工程の仕様で行う。

## Vision

受入試験の実施者が、出現回数の少ない単語を除いた頻度結果を確認できるようにする。既存の上位結果の選択に最小出現回数の条件を加え、条件を指定しない利用では従来の結果を維持する。

## Users and journeys

対象は親文書で確定した受入試験の実施者。入力ファイルを渡し、最小出現回数を指定して結果を確認する。上位件数も指定した場合は、絞り込み後の上位結果を受け取る。この用途を FR-101、FR-102 が支え、指定方法は FR-103 のヘルプと FR-104 のREADMEで確認できる。個人の体験談は提供されておらず、人物や追加の利用場面は作らない。

単一利用者の小さなCLI拡張のため、独立した旅程番号や画面フローは設けない。

## Glossary

| 用語 | 意味 |
|---|---|
| 単語 | 親文書の「語」と同じ既存の集計単位。抽出・正規化の定義は変えない。 |
| 出現回数 | 既存の集計による単語ごとの件数。 |
| 最小出現回数 | `--min-count N` で指定する、結果に残すための出現回数の下限。 |
| 頻度結果 | 単語と出現回数の組。親文書と同じ意味。 |
| 上位結果 | 頻度結果のうち、既存の `--top` によって選ばれる結果。 |

## Features and requirements

親文書の FR-2、FR-3、FR-4 に関わる追加能力を以下に定める。各行は能力として確認する結果を1つ示し、境界条件や失敗時の詳細は Rules を受けて次工程で仕様化する。

| ID | 要求 | 確認できる結果 |
|---|---|---|
| FR-101 | 受入試験の実施者は、`--min-count N` を指定して最小出現回数で頻度結果を絞り込める。 | 出力される単語が、指定した最小出現回数を満たす単語に絞られる。 |
| FR-102 | 受入試験の実施者は、`--min-count` と `--top` を併用して絞り込み後の上位結果を取得できる。 | 上位結果の選択対象が、最小出現回数で絞り込んだ頻度結果になる。 |
| FR-103 | 受入試験の実施者は、`--help` で `--min-count` の説明を確認できる。 | ヘルプに新しい選択肢の説明が表示される。 |
| FR-104 | 受入試験の実施者は、`README.md` の使い方で `--min-count` の説明と使用例を確認できる。 | READMEの使い方に `--min-count` の説明と使用例が記載されている。 |

## Rules

以下は `.argonauts-line/request.md` の明示条件。新たな裁量判断ではなく、後続仕様・受入条件への引き継ぎ制約である。

- RULE-101: FR-101 では出現回数が N より少ない単語を除外し、ちょうど N の単語を残す。既定値は1とし、選択肢を省略した場合の結果を従来と同じに保つ。
- RULE-102: FR-101 に1未満の N が指定された場合は、既存の `--top` と同じく分かる文で案内し、終了コード2とする。具体的な文言と既存動作との照合は次工程の仕様で決める。
- RULE-103: FR-102 では、`--top` の指定の有無にかかわらず、最小出現回数での除外を先に行い、その後で上位結果を選択する。`--top` を省略した場合は、親文書の FR-3 に記載された既定の上位件数を維持する。

FR-103 の説明では、既定値1、N回未満の除外とN回の包含、1未満はエラーになること、上位結果の選択より先に適用することを伝える。具体的なヘルプ文言は次工程の仕様で定める。

FR-104 の記載先はREADMEの使い方の節とし、無ければ新設する。説明と使用例は既存READMEに合わせて英語で記載し、例に使う入力内容、実行コマンド、期待出力を同じ節に示して再現可能にする。見本入力ファイルの追加は必須にしない。この記載方針はAssumptionsに示す実装向けの仮定であり、依頼者の指定ではない。

## Non-goals

単語の抽出・正規化、出現回数の集計方法、既存の上位結果の並び方、出力形式を変更しない。GUI、外部サービス連携、別の絞り込み条件は追加しない。入力で指定されていない数値表現や引数解析の細則はここで新規に定めず、必要な境界条件を次工程の仕様で扱う。

## MVP scope

今回の変更は FR-101〜FR-104 と RULE-101〜RULE-103 を一括して扱う。`--min-count N` の追加、省略時の互換性、`--top` との組合せ、ヘルプ説明、READMEの使い方への説明と使用例、対応する試験の追加が範囲である。依頼は小さな明示的変更であり、部分的な後回しや追加リリースへの分割はしない。公開時期や配布方針はこのPRDでは約束しない。

## Success metrics

- SM-101: FR-101〜FR-103 と RULE-101〜RULE-103 の試験を追加し、除外と境界での包含、1未満の入力、省略時、上位件数との併用、ヘルプを確認する。整数でない値、負値、JSON形式との組合せも対象とし、期待結果は仕様で確定する。FR-104 は、検証担当がREADMEの記載入力をファイルに保存し、記載コマンドを実行して終了コード0と期待出力の完全一致を確認する。記載言語と節の有無も点検する。目標は全試験・確認の合格であり、本工程では未測定。
- SM-102: SM-101 に対する悪化防止基準は、`--min-count` 省略時に従来結果を維持し、同じ入力・他の選択肢で `--min-count 1` を明示した場合も省略時と同一の出力となり、既存試験がすべて合格すること。互換性はテキスト・JSON両形式で後続の検証担当が確認する。

本工程の完了は文書検査の合格で判断する。機能の動作、試験の追加・合格、利用者による受入が済んだとは扱わない。

## Change boundary

製品に追加するものは `--min-count N` とそのヘルプ説明・READMEの使い方の説明と使用例・試験。既存の集計・出力機能は維持し、`--top` の指定の有無にかかわらず、上位結果の選択対象を RULE-103 に従って絞る。

この文書更新工程で変更するのは `_bmad-output/initiative-r-feca686a/prd` 内のみ。製品PRD、コード、試験、設定、README自体は変更しない。後続担当はここから仕様と計画を更新し、FR-104 のREADME変更も実装・検証の対象に含める。実装後に得た知見で要求が変わる場合は、このPRDを更新する。

## Review disposition

以下は以前の要求レビュー9件の要旨と処置であり、現在の `.argonauts-line/review.json` とは別の記録である。表の番号はこの表内だけの整理番号で、外部ファイルの番号や要求番号ではない。対象と指摘の要旨で識別する。FRの能力単位と親文書の RULE-3 を保ち、詳細動作は仕様担当が次工程の仕様確定時に既存コード・試験と照合する。レビュー案は依頼者の決定ではない。

| 指摘 | 対象 | 処置と次工程への引き継ぎ |
|---|---|---|
| 1 | RULE-102 | 整数でない値（`abc`、`1.5`、空文字）の扱いを仕様で確定する。終了コード2はレビュー案として既存の `--top` と照合し、要求として先取りしない。 |
| 2 | RULE-102 | 引数の誤りと入力読み込み失敗が重なる場合の検査順を仕様で確定する。読み込み前に引数を検査する案を既存動作と照合する。 |
| 3 | RULE-102 | `--top` と `--min-count` が共に1未満の場合の案内順・表示内容を仕様で決める。`--min-count` が1未満なら終了コード2という依頼条件は維持する。 |
| 4 | FR-101 | 絞り込み後が空の場合の正常終了・テキスト無出力・JSON空配列というレビュー案を、既存の空入力の動作と照合して仕様化する。 |
| 5 | RULE-103 | 上位件数の省略時にも絞り込みを先に行うことを明確化した。既存の既定件数は維持する。 |
| 6 | FR-102 | 残った単語数が上位件数未満の場合に残った全件を出す案を、既存動作と照合して仕様化する。 |
| 7 | FR-103 | ヘルプで既定値と境界の意味を伝えることをRulesに明記した。文言は仕様で決める。 |
| 8 | RULE-101 | 重複指定（`--min-count 2 --min-count 3`）の扱いを仕様で決める。最後の指定を使うという案は、引数解析の現状を確認するまで採択しない。 |
| 9 | SM-101 | 整数でない値、負値（`--min-count=-1`）、JSON形式との併用を確認対象に追加した。仕様では既定値、空結果、件数不足、重複指定、検査順も含め試験の期待結果を具体化する。 |

今回のレビュー8件は、過去指摘の参照分離、Change boundaryの適用範囲修正、READMEの節・検証方法・入力内容・言語の明確化、ヘルプ内容の補強、明示値1の互換性確認として本文へ反映した。現在のreviewのaskとassumptionsは空である。仕様担当が決める詳細を依頼者向けの未決表には追加しない。依頼条件との衝突が判明した場合は、このPRDを更新して依頼者判断を未決表に記録する。

## Assumptions

用途と利用者は親文書、追加能力と制約は依頼文および追加依頼を根拠とする。以下はレビュー対応で補った記載方針であり、依頼者の指定ではない。仕様担当が仕様更新時・実装着手前に再確認する。いずれも依頼者にしか決められない事項ではない。

- FR-104 に関する仮定： 追記は既存READMEと同じ英語とする。日本語のPRDをREADMEの言語指定とは解釈しない。
- FR-104 に関する仮定： 使用例の入力内容をREADME内に示し、見本ファイルの追加を必須にしない。再現可能性を最小の変更で満たすための仮定である。

## Open questions

| ID | 問い | 選択肢 | 推奨 | 止まる物 |
|---|---|---|---|---|

## openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md

# Spec Delta

## Purpose

wordfreqの利用者が最小出現回数を指定して低頻度の単語を結果から除外できるようにする。既存の集計と出力の意味を保ち、上位件数との併用、無効な指定、ヘルプを含めて外部から確認できる振る舞いを定める。

## ADDED Requirements

### Requirement: 最小出現回数による包含境界

CLIは `--min-count N` を受け付け、既存の抽出・正規化・集計で得た出現回数が N 以上の単語だけを結果候補に残さなければならない（MUST）。N と同数の単語は残し、頻度自体は変更してはならない（MUST NOT）。

出典：r-feca686a/FR-101

#### Scenario: 閾値未満と一致と超過
- **WHEN** 内容が `apple apple apple banana banana cherry` のUTF-8ファイルを `--min-count 2` で処理する
- **THEN** 終了コードは0で、標準出力は `3\tapple\n2\tbanana\n` となり、cherryは出力しない

#### Scenario: 抽出と正規化を維持
- **WHEN** 内容が `Apple apple BANANA` のファイルを `--min-count 2` で処理する
- **THEN** 終了コードは0で、標準出力は `2\tapple\n` となる

### Requirement: 省略時の互換性

CLIは `--min-count` の既定値を1としなければならない（MUST）。省略と明示的な1は、同じ他の引数・入力に対して従来と同じ結果・出力形式・終了状態を保たなければならない（MUST）。

出典：r-feca686a/FR-101

#### Scenario: 既定値と明示指定が等しい
- **WHEN** 内容が `apple apple banana` のファイルを、追加指定なしと `--min-count 1` のそれぞれで処理する
- **THEN** いずれも終了コード0で、標準出力は `2\tapple\n1\tbanana\n` となる

#### Scenario: 既定の上位件数を維持
- **WHEN** 相異なる12語が各2回現れるファイルを `--min-count 2` だけで処理する
- **THEN** 従来の既定件数10に従い、語の昇順で先頭10語を各2回として出力する

#### Scenario: 両出力形式で省略と明示値1の互換性を維持
- **WHEN** 内容が `banana apple banana apple cherry` のファイルを `--top 2` とともに処理し、textとjsonのそれぞれで `--min-count` の省略と `--min-count 1` の明示を比較する
- **THEN** 各形式の省略・明示の両方が従来と同じ終了コード0、空の標準エラー、同一の標準出力を返し、textは `2\tapple\n2\tbanana\n`、jsonは末尾改行付き配列 `[{"word": "apple", "count": 2}, {"word": "banana", "count": 2}]\n` となる

### Requirement: 無効な最小出現回数の案内

CLIは、既存の `--top` と同じ整数変換規則で解釈できないN（実行環境の変換上限超過を含む）、値の欠落、1未満のNを引数エラーとして標準エラーに案内し、終了コード2・集計結果の標準出力なしで終了しなければならない（MUST）。整数が1未満の場合の説明は `--min-count must be >= 1` を含まなければならない（MUST）。

出典：r-feca686a/FR-101

#### Scenario: 0と負の整数
- **WHEN** 読める入力ファイルに対して `--min-count 0`、`--min-count=-1`、`--min-count -1` のいずれかを指定する
- **THEN** 終了コード2、標準出力は空となり、標準エラーにusageと `--min-count must be >= 1` を含む

#### Scenario: 整数でない値
- **WHEN** 読める入力ファイルに対してNに `abc`、`1.5`、空文字の各引数を指定する
- **THEN** 各実行は終了コード2、標準出力は空となり、標準エラーは `--min-count` と整数として無効である旨を示す

#### Scenario: 値が欠落
- **WHEN** 入力ファイル引数の後に値を伴わない `--min-count` を指定する
- **THEN** 終了コード2、標準出力は空となり、標準エラーは `--min-count` に値が必要な旨を示す

#### Scenario: ハイフン始まりの非数値を分離指定
- **WHEN** 読める入力ファイルに対して `--min-count -abc` を指定する
- **THEN** 終了コード2、標準出力は空となり、標準エラーは `--min-count` の値欠落として `expected one argument` を示す

#### Scenario: ハイフン始まりの非数値を等号指定
- **WHEN** 読める入力ファイルに対して `--min-count=-abc` を指定する
- **THEN** 終了コード2、標準出力は空となり、標準エラーは `--min-count` の整数変換エラーとして `invalid int value` と `-abc` を示す

#### Scenario: ファイル名が値の位置にある
- **WHEN** `wordfreq --min-count file.txt` を実行する
- **THEN** file.txtは閾値の値として扱われ、終了コード2、標準出力は空となり、標準エラーは `--min-count` の整数変換エラーを示し、入力読み込みは行わない

#### Scenario: 整数変換の上限を超える
- **WHEN** 十進数字列の変換上限が4300桁の環境で、数字9を5000個連ねたNを読めるファイルとともに指定する
- **THEN** 終了コード2、標準出力は空となり、標準エラーは `--min-count` の整数変換エラーを示し、トレースバックは表示しない

### Requirement: 数値表記と選択肢の省略形

CLIは既存の整数引数との互換性を維持し、前後の空白、先頭の符号、有効な桁間アンダースコア、Unicode十進数字を含む整数表記を受理しなければならない（MUST）。変換上限は既存の整数引数と同じ実行環境の制約に従い、新たな固定上限は設けてはならない（MUST NOT）。長い選択肢の一意な前方一致による省略形も維持しなければならない（MUST）。

出典：r-feca686a/FR-101

#### Scenario: 既存と同じ整数表記
- **WHEN** 内容が `apple apple banana` のファイルに、単一引数のNとして ` 2`、`2 `、`+2`、`２`、`٢` をそれぞれ指定する
- **THEN** いずれもNは2として扱われ、終了コード0、標準出力は `2\tapple\n` となる

#### Scenario: 桁間アンダースコア
- **WHEN** 同じファイルに `--min-count 1_0` を指定する
- **THEN** Nは10として扱われ、終了コード0、標準出力は空となる

#### Scenario: 一意な省略形
- **WHEN** 同じファイルに `--min 2` または `--min-c 2` を指定する
- **THEN** 完全形の `--min-count 2` と同じく終了コード0、標準出力は `2\tapple\n` となる

#### Scenario: 最短の一意な省略形
- **WHEN** 内容が `apple apple banana` のファイルに `--m 2` または `--mi 2` を指定する
- **THEN** 完全形の `--min-count 2` と同じく終了コード0、標準出力は `2\tapple\n` となる

### Requirement: 引数検査の優先順

CLIは引数解析を終えた後、`--top`、`--min-count` の順に下限を検査し、入力ファイルの読み込み前に引数エラーを返さなければならない（MUST）。両方が1未満なら、既存の `--top must be >= 1` の案内を優先しなければならない（MUST）。複数の整数変換エラーは引数の出現順で最初の1件を案内し、後続の変換エラーは表示してはならない（MUST NOT）。

出典：r-feca686a/FR-101、r-feca686a/FR-102

#### Scenario: 不存在ファイルより閾値エラーを優先
- **WHEN** 存在しないファイルに対して `--min-count 0` を指定し、topは有効である
- **THEN** 終了コード2、標準出力は空となり、標準エラーに `--min-count must be >= 1` を含み、ファイル読み込み失敗は案内しない

#### Scenario: 両方が下限未満
- **WHEN** `--top 0 --min-count 0` を指定する
- **THEN** 終了コード2、標準出力は空となり、標準エラーに `--top must be >= 1` を含み、min-countの下限エラーは表示しない

#### Scenario: 解析エラーを先に返す
- **WHEN** `--top 0 --min-count abc` を指定する
- **THEN** 終了コード2、標準出力は空となり、min-countの整数変換エラーを案内し、topの下限検査エラーは表示しない

#### Scenario: 有効な引数で入力読み込みが失敗
- **WHEN** 存在しないファイルを `--min-count 2` で処理する
- **THEN** 従来どおり終了コード1、標準出力は空となり、標準エラーに対象パスと読み込み失敗の説明を表示する

#### Scenario: 複数の整数変換エラー
- **WHEN** 入力ファイルに `--min-count abc --top xyz`、または逆順の `--top xyz --min-count abc` を指定する
- **THEN** いずれも終了コード2、標準出力は空となり、前者はmin-countだけ、後者はtopだけの整数変換エラーを標準エラーに案内する

#### Scenario: 既存の読み込み失敗を維持
- **WHEN** ディレクトリ、実行ユーザーが読み取れないファイル、不正UTF-8バイトを含むファイルを、それぞれ有効な `--min-count 2` で処理する
- **THEN** 各実行は従来どおり終了コード1、標準出力は空となり、標準エラーに対象パスと読み込みまたはデコード失敗の説明を示し、トレースバックは表示しない

### Requirement: 重複した閾値指定

CLIは整数として解析できる `--min-count` が複数指定された場合、最後の値を有効なNとして下限検査と絞り込みに用いなければならない（MUST）。途中に整数でない値があれば、後の指定にかかわらず引数解析エラーとしなければならない（MUST）。

出典：r-feca686a/FR-101

#### Scenario: 最後の値で絞り込む
- **WHEN** 内容が `apple apple apple banana banana` のファイルに `--min-count 2 --min-count 3` を指定する
- **THEN** 終了コード0で、標準出力は `3\tapple\n` となる

#### Scenario: 最後の値だけを下限検査する
- **WHEN** 同じファイルに `--min-count 0 --min-count 2` を指定する
- **THEN** 終了コード0で、標準出力は `3\tapple\n2\tbanana\n` となる

#### Scenario: 先の解析エラーは上書きされない
- **WHEN** 読めるファイルに `--min-count abc --min-count 2` を指定する
- **THEN** 終了コード2、標準出力は空となり、min-countの整数変換エラーを案内する

### Requirement: 絞り込み後の上位選択と出力

CLIは `--top` の指定有無によらず、閾値で絞り込んでから上位結果を選択しなければならない（MUST）。件数の降順・同数時の語の昇順を保ち、候補がtop件未満なら全候補を返さなければならない（MUST）。テキストとJSONの既存形式を維持し、空結果でも正常終了しなければならない（MUST）。

出典：r-feca686a/FR-101、r-feca686a/FR-102

#### Scenario: topと閾値の併用
- **WHEN** 内容が `apple apple apple banana banana cherry` のファイルに `--min-count 2 --top 1` を指定する
- **THEN** 終了コード0で、標準出力は `3\tapple\n` となる

#### Scenario: 残った候補がtop件未満
- **WHEN** 同じファイルに `--min-count 2 --top 5` を指定する
- **THEN** 終了コード0で、標準出力は `3\tapple\n2\tbanana\n` となり、除外語で件数を埋めない

#### Scenario: 同数の語とJSON出力
- **WHEN** 内容が `banana apple banana apple cherry` のファイルに `--min-count 2 --top 5 --format json` を指定する
- **THEN** 終了コード0で、標準出力は末尾改行付きJSON配列となり、順序付き要素は `{"word": "apple", "count": 2}`、`{"word": "banana", "count": 2}` の2件だけとなる

#### Scenario: 全件が閾値未満
- **WHEN** 内容が `apple banana` のファイルに `--min-count 2` を指定し、textとjsonをそれぞれ選ぶ
- **THEN** いずれも終了コード0、標準エラーは空となり、textの標準出力は空、jsonの標準出力は `[]\n` となる

#### Scenario: 空入力
- **WHEN** 空のファイルに `--min-count 2` を指定し、textとjsonをそれぞれ選ぶ
- **THEN** いずれも終了コード0、標準エラーは空となり、textの標準出力は空、jsonの標準出力は `[]\n` となる

### Requirement: ヘルプで閾値の意味を確認

CLIの `--help` は `--min-count N` の指定方法、既定値1、N回未満を除外してN回は残す意味、1未満は引数エラーとなること、上位結果の選択より先に適用することを説明しなければならない（MUST）。表示は標準出力に行い、入力ファイルなしで終了コード0としなければならない（MUST）。ヘルプより前の整数変換エラーは終了コード2を優先し、ヘルプ到達後の引数と解析後の下限検査は実行してはならない（MUST NOT）。

出典：r-feca686a/FR-103

#### Scenario: ファイル指定なしのヘルプ
- **WHEN** `wordfreq --help` を実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力に `--min-count N` と `minimum count (default: 1); exclude words with count < N, keep count >= N; N must be >= 1; applied before top selection` の説明を含む。端末幅による折返しと字下げ、環境による着色を許容し、検証時はANSIエスケープシーケンスを除去した後、改行を含む連続空白を単一の空白へ正規化して照合する

#### Scenario: ヘルプより前の変換エラー
- **WHEN** 入力ファイルなしで `wordfreq --min-count abc --help` を実行する
- **THEN** 終了コード2、標準出力は空となり、標準エラーにmin-countの整数変換エラーを示し、ヘルプ本文は表示しない

#### Scenario: ヘルプより後の変換エラー
- **WHEN** 入力ファイルなしで `wordfreq --help --min-count abc` を実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力にヘルプを表示する

#### Scenario: 下限検査前にヘルプで終了
- **WHEN** 入力ファイルなしで `wordfreq --min-count 0 --help` を実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力にヘルプを表示し、下限エラーは案内しない

### Requirement: READMEで説明と再現可能な使用例を確認

`README.md` は使い方の節を備え、無ければ新設しなければならない（MUST）。同じ節に英語で `--min-count N` の説明と、入力内容・実行コマンド・期待出力を揃えた使用例を記載しなければならない（MUST）。説明は既定値1、N回未満の除外とN回の包含、1未満の引数エラー、上位選択より先の適用を伝えなければならない（MUST）。見本入力ファイルの追加は必須としない。

出典：r-feca686a/FR-104

#### Scenario: 使い方の節と言語
- **WHEN** 利用者が `README.md` の使い方の節を読む
- **THEN** 英語の `Usage` 節があり、同じ節で `--min-count N` の指定方法と使用例を確認できる。説明文は `default: 1`、`exclude words with count < N`、`keep count >= N`、`N must be >= 1`、`applied before top selection` をすべて含み、1未満を引数エラーと示す `argument error` も含む。説明文の照合では改行を含む連続空白を単一の空白へ正規化する

#### Scenario: READMEの使用例を再現
- **WHEN** READMEに記載した前提（`python3` で対応Pythonとリポジトリのwordfreqを実行でき、ルートに `sample.txt` が存在しない）を満たす環境で、記載入力 `apple apple apple banana banana cherry` をUTF-8の `sample.txt` に保存し、ルートで同じ節の `python3 -m wordfreq sample.txt --min-count 2 --top 5` を実行する。コマンドはコードブロック内のプロンプト記号なしの単独行とし、原文の行をそのまま実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力は同じ節の期待出力と完全一致し、閾値と同数のbananaが残り、閾値未満のcherryは出力しない。期待出力はコードブロック内に実タブと末尾改行を含む2行（バイト表現 `3\tapple\n2\tbanana\n`）で記載する。照合対象はREADME原文から開始・終了フェンスを除いて抽出したブロック内容のUTF-8バイトとし、空白・改行を正規化しない。検証担当は成功・失敗によらず作成した `sample.txt` を削除する。既存ファイルがある場合は上書きせず、前提を満たす別の作業コピーで検証する。この後始末もREADMEに明記する

## _bmad-output/initiative-r-feca686a/architecture-r-feca686a/architecture-r-feca686a.md

---
name: wordfreq 最小出現回数フィルタ
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipes-and-filters
scope: FR-101〜FR-104とRULE-101〜RULE-103の実装単位間契約
status: final
created: '2026-12-02'
updated: '2026-12-02'
binds: [FR-101, FR-102, FR-103, FR-104, RULE-101, RULE-102, RULE-103]
sources:
  - ../prd/prd-r-feca686a.md
  - ../../product/architecture-product/architecture-product.md
  - ../../../openspec/changes/r-feca686a/specs/minimum-count-filter/spec.md
  - ../../../wordfreq/__main__.py
  - ../../../wordfreq/aggregator.py
  - ../../../wordfreq/tokenizer.py
  - ../../../wordfreq/sources.py
  - ../../../wordfreq/formatters.py
  - ../../../tests/test_cli.py
  - ../../../tests/test_aggregator.py
  - ../../../pyproject.toml
  - ../../../README.md
---

# Architecture Spine — 最小出現回数フィルタ

## Design Paradigm

**Pipes-and-filters**を親から継承する。既存のローカルCLIに、集計済み頻度を受け取る純粋な絞り込み段を追加する。外部動作の正本は上記OpenSpec差分仕様、要求の正本はfeature PRDとする。この文書は実装単位間で一致させる責務と接続だけを固定する。

## Inherited Invariants

親: `_bmad-output/product/architecture-product/architecture-product.md`。親決定は読み取り専用で継承し、番号を変更しない。

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-1 [ADOPTED] | 合成と依存方向 | CLIのみが段を接続。sources/tokenizer/aggregator/formattersは相互importもCLIへの依存もしない。取得以外の段はI/Oしない。 |
| AD-2 [ADOPTED] | 段間データと意味の所有 | 正規化はtokenizer、頻度と順序はaggregator、直列化はformatters。入力Counter/リストを変更せず、プロセス横断状態を持たない。 |
| AD-3 [ADOPTED] | 入出力・失敗・終了の単一所有 | CLIが引数検査・出力・終了を所有。引数検査後に取得し整形完了後にstdoutへ書く。成功0、取得失敗1、引数不正2。 |
| AD-4 [ADOPTED] | 記録と承認・検証の境界 | 本工程は契約作成。親文書・製品コード・試験を変更せず、機能の合格と区別する。境界値の受入条件は確定差分仕様で具体化済み。 |

## Invariants & Rules

### AD-101 — 集計済み頻度の絞り込み境界

- **Binds:** FR-101、FR-102、RULE-101、RULE-103。CLI接続、aggregator実装、その単体試験。
- **Prevents:** 集計前の出現除外、上位選択後の除外、出力形式ごとの別フィルタ、異なるAPIや可変共有状態。
- **Rule:** `wordfreq.aggregator` に `filter_counts(counts: Counter[str], min_count: int) -> Counter[str]` を置く。CLIで検証済みの1以上の整数を前提とし、値がmin_count以上の項目だけを同じ語・件数のまま**新しいCounter**として返す。元Counterを変更しない。空入力と全件除外は空Counterを返す。CLIは `count_words → filter_counts → top_words` の順に接続し、省略時もmin_count=1を渡す。既存の `count_words(tokens)` と `top_words(counts, n)` の呼出し契約を維持する。top_wordsが件数降順・同数時語昇順に並べてn件以内を選び、formattersは受け取った順序を維持する。

### AD-102 — 引数解析と実行境界の共有

- **Binds:** FR-101〜FR-103、RULE-101、RULE-102。CLI、ヘルプ、CLI試験。
- **Prevents:** 独自整数パーサーによる数値表記の差、二重解析によるhelpや重複指定の順序差、読み込み後の引数エラー。
- **Rule:** 既存 `build_parser()` の同一ArgumentParserに `--min-count` を `type=int`、`default=1`、`metavar="N"` の通常store引数として追加する。既存の一意な長い選択肢省略、標準help action、parse_argsによる出現順の整数変換と最後の値の採用を維持する。独自の正整数変換や引数の事前走査を設けない。解析終了後は既存のtop下限検査、min_count下限検査、入力取得の順とし、min_countが1未満なら `parser.error("--min-count must be >= 1")` で終了する。整数変換・値欠落のエラーはargparseに任せる。help説明には確定差分仕様の `minimum count (default: 1); exclude words with count < N, keep count >= N; N must be >= 1; applied before top selection` を使う。検証時はANSIエスケープシーケンスを除去してから連続空白を正規化し、折返し・字下げ・着色を動作差としない。取得失敗は従来のInputError処理と終了1、引数不正は終了2・結果出力なしを維持する。

### AD-103 — READMEとCLIの再現契約の単一所有

- **Binds:** FR-104。README編集、CLI実装、README検証。
- **Prevents:** 文書独自の閾値の意味、別の実行経路、見本データと期待値の不一致、検証による既存ファイル破壊。
- **Rule:** READMEの英語 `Usage` 節に説明・入力・実行コマンド・期待出力をまとめ、外部動作と例の正本は確定差分仕様の「READMEで説明と再現可能な使用例を確認」とする。既定値・包含境界・下限エラー・topより先の適用をCLIと共通にし、仕様の必須英語句を省略しない。実行はリポジトリルートの `python3 -m wordfreq sample.txt --min-count 2 --top 5` であり、別ラッパーや追加実行依存を設けない。検証担当は仕様どおりの前提を確認し、README原文のコマンド行を実行して終了0・stderr空・期待出力ブロックのUTF-8バイト完全一致を確認する。期待出力の実タブと末尾改行は正規化しない。既存sample.txtを上書きせず、その場合は別の作業コピーを使い、作成したsample.txtは成否によらず削除する。この前提と後始末もREADMEに記載する。

依存方向は親AD-1のまま。新しい絞り込みもaggregator内部にあり、下位段同士は依存しない。

```mermaid
flowchart TD
    CLI[__main__ 引数検査・合成・出力] --> S[sources]
    CLI --> T[tokenizer]
    CLI --> A[aggregator count_words / filter_counts / top_words]
    CLI --> F[formatters]
```

## Structural Seed

次図は実行時のデータ経路であり、import依存ではない。

```mermaid
flowchart LR
    FILE[ローカルUTF-8ファイル] --> READ[FileSource.read_text]
    READ --> TOK[iter_tokens]
    TOK --> COUNT[count_words]
    COUNT -->|Counter str to int| FILTER[filter_counts]
    FILTER -->|新しいCounter| TOP[top_words]
    TOP -->|list of word-count pairs| FORMAT[text / JSON]
    FORMAT --> OUT[CLI stdout]
```

全件集計後に閾値を適用する。抽出・casefold・件数・既存の並び順・text/JSON表現は変更しない。候補不足は残った全件だけ、空結果は正常終了0でtext空文字列、JSONは `[]` と末尾改行とする。両形式は同一のtop_words結果を使い、除外語で補充しない。

ローカル1プロセス・メモリ内の処理を維持する。入力は読み取りのみ、stdoutは結果、stderrは診断。DB、外部API、認証、常駐プロセス、プロバイダー、環境別設定は追加しない。

## Technology Baseline

新規スタック、starter、依存、版固定は採用しない。現物の `pyproject.toml` はwordfreq **0.1.0**、実行依存なし、`setuptools>=61`、開発用pytest（未固定）。既存標準ライブラリのargparseとCounterを継続する。公式の[argparse](https://docs.python.org/3/library/argparse.html)・[collections](https://docs.python.org/3/library/collections.html)文書を2026-12-02に取得し、存在と用途を確認した。取得ページの表示版3.15.2はプロジェクトの実行版・対応保証ではなく、更新の根拠にしない。実際の解析挙動は既存環境と差分仕様に対する後続試験で固定する。

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| FR-101、RULE-101 閾値・省略時1・包含境界 | CLI、aggregator.filter_counts | AD-101、AD-102、親AD-2 |
| RULE-102 不正値と案内 | CLI build_parser/main | AD-102、親AD-3 |
| FR-102、RULE-103 絞り込み後の上位選択 | CLI、aggregator.top_words | AD-101、親AD-1、親AD-2 |
| FR-103 ヘルプ | CLI build_parser | AD-102、親AD-3 |
| FR-104 READMEの説明と再現例 | README.md Usage、後続README検証 | AD-103、親AD-4、差分仕様 |
| SM-101 新規境界とSM-102 既存互換性 | 後続のaggregator単体試験・CLI subprocess試験 | AD-101、AD-102、親AD-4、差分仕様 |

## Deferred

- **詳細試験の構造・実装式:** 後続計画で具体化する。API・非破壊・段順はAD-101、解析責務・優先順はAD-102で固定済み。単体試験で閾値未満/一致/超過・新Counter・元値保持、CLI試験で差分仕様全シナリオと既存回帰を確認する。整数表記、変換上限、値欠落、重複、複数エラー、helpの前後関係は差分仕様が正本であり、後続担当の裁量で変更しない。
- **配布・環境・運用:** 親Deferredを維持する。Python/OSサポート、CI、厳密な依存版、配布先、監視・性能上限・保持義務は本featureで追加保証しない。リリース環境や大規模入力を新たに要求化するときに再検討する。
- **README実装と検証:** FR-104は後回しの機能ではなく、FR-101〜FR-103と同じ実装・検証工程で扱う。本工程ではREADME本体を変更しない。現物にUsage節はなく新設対象。入力と期待出力の具体値・前提・必須英語句は差分仕様、担当間の再現契約はAD-103に従う。試験の配置や抽出コードは後続計画で決める。
- **拡張と文書採用:** 別の除外条件、ストリーミング化、GUI/Web、別の入出力源は対象外。要求化時に親との整合を判断する。docs入口への採用は後続の文書採用時に扱い、必須のREADME更新とは分離する。

## Open Questions

依頼者向け未決事項、未確認の製品仮定、親決定との衝突はない。この文書の検査合格は新機能の実装・機能試験合格を意味しない。
