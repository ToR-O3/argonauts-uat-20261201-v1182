# result-ordering Specification

## Purpose

受入試験の実施者が、従来の上位選択と集計結果を維持したまま、結果の並びを頻度順または単語の辞書順で確認できるようにする。CLIの並び順選択、上位選択との関係、出力形式との互換性と引数の契約を定義する。

## Requirements

### Requirement: 説明と文字出力を再現可能な環境で確認する

検証担当はhelp・引数エラーの文言検証で `NO_COLOR=1` を設定し、`FORCE_COLOR` を環境から除かなければならない（SHALL）。非ASCIIのテキスト出力は標準出力がUTF-8の環境（例：`PYTHONIOENCODING=utf-8`）で確認しなければならない（SHALL）。これらは検証の再現条件であり、色付けやエンコーディング切替機能の追加要求ではない。

出典：r-45d9515f/FR-102、r-45d9515f/FR-104

#### Scenario: 検証環境を固定する
- **WHEN** help・引数エラーの文言または非ASCIIテキストの出力を検証する
- **THEN** 文言検証では `NO_COLOR=1` かつ `FORCE_COLOR` 未設定でANSI色付けを除き、非ASCIIテキスト検証では標準出力をUTF-8として結果を照合する

### Requirement: 既定と明示した頻度順の互換性

CLIは `--sort count` または `--sort` 省略時に、件数の降順、同件数なら正規化済みの単語の昇順で結果を返さなければならない（SHALL）。省略時の語・件数・並び・出力内容・終了コードは従来と一致しなければならない（SHALL）。

出典：r-45d9515f/FR-101

#### Scenario: 省略とcountの一致
- **WHEN** 入力 `z z z b b a a` に対し、同じ出力形式で `--sort` を省略した実行と `--sort count` の実行を行う
- **THEN** 両方とも `z:3, a:2, b:2` の順に同じ内容を出力して終了コード0で終了する

### Requirement: 正規化済みの単語の辞書順

CLIは `--sort word` 指定時、選択済みの結果を正規化済み単語のUnicodeコードポイントによる辞書式昇順で返さなければならない（SHALL）。ロケール依存の照合や数値としての自然順は適用せず、既存の語抽出・casefoldによる正規化・件数は変えてはならない（MUST NOT）。

出典：r-45d9515f/FR-102

#### Scenario: 頻度と異なる単語順
- **WHEN** 入力 `z z z b b A a` を `--sort word` で集計する
- **THEN** `a:2, b:2, z:3` の順で結果を得る

#### Scenario: 数字と非ASCIIを含む辞書順
- **WHEN** UTF-8・NFCで保存した入力 `é 2 _a 10 Z`（`é` は U+00E9）を `--sort word --format json` で集計する
- **THEN** 標準出力は `[{"word": "10", "count": 1}, {"word": "2", "count": 1}, {"word": "_a", "count": 1}, {"word": "z", "count": 1}, {"word": "\u00e9", "count": 1}]` に改行を付けたASCIIのJSONとなり、終了コード0で終了する

#### Scenario: 分解形の入力は既存の語抽出を維持
- **WHEN** UTF-8で保存した入力 `e\u0301`（U+0065 と U+0301 の2コードポイントであり、表記中の `\u0301` は結合アクセントを示す）を `--sort word` で集計する
- **THEN** 既存の語抽出に従って `e:1` を得る。NFCへの変換や分解形と合成形の同一視は追加しない

### Requirement: 上位選択の後でのみ並べ替える

CLIは件数降順・同件数なら単語昇順で従来どおり上位を選び、その結果だけを指定順に並べ替えなければならない（SHALL）。`--top` 省略時は10件以内、正の指定時はその件数以内とし、並び順によって選択する語・件数を変えてはならない（MUST NOT）。

出典：r-45d9515f/FR-103

#### Scenario: 辞書順より先に上位を選ぶ
- **WHEN** 入力 `a b b y y y z z z z` に `--top 2 --sort word` を指定する
- **THEN** `y:3, z:4` をこの順に出力し、辞書順で先頭の `a` や `b` を選ばない

#### Scenario: 上位境界の同件数
- **WHEN** 入力 `c b a` に `--top 2 --sort word` または `--top 2 --sort count` を指定する
- **THEN** どちらも同件数の単語昇順で選んだ `a:1, b:1` を出力し、入力で先に現れた `c` を優先しない

#### Scenario: top省略時にも既定10件の選択を先に行う
- **WHEN** 入力 `a b b c c d d e e f f g g h h i i j j k k` に `--sort word` のみを指定する
- **THEN** `b` から `k` までの10語を単語順に出力し、各件数は2で、件数1の `a` は含めない

