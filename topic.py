import os

SOUNDS_FOLDER = "sounds"


def base_name_from_split_folder(folder):
    # "20261214平松_split" -> "20261214平松"
    if folder.endswith("_split"):
        return folder[:-len("_split")]
    return folder


def topic_file_path(base_name):
    return os.path.join(SOUNDS_FOLDER, f"{base_name}.txt")


def load_topic(base_name):
    """
    sounds/[ファイル名].txt を読み込む。
    1行目：テーマ（プロンプトの{topic}に入る）
    2行目以降（任意）：要約用プロンプトに追加する指示
    ファイルがない、または1行目が空のときは None を返す。
    """
    path = topic_file_path(base_name)
    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8-sig") as f:
        lines = [line.strip() for line in f.read().splitlines()]

    if not lines or not lines[0]:
        return None

    topic = lines[0]
    extra = "\n".join(line for line in lines[1:] if line)
    return topic, extra


def build_prompt(template, topic, extra=""):
    prompt = template.replace("{topic}", topic)
    if extra:
        prompt += "\n" + extra
    return prompt


def warn_missing_topic(base_name):
    print(f"テーマファイルがないためスキップ: {topic_file_path(base_name)} を作成してください（1行目にテーマを記載）")