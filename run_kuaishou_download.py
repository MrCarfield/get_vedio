import pandas as pd
import os
import json
import re
import requests
from filter_video_id import *
from record_video_id import *

# 读取CSV文件
df = pd.read_csv(r'data\1_search_contents_2025-12-03.csv')
video_id_column = 'video_id'
video_id_list = df[video_id_column].tolist()

# 去重
video_id_list = list(set(video_id_list))
print("Total videos:", len(video_id_list))

# 分离抖音和快手视频ID（根据是否有字母判断）
douyin_list = []
kuaishou_list = []

for i in video_id_list:
    if re.search('[a-zA-Z]', i):
        kuaishou_list.append(i)
    else:
        douyin_list.append(i)

print("Kuaishou videos:", len(kuaishou_list))
print("Douyin videos:", len(douyin_list))
print("Kuaishou list:", kuaishou_list)

# 读取配置文件
with open('./kuaishou_video/config/config.json', 'r') as f:
    config = json.load(f)

count = 0
download_video_id_list = []

# 获取前5个视频作为测试
get_kuaishou_list = kuaishou_list[:5]

for video_id in get_kuaishou_list:
    video_file_path = f'kuaishou_video/downloads/{video_id}.mp4'
    video_file_path_normal = f'kuaishou_video/normal/{video_id}.mp4'
    video_file_path_error = f'kuaishou_video/error/{video_id}.mp4'
    
    # 如果存在了的话，不用下载了
    if os.path.exists(video_file_path) or os.path.exists(video_file_path_normal) or os.path.exists(video_file_path_error):
        download_video_id_list.append(video_id)
        count += 1
        print(f"短视频id为{video_id}已存在！")
        continue
    
    headers = {
        'User-Agent': config["UserAgent"],
        'referer': f'https://www.kuaishou.com/short-video/{video_id}?utm_source=app_share&utm_medium=app_share&utm_campaign=app_share&location=app_share',
        'cookie': config["cookie"]
    }

    url = f"https://www.kuaishou.com/short-video/{video_id}"

    try:
        res = requests.get(url, headers=headers)
        html = res.text
        matches = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
        match_1 = matches[0]

        cleaned_string = re.sub(r'window\. __APOLLO_STATE__=', '', match_1, flags=re.DOTALL)
        cleaned_string = re.sub(r"{var s;\(s=document\.currentScript\|\|document\.scripts\[document\.scripts\.length-1\]\)", '', cleaned_string, flags=re.DOTALL)
        cleaned_string = re.sub(r";\(function\(\).parentNode.removeChild\(s\);}$$$", '', cleaned_string, flags=re.DOTALL)

        json_data = json.loads(cleaned_string)
        
        video_url = json_data["defaultClient"]['VisionVideoSetRepresentation:1']["url"]
        title = json_data["defaultClient"][f'VisionVideoDetailPhoto:{video_id}']['caption']
        video_content = requests.get(video_url).content
        print(f"正在获取短视频id为{video_id},标题为{title}这个短视频")
        
        video_file_path = f'kuaishou_video/downloads/{video_id}.mp4'
        with open(video_file_path, 'wb') as f:
            f.write(video_content)
            download_video_id_list.append(video_id)
            count += 1  
            
    except Exception as e:
        print(f"爬取{video_id}错误，可能不存在或网络问题: {e}")

print(f"共提取了{count}个快手视频,原kuaishou_list有{len(get_kuaishou_list)}个")