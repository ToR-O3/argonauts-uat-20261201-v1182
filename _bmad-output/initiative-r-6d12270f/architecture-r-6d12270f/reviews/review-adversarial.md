# Adversarial review — architecture-r-6d12270f

## 判定

**全ADを守った独立実装同士が意味・API・接続で衝突する確実な反例は確認できない。新ADを必要とする指摘なし。**

対象は設計文書（docs）。公式 `bmad-review` の customization を解決し、指定された `adversarial` lens のみを本人が実施した。再委任なし。親AD-1〜AD-4、対象AD-101・AD-102と規約、OpenSpecを併読し、既存CLI・aggregator・tokenizer・CLI試験も読解した。コードの変更や機能試験は行っていない。本判定は実装済み・受入合格・文書採用の判定ではない。

## 反例探索

- フィルター担当が別名・別モジュール・別引数を採用しCLI担当と不一致になる案：AD-101が `wordfreq.aggregator.filter_short_words(tokens: Iterable[str]) -> Iterator[str]` と閾値なしを固定しており、全AD準拠の反例ではない。
- 正規化前の選別、casefold後の再抽出、数字の数値化、top後の選別：AD-101と規約に明示的に反する。
- 未指定でもフィルターを常時適用する案、CLI以外が設定を読む案：AD-101・AD-102および親AD-1に反する。
- generator関数とgenerator式の組合せ：内部表現はDeferredだが、返値・一度の走査・値と順序の契約を満たせば結合できる。内部表現の自由は接続矛盾ではない。
- 同一CLIファイルへの並行編集：マージ競合は起こり得るが、意味の異なる接続を両方許す設計欠陥ではない。所有・作業順を計画で具体化すべき問題。
- 新API完成前にCLIだけを結合する案：一時的なImportErrorの可能性はあるが、完成時の契約は明確。ビルド可能な単位・統合順は計画の責務。
- モック主体の試験が合格しても実パイプラインで失敗する案：欠陥実装または検証漏れは起こり得るが、それ自体は全AD準拠の意味的衝突を示さない。対象Deferredと親AD-4が実試験を要求している。

## 指摘・改善項目（adversarial）

以下は後続計画への具体化項目であり、対象文書に要件が存在しないという指摘ではない。後続計画そのものは今回の評価対象外のため、そこで未対応と断定しない。全項目を**後続計画・試験事項／新AD不要**と分類する。

### 同一CLIファイルの変更責任
- **lens:** adversarial
- **location:** Structural Seed（98行）、AD-102（63〜67行）
- **trigger_condition:** パーサー追加とmainの接続変更を別担当が同時に `wordfreq/__main__.py` へ加えると、テキスト競合や片側変更の取り落としが起こり得る。
- **guard_snippet:** 後続計画でCLI変更を単一作業単位にまとめるか、編集担当・順序・最終統合担当を指定する。
- **potential_consequence:** API契約が一致していても統合作業が停滞し、切替または接続が抜ける。

### 新APIとCLIの結合順
- **lens:** adversarial
- **location:** AD-101（51行）、Deferred（111行）
- **trigger_condition:** CLIのimport追加だけが新APIの定義より先に統合されると、未指定時やヘルプを含め起動不能になる。
- **guard_snippet:** APIを先行統合するかAPIとCLIを同時統合し、各統合時点でパッケージを起動可能に保つ作業依存を記載する。
- **potential_consequence:** 最終設計は整合していても中間コミットが実行不能となる。

### 実パイプラインの結合試験責任
- **lens:** adversarial
- **location:** Structural Seed（84〜95行）、Deferred（111行）
- **trigger_condition:** API単体とCLIのモック試験だけを別々に完了扱いすると、実際のtokenizer→filter→count→top→formatterの接続を検証する担当が曖昧になる。
- **guard_snippet:** 後続計画に実 `python -m wordfreq` を用いる結合試験の担当と合格条件を割り当て、OpenSpecの入出力・終了コードを照合する。
- **potential_consequence:** 誤接続を単体試験が見逃し、文書や部分試験だけで機能完了と誤認する。

### 一度だけ消費する入力の試験方法
- **lens:** adversarial
- **location:** AD-101（51行）、Deferred（111行）
- **trigger_condition:** リスト入力だけを使った単体試験では、先行走査・再走査や重複の取り落としを検出しにくい。
- **guard_snippet:** 単回消費のイテレーターと消費記録を使い、返値がIteratorであること、入力順・重複・値の保持、先行走査・再走査がないことを確認する試験を割り当てる。
- **potential_consequence:** AD-101違反の実装が通常例では通り、CLIのIterator入力で欠落する。

