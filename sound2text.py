import os
import openai
from pydub import AudioSegment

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


def process_folder(client,folder_path, initial_prompt, language):
    output_file_path = os.path.join(folder_path, "transcription.txt")

    mp3_files = sorted(f for f in os.listdir(folder_path) if f.endswith(".mp3"))
    previous_text = ""

    with open(output_file_path, "w") as output_file:
        for file in mp3_files:
            input_path = os.path.join(folder_path, file)

            if not previous_text:
                current_prompt = initial_prompt
            else:
                current_prompt = previous_text[-200:]  # 直前の文字起こしの末尾200文字をプロンプトとして使用

            transcription = transcribe_audio(client,input_path, current_prompt, language)
            output_file.write(transcription)
            previous_text = transcription
            print(f"文字起こし完了: {input_path}")


def sound2text(client,prompt, language):
    base_folder = "mp3_sounds_split"
    initial_prompt = prompt

    for folder in os.listdir(base_folder):
        folder_path = os.path.join(base_folder, folder)
        if os.path.isdir(folder_path):
            process_folder(client,folder_path, initial_prompt, language)