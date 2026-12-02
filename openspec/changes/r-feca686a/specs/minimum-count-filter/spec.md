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

CLIの `--help` は `--min-count N` の指定方法、既定値1、N回未満を除外してN回は残す意味を説明しなければならない（MUST）。表示は標準出力に行い、入力ファイルなしで終了コード0としなければならない（MUST）。ヘルプより前の整数変換エラーは終了コード2を優先し、ヘルプ到達後の引数と解析後の下限検査は実行してはならない（MUST NOT）。

出典：r-feca686a/FR-103

#### Scenario: ファイル指定なしのヘルプ
- **WHEN** `wordfreq --help` を実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力に `--min-count N` と `minimum count (default: 1); exclude words with count < N, keep count >= N` の説明を含む。端末幅による折返しと字下げを許容し、検証時は改行を含む連続空白を単一の空白へ正規化して照合する

#### Scenario: ヘルプより前の変換エラー
- **WHEN** 入力ファイルなしで `wordfreq --min-count abc --help` を実行する
- **THEN** 終了コード2、標準出力は空となり、標準エラーにmin-countの整数変換エラーを示し、ヘルプ本文は表示しない

#### Scenario: ヘルプより後の変換エラー
- **WHEN** 入力ファイルなしで `wordfreq --help --min-count abc` を実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力にヘルプを表示する

#### Scenario: 下限検査前にヘルプで終了
- **WHEN** 入力ファイルなしで `wordfreq --min-count 0 --help` を実行する
- **THEN** 終了コード0、標準エラーは空となり、標準出力にヘルプを表示し、下限エラーは案内しない