### Unicodeの判定段階を識別する試験
- **lens:** adversarial
- **location:** Consistency Conventions「語と文字数」（73行）
- **trigger_condition:** ASCIIの長さ境界だけでは、casefold前の判定やcasefold後の再抽出という実装違反を見抜けない。
- **guard_snippet:** OpenSpecの `ß`・`ﬁ`・`İ`、分解済みアクセント、CJK、アンダースコアを既存tokenizerから通す試験に対応付ける。
- **potential_consequence:** 規定済みのコードポイント長と異なる結果を返しても見逃す。

### 数字を語として残す試験
- **lens:** adversarial
- **location:** Consistency Conventions「数字と件数」（74行）
- **trigger_condition:** 英字語だけの試験では、数字の独自除外・数値化・数表記再結合を検出できない。
- **guard_snippet:** OpenSpecのASCII・全角・アラビア数字、1文字数字、混在語と数表記断片を試験データへ割り当て、未指定時の1文字数字も確認する。
- **potential_consequence:** FR-102の独立した退行を見逃す。

### top前の選別を識別する試験
- **lens:** adversarial
- **location:** AD-101（51行）、Consistency Conventions「順序と表現」（75行）
- **trigger_condition:** topが種類数以上の例だけでは、top後に除外する誤実装と正しい実装を区別できない。
- **guard_snippet:** OpenSpecの `a a a bb bb cc` と `--exclude-short --top 2` を結合試験に割り当て、bbとccの両方を要求する。
- **potential_consequence:** 除外対象が表示枠を消費して結果件数が不足する欠陥を見逃す。

### 未指定経路の回帰確認
- **lens:** adversarial
- **location:** AD-101（51行）、AD-102（67行）、Deferred（111行）
- **trigger_condition:** 有効時の試験だけでは、未指定でも新フィルターを通す変更を検出できない。
- **guard_snippet:** 同じ入力について切替有無を対で確認し、未指定時は1文字の語と数字を保持すること、既存CLI回帰群を実行することを計画に記載する。
- **potential_consequence:** 任意選択の機能が既存利用者の結果を変えてしまう。

### 出力形式と空結果の実ストリーム検証
- **lens:** adversarial
- **location:** Consistency Conventions「順序と表現」（75行）、親AD-3
- **trigger_condition:** Counterだけの検証やJSONのパース結果だけの比較では、text/JSONの空結果、ASCIIエスケープ、末尾改行、stderr混入を識別できない。
- **guard_snippet:** 空入力・全語除外・非ASCII保持を含むOpenSpecの期待stdoutをそのまま比較し、stderrと終了コードも別々に確認する担当を定める。
- **potential_consequence:** 集計は正しくても既存の出力契約違反が残る。

### argparseの境界とヘルプ優先順位の試験
- **lens:** adversarial
- **location:** AD-102（67行）、Consistency Conventions「CLI境界」（76行）
- **trigger_condition:** 正常な完全長オプションだけでは、省略形・重複・明示値拒否・数値ファイル名・ヘルプと不正引数の順序を網羅できない。
- **guard_snippet:** OpenSpecの引数・ヘルプシナリオを試験表へ対応付け、入力取得が不要な経路では取得しないことまで観測する。
- **potential_consequence:** argparseを維持したつもりでも独自処理の挿入などによる互換性違反を見逃す。

## 先行指摘の再分類と引継ぎ

| 先行指摘 | 再分類 | 新ADの要否 | 根拠 |
| --- | --- | --- | --- |
| CLI同一ファイル分割の競合 | 後続計画の編集所有・作業分割 | 不要 | CLI所有は親AD-1・AD-102で確定。担当者や編集順は設計上の意味契約ではない。 |
| 新APIとCLIの結合順 | 後続計画の作業依存・統合単位 | 不要 | APIの名前・配置・型と接続順はAD-101で固定済み。 |
| 実パイプライン結合試験の担当 | 後続計画の試験責任・完了条件 | 不要 | 実試験要求はDeferredと親AD-4で明示。試験担当の割当を具体化すればよい。 |

仕様変更や追加のアーキテクチャ制約を必要とする根拠は得られなかった。後続計画で上記を作業・試験へ割り当て、対象文書117行の未確認仮定も採用判断に引き継ぐ。レビュー以外のファイルは変更しない。
