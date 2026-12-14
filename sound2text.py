import os
import re
from pydub import AudioSegment
from topic import base_name_from_split_folder, load_topic, build_prompt, warn_missing_topic

def transcribe_audio(client,input_path, initial_prompt=None, language="ja"):
    # 音声ファイルを変換
    audio = AudioSegment.from_file(input_path, format="mp3")
    audio = audio.set_channels(1).set_frame_rate(16000)  # モノラル、16000Hzに変換
    audio.export("temp.mp3", format="mp3")

    # 音声ファイルをアップロード
    with open("temp.mp3", "rb") as f:
        transcript_data =  client.audio.transcriptions.create(
            file=f,
            model="gpt-transcribe",
            prompt=initial_prompt,
            extra_body={"languages": [language]},
        )

    return transcript_data.text


def part_number(filename):
    match = re.search(r"_part(\d+)\.mp3$", filename)
    return int(match.group(1)) if match else 0


def process_folder(client,folder_path, prompt_template, language):
    output_file_path = os.path.join(folder_path, "transcription.txt")

    # 文字起こし済みならスキップ
    if os.path.exists(output_file_path):
        print(f"文字起こし済みのためスキップ: {folder_path}")
        return

    # テーマファイルからプロンプトを作る（追加の指示は要約用なので、ここでは使わない）
    base_name = base_name_from_split_folder(os.path.basename(folder_path))
    loaded = load_topic(base_name)
    if loaded is None:
        warn_missing_topic(base_name)
        return
    topic, _ = loaded
    initial_prompt = build_prompt(prompt_template, topic)

    # part0, part1, ..., part10 の順になるよう番号で並べる
    mp3_files = sorted(
        (f for f in os.listdir(folder_path) if f.endswith(".mp3")),
        key=part_number,
    )
    previous_text = ""
    transcriptions = []

    for file in mp3_files:
        input_path = os.path.join(folder_path, file)

        if not previous_text:
            current_prompt = initial_prompt
        else:
            # テーマの説明に、直前の文字起こしの末尾200文字を続けてプロンプトとして使用
            current_prompt = initial_prompt + "\n" + previous_text[-200:]

        transcription = transcribe_audio(client,input_path, current_prompt, language)
        transcriptions.append(transcription)
        previous_text = transcription
        print(f"文字起こし完了: {input_path}")

    # 全パートが終わってから書き出す（途中で止まった場合に不完全なファイルが残らないように）
    with open(output_file_path, "w", encoding="utf-8") as output_file:
        output_file.write("".join(transcriptions))


def sound2text(client,prompt_template, language):
    base_folder = "mp3_sounds_split"

    for folder in sorted(os.listdir(base_folder)):
        folder_path = os.path.join(base_folder, folder)
        if os.path.isdir(folder_path) and not folder.endswith("_tmp"):  # 分割途中の一時フォルダは除外
            process_folder(client,folder_path, prompt_template, language)