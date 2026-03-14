import json
import re
import html
import random


def clean_tweet(text):
    # 1. URLの削除 (画像リンクや引用元のURLを除外)
    text = re.sub(r"https?://\S+", "", text)

    # 2. メンションの削除 (@username)
    text = re.sub(r"@\w+", "", text)

    # 3. HTMLエンティティのアンエスケープ (&amp; -> &, &gt; -> > など)
    text = html.unescape(text)

    # 4. 余分な空白や空行の整理
    # 行ごとにストリップし、空行を詰める
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    text = "\n".join(lines)

    return text.strip()


def process_twitter_archive(js_file_path, output_train, output_valid, split_ratio=0.9):
    # ファイルの読み込み
    with open(js_file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 先頭の 'window.YTD.tweets.part0 = ' をスキップしてJSON配列部分を抽出
    json_start = content.find("[")
    if json_start == -1:
        raise ValueError("無効な tweets.js フォーマットです。")

    json_str = content[json_start:]
    tweets_data = json.loads(json_str)

    processed_tweets = []

    for item in tweets_data:
        tweet = item.get("tweet", {})
        full_text = tweet.get("full_text", "")

        # リツイート (RT) を除外
        if full_text.startswith("RT @"):
            continue

        # リプライを除外 (文頭が@から始まるものを弾くことで、純粋な独り言を抽出)
        if full_text.startswith("@"):
            continue

        # テキストのクリーニング
        cleaned_text = clean_tweet(full_text)

        # 空でなければリストに追加
        if cleaned_text:
            processed_tweets.append({"text": cleaned_text})

    # データのシャッフルと分割 (デフォルト: 学習用90%, 検証用10%)
    random.seed(42)  # 再現性のためのシード固定
    random.shuffle(processed_tweets)

    split_index = int(len(processed_tweets) * split_ratio)
    train_data = processed_tweets[:split_index]
    valid_data = processed_tweets[split_index:]

    # JSONL形式で書き出し
    with open(output_train, "w", encoding="utf-8") as f:
        for entry in train_data:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    with open(output_valid, "w", encoding="utf-8") as f:
        for entry in valid_data:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"処理完了: 全 {len(processed_tweets)} 件のツイートを抽出しました。")
    print(f" - 学習用データ ({output_train}): {len(train_data)} 件")
    print(f" - 検証用データ ({output_valid}): {len(valid_data)} 件")


if __name__ == "__main__":
    # アーカイブ内の tweets.js のパスを指定
    INPUT_FILE = "tweets.js"
    TRAIN_FILE = "train.jsonl"
    VALID_FILE = "valid.jsonl"

    process_twitter_archive(INPUT_FILE, TRAIN_FILE, VALID_FILE)
