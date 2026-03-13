import os
import cv2

def is_video_file_normal(video_path):
    # 判断文件是否存在
    if not os.path.exists(video_path):
        return "文件不存在"

    # 检查文件扩展名
    valid_extensions = ('.mp4', '.avi', '.mkv', '.mov')
    if not video_path.endswith(valid_extensions):
        return "文件格式不支持"

    # 尝试打开视频文件
    cap = cv2.VideoCapture(video_path)

    # 判断视频是否正常打开
    if not cap.isOpened():
        return "无法打开视频文件"

    # 检查视频的帧数和宽高
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if frame_count == 0 or width == 0 or height == 0:
        return "视频文件损坏，无法读取帧信息"

    cap.release()
    return "视频文件正常"


def check_is_normal(video_file_path):
    # 使用示例
    video_file_path = os.path.realpath(video_file_path)
    result = is_video_file_normal(video_file_path)
    if result == "视频文件正常":
        return True
    else:
        return False

def filter_error_video(video_id_list):
    error_list = []
    for video_id in video_id_list:
        try:
            video_file_path_all = f"./kuaishou_video/downloads/{video_id}.mp4"
            video_file_path_normal = f"./kuaishou_video/normal/{video_id}.mp4"
            video_file_path_error = f"./kuaishou_video/error/{video_id}.mp4"
            if os.path.exists(video_file_path_all):
                is_normal_path_All = check_is_normal(video_file_path_all)
                if not is_normal_path_All:
                    error_list.append(video_id)
            elif os.path.exists(video_file_path_normal):
                is_normal_normal = check_is_normal(video_file_path_normal)
                if not is_normal_normal:
                    error_list.append(video_id)
            elif os.path.exists(video_file_path_error):
                is_normal_error = check_is_normal(video_file_path_error)
                if not is_normal_error:
                    error_list.append(video_id)
        except Exception as e:
            # 报错的也加进去
            error_list.append(video_id)

    # 过滤
    normal_list = [item for item in video_id_list if item not in error_list]
    return error_list,normal_list

if __name__ == '__main__':
    error_list,normal_list = filter_error_video(['3xds82253dwd92a', '3x99a85mtqxyxn9', '3x8pcepj7xmri29', '3xebfe7bvs85ccs', '3xrme9ge8mp7wba', '3xf8nc99fxhzbdg', '3x8qrdsknnigppi', '3xvs7ykwp9h6wz9', '3xtxk76buxe738a', '3x66apq3wqr8iw2', '3xf4nmzdt69ef2w'])
    print(error_list,normal_list)