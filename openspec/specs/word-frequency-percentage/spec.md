# word-frequency-percentage Specification

## Purpose

wordfreqの受入試験実施者が、既存の語と件数に加えて全単語に対する百分率を選択して確認できるようにする。textとjsonで同じ計算規則を適用し、指定しない利用者の既存出力を維持する。

## Requirements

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
