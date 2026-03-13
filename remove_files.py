import os
import shutil

def remove_files(error_list,normal_list):
    normal_dir = './kuaishou_video/normal/'
    error_dir = './kuaishou_video/error/'

    if not os.path.exists(normal_dir):
        os.makedirs(normal_dir)
    if not os.path.exists(error_dir):
        os.makedirs(error_dir)

    for video_id in normal_list:
        source_file = f"./kuaishou_video/downloads/{video_id}.mp4"
        target_file = os.path.join(normal_dir, os.path.basename(source_file))
        try:
            shutil.move(source_file, target_file)
        except Exception as e:
            print(f"{video_id}.mp4移动时出错：{e}")

    for video_id in error_list:
        source_file = f"./kuaishou_video/downloads/{video_id}.mp4"
        target_file = os.path.join(error_dir, os.path.basename(source_file))
        try:
            shutil.move(source_file, target_file)
        except Exception as e:
            print(f"{video_id}.mp4移动时出错：{e}")



if __name__ == '__main__':
    remove_files(["3xebfe7bvs85ccs"],["3x8pcepj7xmri29"])

