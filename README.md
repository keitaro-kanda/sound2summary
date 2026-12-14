# Sound2Summary

## library
- openai
- pydub

### how to install
e.g.,

```
pip install pydub
pip install openai
```

if you want to use virtual environment, you can use requirement.txt

(in virtual environment,)

```
python3 -m pip install -r requirements.txt
```

## How to use

### Zero, make some directories and files

run these commands at sound2summary directory
```
mkdir sounds
mkdir m4a_sounds
touch key.json

```
These directories and files have to be at sound2summary directory.

### First, put sounds file on sounds directory (mp3 file)
If you have only m4a file and don't have mp3 file, you shold put m4a file on 'm4a_souds' directory and run 'convert_m4a2mp3.py'. (Zoom recoding data may be m4a format data.)
You get result as 'sounds/hoge.mp3'.

### Second, edit run.py

You have to edit api key, and prompt
- apiキーがgitHub上で公開されるのを防ぐため，ignoreされた'key.json'ファイル中にapiキーを記載する方式にしています．'params_template.json'の書き方にしたがって'params.json'ファイルを作成してください．'params.json'は'run.py'と同じ階層に置いてください．
- （プロンプトは2種類あります。文字起こし用と要約用です。2種類のプロンプトは'params.json'の所定の場所に記載してください。より簡潔に、ただしより状況がわかりやすいようにプロンプトを書けば書くほど文字起こしの精度や、要約の精度があがります。）
- （文字起こし用のプロンプトは動画の言語に合わせてください。）
Finally, run run.py

You get result at sound2summary/mp3_sounds_split/[sounds flile name]/summarized_minutes.txt

# Options

In sound2text, we assumption that conversation is **Japanese

if you want to transcript english sounds, please edit run.py, language option
if you want to customize output length, please edit run.py, max token option

~~If your sounds file is copmposed of other language, you edit sound2text.py, line 19.~~

~~language = "ja",~~


~~Similarly, you want to edit length of summary text, you edit trans_test.py, line 29.~~

~~max_tokens=150,~~

# Update (2026/12)

## 背景
2026年10月に要約で使っていた`gpt-4-turbo-2024-04-09`が提供終了となり、`run.py`が404エラーで止まるようになった。
また、文字起こしで使っていた`whisper-1`も2027年2月26日に提供終了予定である。

## 変更内容
### モデルの変更
- 要約：`gpt-4-turbo-2024-04-09` → `gpt-5.6-luna`
- 文字起こし：`whisper-1` → `gpt-transcribe`
- 新しいモデルに合わせて、`max_tokens`を`max_completion_tokens`に変更し、`temperature`などの指定を削除した。
- 文字起こしの言語指定は`language`ではなく`languages`で渡す形に変わっている。

### 要約を1回で行うように変更
以前は文字起こしを16384文字ごとに分割して要約し、それをつなげていた。
当時のモデルは一度に扱える文字数が少なかったためだが、分割ごとに要約するので、会議が長いと議事録が細切れになっていた。
現在のモデルは長い文章も一度に扱えるため、文字起こし全体をまとめて渡して要約するようにした。

### 処理済みのファイルをスキップ
以前は実行のたびに`sounds`と`mp3_sounds_split`の中身をすべて処理し直していた（過去の会議も毎回文字起こし・要約され、その分のAPI料金もかかっていた）。
以下のファイルがあれば、その処理を飛ばすようにした。
- `mp3_sounds_split/[ファイル名]_split/` があれば分割をスキップ
- `transcription.txt` があれば文字起こしをスキップ
- `summarized_minutes.txt` があれば要約をスキップ

やり直したいときは、該当するファイル（またはフォルダ）を削除してから`run.py`を実行する。

### バグ修正
- 分割数が11以上になると（約3時間20分以上の音声）、`part10`が`part2`より前に並び、文字起こしの順番が入れ替わっていたのを修正。
- 2つ目以降の分割を文字起こしするとき、直前の文字起こしをプロンプトとして渡す処理が機能していなかったのを修正。

## 注意
- openaiライブラリが古いと`max_completion_tokens`が使えずエラーになる。`pip install -U openai`で更新すること。
- 最新のopenaiライブラリはPython 3.10以上が必要。Python 3.9でも動くが、今後の更新に備えて3.10以上で環境を作り直すのがおすすめ。
- 要約用のプロンプト（`params.json`）が「会議の一部」を前提にした書き方になっている場合は、会議全体を渡す前提の書き方に直す。