#### Scenario: 種類数より大きいtop
- **WHEN** 入力 `z z a` に `--top 20 --sort word` を指定する
- **THEN** 全2語を `a:1, z:2` の順で出力する

#### Scenario: 正でないtopの既存エラーを維持
- **WHEN** `--top 0` または負の整数を、いずれかの `--sort` 値と併用する
- **THEN** 結果を出さず、標準エラーへ引数エラーを通知し、終了コード2で終了する

### Requirement: 両形式で結果と順序を維持する

CLIはテキスト・JSONの両形式で同じ選択済みの語・件数・順序を出力しなければならない（SHALL）。テキストの `件数\t単語\n` とJSONの `word`・`count` オブジェクト配列および末尾改行を維持し、並び順のメタデータや新しいフィールドを追加してはならない（MUST NOT）。

出典：r-45d9515f/FR-101、r-45d9515f/FR-102、r-45d9515f/FR-103

#### Scenario: テキストとJSONの単語順
- **WHEN** 入力 `z z a` を `--sort word` とし、テキスト形式とJSON形式でそれぞれ実行する
- **THEN** テキストは `1\ta\n2\tz\n`、JSONは `[{"word": "a", "count": 1}, {"word": "z", "count": 2}]` に改行を付けた内容となり、どちらも終了コード0で終了する

#### Scenario: 空結果の形式維持
- **WHEN** 空ファイルまたは語を含まない入力を、各 `--sort` 値と各出力形式で集計する
- **THEN** テキストの標準出力は空、JSONの標準出力は `[]\n` となり、すべて終了コード0で終了する

### Requirement: 並び順引数の検証

CLIは `--sort` の値として大文字小文字を区別した完全一致の `count` と `word` のみを受け付けなければならない（SHALL）。対応外の値または値欠落は入力読み込みより前に引数エラーとし、標準エラーに通知して終了コード2で終了し、標準出力は空としなければならない（SHALL）。標準エラーは `argument --sort` と、値不正なら `invalid choice`、値欠落なら `expected one argument` を含まなければならない（SHALL）。argparseが解析する型・choices違反同士は引数列で左から先の違反を通知し、sortの値検証が優先するのは解析後のtop下限検査に対してのみとする（SHALL）。

出典：r-45d9515f/FR-101、r-45d9515f/FR-102

#### Scenario: 不正な値と欠落
- **WHEN** `--sort invalid`、`--sort WORD`、`--sort w`、空文字列を値にした `--sort`、または値のない `--sort` を指定する
- **THEN** それぞれ引数エラーとなり、標準出力は空、終了コードは2となる。標準エラーには `argument --sort` と、値不正の場合は `invalid choice`、値欠落の場合は `expected one argument` を含む

#### Scenario: 入力エラーより先に引数を検証
- **WHEN** 存在しない入力ファイルと `--sort invalid` を指定する
- **THEN** 標準エラーに `argument --sort` と `invalid choice` を含み、標準出力は空で、ファイル読み込み失敗の終了コード1ではなく引数エラーの終了コード2となる

#### Scenario: sortの値不正とtopの下限違反の併用
- **WHEN** 入力ファイルと `--top 0 --sort invalid` を指定する
- **THEN** 標準エラーには `--top` の下限違反ではなく `argument --sort` と `invalid choice` を含む値不正を通知し、標準出力は空、終了コードは2となる

#### Scenario: 型とchoicesの違反は先の引数を通知
- **WHEN** 入力ファイルと `--top abc --sort invalid` または `--format xml --sort invalid` を指定する
- **THEN** それぞれ標準エラーに `argument --top` と `invalid int value`、または `argument --format` と `invalid choice` を含め、sortの値不正ではなく先の違反を通知し、標準出力は空、終了コードは2となる

#### Scenario: sortのchoices違反が型違反より先に現れる
- **WHEN** 入力ファイルと `--sort invalid --top abc` を指定する
- **THEN** 標準エラーは `argument --sort` と `invalid choice` を含み、標準出力は空、終了コードは2となる

### Requirement: 並び順によらず入力読み込み失敗を維持する

CLIは有効な `--sort count`、`--sort word` または省略時のいずれでも、既存の入力読み込み失敗（InputError）を標準エラーへ通知し、標準出力は空のまま終了コード1で終了しなければならない（SHALL）。

出典：r-45d9515f/FR-101、r-45d9515f/FR-102

