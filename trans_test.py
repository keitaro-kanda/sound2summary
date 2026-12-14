import os
from topic import base_name_from_split_folder, load_topic, build_prompt, warn_missing_topic


def summarize(client, prompt, text, max_tokens):
    # 文字起こし全体を1回のリクエストで要約する
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": text},
    ]
    response = client.chat.completions.create(
        model="gpt-5.6-luna",
        messages=messages,
        max_completion_tokens=max_tokens,
        reasoning_effort="low",
    )
    choice = response.choices[0]
    if choice.finish_reason == "length":
        print("注意: 出力がmax_tokensの上限に達したため、要約が途中で切れている可能性があります。run.pyのmax_tokensを増やしてください。")
    return (choice.message.content or "").strip()


def process_folder(client, folder_path, prompt_template, max_tokens):
    input_filename = os.path.join(folder_path, "transcription.txt")
    output_filename = os.path.join(folder_path, "summarized_minutes.txt")

    # 要約済みならスキップ
    if os.path.exists(output_filename):
        print(f"要約済みのためスキップ: {folder_path}")
        return

    if not os.path.exists(input_filename):
        print(f"文字起こしがないためスキップ: {folder_path}")
        return

    # テーマファイルからプロンプトを作る（2行目以降があれば追加の指示として付け足す）
    base_name = base_name_from_split_folder(os.path.basename(folder_path))
    loaded = load_topic(base_name)
    if loaded is None:
        warn_missing_topic(base_name)
        return
    topic, extra = loaded
    prompt = build_prompt(prompt_template, topic, extra)

    with open(input_filename, "r", encoding="utf-8") as f:
        text = f.read()

    print(f"要約中: {folder_path}（{len(text)}文字）")
    summarized_text = summarize(client, prompt, text, max_tokens)

    if not summarized_text:
        print(f"要約が空だったため保存しませんでした: {folder_path}")
        return

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(summarized_text)

    print(f"要約が完了しました。出力ファイル名: {output_filename}")


def trans_test(client, prompt_template, max_tokens):
    base_folder = "mp3_sounds_split"

    for folder in sorted(os.listdir(base_folder)):
        folder_path = os.path.join(base_folder, folder)
        if os.path.isdir(folder_path) and not folder.endswith("_tmp"):  # 分割途中の一時フォルダは除外
            process_folder(client, folder_path, prompt_template, max_tokens)