import os
from datetime import datetime

def record_video_id_to_log(video_list,file_path,label):
    now = datetime.now()
    time_str = now.strftime("%Y-%m-%d-%H_%M_%S")
    if len(video_list) != 0:
        if not os.path.exists(file_path):
            os.makedirs(file_path)
        with open(f'{file_path}/video_id_records_{label}_{time_str}.txt', 'w') as file:
            for item in video_list:
                file.write(item + '\n')