#### Scenario: 存在しないファイルと不正UTF-8
- **WHEN** 存在しないファイル、またはUTF-8として不正なバイト列を含むファイルを、`--sort count`、`--sort word`、sort省略のそれぞれで指定する
- **THEN** 各実行は入力読み込み失敗を標準エラーに通知し、標準出力は空、終了コードは1となる

### Requirement: 既存の引数受付慣習を維持する

CLIは `--sort` に対しても既存の引数受付慣習を維持しなければならない（SHALL）。各指定の値を検証し、複数回指定がすべて有効なら最後の値を使う。他のオプションと区別できる長いオプション名の省略形を受け付ける。値自体の省略形は受け付けない。

出典：r-45d9515f/FR-101、r-45d9515f/FR-102

#### Scenario: 複数回指定は最後を使用
- **WHEN** 入力 `z z a` に `--sort count --sort word` を指定する
- **THEN** 最後の指定に従い `a:1, z:2` の順で出力する

#### Scenario: 後続の有効値では先行する不正値を救済しない
- **WHEN** 入力ファイルと `--sort invalid --sort word` を指定する
- **THEN** 最初の指定の値不正を標準エラーに `argument --sort` と `invalid choice` を含めて通知し、標準出力は空、終了コードは2となり、word順の結果を出さない

#### Scenario: オプション名のみの省略形
- **WHEN** 入力 `z z a` に、他のオプション名と区別可能な `--so word` を指定する
- **THEN** `--sort word` と同じ結果となる

### Requirement: helpで並び順を説明する

CLIは `--help` に `--sort`、値 `count`・`word`、既定値 `count`、countは件数降順・同件数なら単語昇順、wordは単語の辞書順であることを表示しなければならない（SHALL）。上位選択後の並べ替えであることも説明しなければならない（SHALL）。helpと不正な `--sort` 値の併用は、引数を左から処理し、先に現れたhelpまたは値不正で終了しなければならない（SHALL）。ただし `--sort --help` はsortの値欠落として終了コード2で終了しなければならない（SHALL）。

出典：r-45d9515f/FR-104

#### Scenario: ファイルなしでhelpを確認
- **WHEN** 入力ファイルを指定せず `--help` を実行する
- **THEN** 標準出力で選択肢・既定値・並びの意味・上位選択後の並べ替えという説明を確認でき、入力読み込みを行わず終了コード0で終了する

#### Scenario: 不正値がhelpより先に現れる
- **WHEN** `--sort invalid --help` を指定する
- **THEN** 値不正を標準エラーに `argument --sort` と `invalid choice` を含めて通知し、標準出力は空、終了コードは2となる

#### Scenario: helpが不正値より先に現れる
- **WHEN** `--help --sort invalid` を指定する
- **THEN** helpを標準出力へ表示し、標準エラーは空、入力を読み込まず終了コード0で終了する

#### Scenario: sortの直後のhelpは値を補わない
- **WHEN** `--sort --help` を指定する
- **THEN** helpを表示せず、標準エラーに `argument --sort` と `expected one argument` を含む値欠落エラーを通知し、標準出力は空、入力を読み込まず終了コード2で終了する

### Requirement: READMEで並び順の使い方を確認できる

README.mdは既存の見出し・説明文とその間の空行を保持し、その後に `## 使い方` 節を新設しなければならない（SHALL）。`--sort count`と`--sort word`の説明および `python -m wordfreq <file> --sort count`、`python -m wordfreq <file> --sort word` の形式のコマンド例をそれぞれ掲載しなければならない（SHALL）。countは既定の頻度順（件数降順・同件数なら単語昇順）、wordは選択済みの語の辞書順であり、`--top`による上位選択後に並べ替えることを説明しなければならない（SHALL）。

出典：r-45d9515f/FR-105

#### Scenario: 使い方から両方の指定を確認する
- **WHEN** 受入試験の実施者がREADME.mdの「使い方」節を読む
- **THEN** `--sort count`と`--sort word`の説明、既定値count、各値の並びの意味、上位選択後の並べ替えであること、および入力ファイルを指定したそれぞれのコマンド例を確認できる

#### Scenario: 既存本文の保持と例の実行
- **WHEN** README.mdを更新前の本文と比較し、プロジェクトの実行環境で各例の入力ファイルにUTF-8の `z z a` を用意して記載コマンドを実行する（`<file>` 等の入力パス表記は用意したパスに置換する）
- **THEN** 既存の見出し・説明文・空行はそのまま残り、その後に `## 使い方` があり、count例は `2\tz\n1\ta\n`、word例は `1\ta\n2\tz\n` を標準出力へ返し、両方とも標準エラーは空、終了コード0となる
