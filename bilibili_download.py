import pandas as pd
import os
import requests
import re
import time
import json
from urllib.parse import urlparse

# 读取CSV文件
df = pd.read_csv(r'data\1_search_contents_2025-12-03.csv')

# 获取视频URL列
video_urls = df['video_url'].tolist()
video_titles = df['title'].tolist()
video_ids = df['video_id'].tolist()

print(f"Total videos: {len(video_urls)}")

# 创建下载目录
download_dir = 'bilibili_videos'
os.makedirs(download_dir, exist_ok=True)
os.makedirs(f'{download_dir}/downloads', exist_ok=True)
os.makedirs(f'{download_dir}/normal', exist_ok=True)
os.makedirs(f'{download_dir}/error', exist_ok=True)

# 设置请求头
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36',
    'Referer': 'https://www.bilibili.com/',
}

# 处理所有视频（原来只处理前3个）
test_indices = range(len(video_urls))

count = 0
for i in test_indices:
    video_url = video_urls[i]
    video_title = video_titles[i]
    video_id = video_ids[i]
    
    # 清理文件名中的非法字符
    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1F]', '_', video_title)[:50]
    video_file_path = f'{download_dir}/downloads/{safe_title}_{video_id}.mp4'
    
    # 检查文件是否已存在
    if os.path.exists(video_file_path):
        print(f"视频 {safe_title} 已存在！")
        count += 1
        continue
    
    print(f"正在处理视频: {video_title}")
    print(f"视频URL: {video_url}")
    
    try:
        # 访问视频页面
        response = requests.get(video_url, headers=headers)
        if response.status_code != 200:
            print(f"无法访问视频页面，状态码: {response.status_code}")
            continue
            
        # 在页面中查找视频信息
        # Bilibili的视频信息通常在<script>标签中的window.__playinfo__变量里
        
        # 查找视频播放信息
        playinfo_match = re.search(r'window\.__playinfo__=({.*?})</script>', response.text)
        if not playinfo_match:
            # 尝试另一种匹配方式
            playinfo_match = re.search(r'window\.__playinfo__=({.*?})(?:;|</script>)', response.text)
            
        if not playinfo_match:
            print("未找到视频播放信息")
            continue
            
        # 清理匹配到的JSON字符串
        playinfo_json = playinfo_match.group(1)
        # 移除可能的HTML实体
        playinfo_json = playinfo_json.replace('&quot;', '"')
        
        try:
            playinfo = json.loads(playinfo_json)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            continue
        
        # 提取视频URL
        video_data = playinfo.get('data', {})
        dash_data = video_data.get('dash', {})
        video_streams = dash_data.get('video', [])
        
        if not video_streams:
            # 尝试另一种结构
            video_streams = playinfo.get('dash', {}).get('video', [])
            
        if not video_streams:
            print("未找到视频流")
            continue
            
        # 选择第一个视频流（通常是最高质量）
        video_stream = video_streams[0]
        video_download_url = video_stream.get('baseUrl', '') or video_stream.get('url', '')
        
        if not video_download_url:
            print("未找到视频下载URL")
            continue
            
        # 更新下载头信息
        download_headers = headers.copy()
        download_headers['Referer'] = video_url
        
        print(f"正在下载视频: {safe_title}")
        print(f"视频下载URL: {video_download_url}")
        
        # 下载视频
        video_response = requests.get(video_download_url, headers=download_headers, stream=True)
        if video_response.status_code == 200:
            with open(video_file_path, 'wb') as f:
                for chunk in video_response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
            print(f"视频 {safe_title} 下载完成!")
            count += 1
        else:
            print(f"视频下载失败，状态码: {video_response.status_code}")
            
    except Exception as e:
        print(f"处理视频 {video_title} 时发生错误: {e}")
    
    # 添加延迟避免请求过于频繁
    time.sleep(2)

print(f"共下载了 {count} 个视频，总共有 {len(test_indices)} 个")