import os
from pydub import AudioSegment
from topic import load_topic, warn_missing_topic

def split_audio(input_path, base_output_folder, split_duration):
    output_format = "mp3"
    output_base = os.path.splitext(os.path.basename(input_path))[0]
    output_folder = os.path.join(base_output_folder, f"{output_base}_split")

    # 分割済みならスキップ
    if os.path.isdir(output_folder):
        print(f"分割済みのためスキップ: {input_path}")
        return

    # テーマファイルがなければ処理しない（間違ったプロンプトで処理されるのを防ぐ）
    if load_topic(output_base) is None:
        warn_missing_topic(output_base)
        return

    song = AudioSegment.from_mp3(input_path)
    split_duration_ms = split_duration * 60 * 1000

    # 一時フォルダに書き出してから名前を変える（途中で止まった場合に不完全なフォルダが「分割済み」扱いにならないように）
    tmp_folder = output_folder + "_tmp"
    os.makedirs(tmp_folder, exist_ok=True)

    for i, start_time in enumerate(range(0, len(song), split_duration_ms)):
        end_time = start_time + split_duration_ms
        output_path = os.path.join(tmp_folder, f"{output_base}_part{i}.{output_format}")
        song[start_time:end_time].export(output_path, format=output_format)
        print(f"分割完了: {input_path} -> {os.path.join(output_folder, os.path.basename(output_path))}")

    os.rename(tmp_folder, output_folder)

def div_sound():
    input_folder = "sounds"
    output_folder = "mp3_sounds_split"
    split_duration = 20

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for file in os.listdir(input_folder):
        if file.endswith(".mp3"):
            input_path = os.path.join(input_folder, file)
            split_audio(input_path, output_folder, split_duration)