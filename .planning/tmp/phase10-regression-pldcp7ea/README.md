# argonauts-uat public

Argonauts v1.10 acceptance test repository.

## 使い方

リポジトリのルートから `python3 -m wordfreq 入力ファイル` で単語頻度を集計します。
`--top` は1以上（既定10）、`--format text`（既定）または `--format json` を指定できます。
入力からはUnicodeの連続した単語文字（`\w+`）を抽出します。

### 除外ファイルの例

UTF-8の入力 `apple apple pear` と除外項目 `APPLE` をファイルへ書き、実行します。
以下のコマンドはリポジトリのルートで実行します。既存の同名ファイルを上書きするため、
`input.txt` と `exclude.txt` がないことを確認してから試してください。
ファイル作成後の集計自体は、入力・除外のどちらにも書き込みません。

```sh
python3 -c 'from pathlib import Path; Path("input.txt").write_text("apple apple pear\n", encoding="utf-8"); Path("exclude.txt").write_text("APPLE\n", encoding="utf-8")'
python3 -m wordfreq input.txt --exclude exclude.txt --top 2
```

結果は `pear` が1件だけです。textの出力バイト表現は `1\tpear\n`（件数、タブ、語、改行）です。
同じコマンドに `--format json` を足すと `[{"word": "pear", "count": 1}]` と末尾改行を返します。

### 除外ファイルの書き方

- `--exclude FILE` はUTF-8の通常ファイルを指定します。通常ファイルへのシンボリックリンクも使えます。
  FIFOやデバイスなどの非通常ファイルは、開いて待機・内容読み取りをせず拒否します。
- 1行1語（1項目）です。行境界はLFとCRLFだけです。
  単独CR、U+2028、U+0085は行内では分割しません。
- 各行の前後のUnicode空白を `str.strip()` で除きます。
  U+3000、U+00A0や、行の前後にあるCR・U+2028・U+0085も対象です。
  空行・空白だけの行と、前後空白を除いた後に `#` で始まるコメント行は無視します。
- ファイル先頭のBOM（U+FEFF）は1つだけ除きます。二重BOMの2つ目や途中のBOMは保持します。
- 入力語と除外項目を同じUnicode `casefold()` でそろえ、大文字・小文字を区別せず完全一致で比較します。
  `Straße` と `STRASSE` は一致します。重複項目は結果に影響しません。
  NFC/NFD変換はしません。例えば入力NFCの `café` と除外NFDの `café` は一致しません。
- 行全体を1項目とし、分割、インラインコメント除去、部分一致、正規表現解釈はしません。
  `don't`、`e-mail`、`two words`、`apple # memo` はそれぞれそのまま1項目です。
  入力の `don't e-mail two words apple` から抽出される `don`、`t`、`e`、`mail`、`two`、`words`、`apple` を、これらの除外行で除くことはありません。
  行の内容を理由とした警告やエラーも出しません。

### 指定方法・結果・失敗

- `--exclude` を省略すると除外なしで従来どおり集計します。
  空またはコメントだけの除外ファイルも、指定なしと同じ結果です。
- 複数回指定すると最後のFILEだけを使います。前の指定は検査も読込もせず、併合しません。
- 除外してから計数・`--top` の上位選択を行います。件数降順、同数ならcasefold済みの語の昇順です。
  全語が除外された場合、textは標準出力が空、jsonは `[]` と末尾改行で、いずれも終了コード0です。
- `--exclude -` の `-` は通常のファイル名であり、標準入力ではありません。
  ハイフンで始まる名前は `--exclude=-x.txt` のように指定します。
- FILE不足（末尾の `--exclude`）、`--exclude=`、`--exclude ""` は引数エラーです。
  ファイルを検査せず、標準エラーに案内し、標準出力なしで終了コード2を返します。
- `--help` は除外指定の用途・規則を案内します。`--exclude missing.txt --help` は存在確認せず案内を標準出力へ出し、標準エラーは空で終了コード0です。
  ただし `--exclude --help` は先にFILE不足が見つかるため、ヘルプより引数エラーを優先します（終了2、標準出力なし、ファイル取得なし）。
- 解析と `--top`・`--min-count`・空FILEの検証後、除外ファイル、入力ファイルの順に取得します。
  `--top 0` などの引数エラーは、除外ファイルの不存在より優先します。
- 除外の不存在、非通常ファイル、権限不足、不正UTF-8は、除外ファイルという役割・指定パス・原因を標準エラーへ示し、終了コード2です。
  除外取得成功後の入力取得失敗は従来の終了コード1です。
  両方不存在（同一の不存在パスを指定した場合も含む）なら除外失敗2を先に報告します。
  これらの失敗では標準出力とトレースバックは出しません。

<!-- sort-examples:start -->
### 結果の並び順

- `--sort` の既定値は `count` です。
- `--sort count` は件数降順、同件数なら単語昇順です。
- `--sort word` は選択済みの語をUnicodeコードポイントの辞書式昇順にします。
  ロケール照合・自然順や追加のUnicode正規化は行いません。
- どちらも従来どおり頻度で選んだ同じ語・件数を保持し、`--top` による上位選択後に並べ替えます。
  上記の頻度順の説明は、`--sort` 省略時と `--sort count` 時に適用します。
  両形式で同じ並びを使い、`--percent` 指定時は既存の割合・分母・列とキーを保持します。

以下はリポジトリのルートで、この環境のPythonを起動する `python` が使える場合の例です。
`<file>` は入力パスの表記であり、そのままシェルへ貼り付けず、用意したパスに置き換えてください。
新しい入力ファイルへUTF-8の `z z a` を保存します。
既存の同名ファイル・通常または壊れたシンボリックリンクがある場合は上書きせず別の新規パスを使い、
ファイル作成時も排他的な新規作成（Pythonの `open("xb")` など）で保護してください。

```sh
python -m wordfreq <file> --sort count
```

期待する標準出力のバイト表現は `2\tz\n1\ta\n` です。

```sh
python -m wordfreq <file> --sort word
```

期待する標準出力のバイト表現は `1\ta\n2\tz\n` です。
両方とも標準エラーは空、終了コード0です。`\t` はタブ、`\n` はLFを表します。
実行の成功・失敗にかかわらず、この例のため自分で作成した入力だけを削除し、既存ファイルやリンクは削除しないでください。
<!-- sort-examples:end -->

## Usage

Use `--min-count N` to set the minimum count (default: 1): exclude words with count < N,
keep count >= N. N must be >= 1; a smaller value is an argument error (exit code 2).
The filter is applied before top selection, including the default top 10.
Omitting the option or specifying 1 preserves existing text and JSON results.

Prerequisites: `python3` must run a compatible Python and this repository's wordfreq
from the repository root. `sample.txt` must not already exist in that root.
If it exists, do not overwrite it: use a separate working copy containing wordfreq
and this README instead. Save this input as a UTF-8 `sample.txt`:

```text
apple apple apple banana banana cherry
```

Run this single command from that repository root:

```sh
python3 -m wordfreq sample.txt --min-count 2 --top 5
```

Expected standard output (actual tabs and a final newline); exit code 0, empty stderr:

```text
3	apple
2	banana
```

Delete the `sample.txt` you created whether the command succeeds or fails.
Never remove or replace a pre-existing sample file.
