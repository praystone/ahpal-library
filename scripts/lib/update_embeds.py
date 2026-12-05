import os
import re

#設定目錄與索引
PROMPTS_DIR = r"C:\Users\User\ahpal-library\站長專用\video_prompts"
INDEX_FILE = os.path.join(PROMPTS_DIR, "00-index.md")

#這裡填入你上架後取得的實際 YouTube 影片 ID
#範例對照表：{食譜編號: "YouTube影片ID"}
YT_ID_MAP = {
    "01": "YOUR_YT_ID_01",
    "02": "YOUR_YT_ID_02",
    "04": "YOUR_YT_ID_04",
    "05": "YOUR_YT_ID_05",
    "12": "YOUR_YT_ID_12",
    "13": "YOUR_YT_ID_13",
    "14": "YOUR_YT_ID_14",
    "15": "YOUR_YT_ID_15",
    "16": "YOUR_YT_ID_16",
    "17": "YOUR_YT_ID_17",
    "18": "YOUR_YT_ID_18",
    "19": "YOUR_YT_ID_19",
    "20": "YOUR_YT_ID_20",
}

def inject_embed(md_content: str, yt_id: str) -> str:
    embed_code = f'\n\n### 🎬 12秒精華預覽\n<div class="video-container">\n  <iframe src="https://www.youtube.com/embed/{yt_id}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>\n</div>\n'
    if "### 🎬 12秒精華預覽" in md_content:
        pattern = r"### 🎬 12秒精華預覽.*?(?=\n\n#|\Z)"
        return re.sub(pattern, embed_code.strip(), md_content, flags=re.DOTALL)
    else:
        return md_content + embed_code

def main():
    for recipe_id, yt_id in YT_ID_MAP.items():
        filename = f"recipe-{recipe_id}-video-pack.md"
        filepath = os.path.join(PROMPTS_DIR, filename)
        
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            new_content = inject_embed(content, yt_id)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            print(f"[UPDATE OK]嵌入影片 ID {yt_id} 至 {filename}")
        else:
            print(f"[NOT FOUND]找不到檔案 {filepath}")

if __name__ == "__main__":
    main()