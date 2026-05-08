import os

def delete_vis_images(folder_path):
    # 1. 定义你要处理的图片格式（全小写）
    image_exts = ('.jpg', '.jpeg', '.png', '.bmp','.png','.PNG','.JPG','.JPEG','.BMP')
    deleted_count = 0

    print(f"开始扫描并清理目录: {folder_path}")
    
    # 2. 遍历所有子文件夹和文件
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            # 将 "test_vis.jpg" 拆分成 "test_vis" 和 ".jpg"
            name, ext = os.path.splitext(file)
            
            # 3. 核心判断：是图片，且名字以 '_vis' 结尾
            if ext.lower() in image_exts and name.endswith('_vis'):
                file_path = os.path.join(root, file)
                
                # 4. 执行删除操作并捕获可能的权限报错
                try:
                    os.remove(file_path)
                    print(f"已删除: {file_path}")
                    deleted_count += 1
                except Exception as e:
                    print(f"⚠️ 删除失败 {file_path}: {e}")
                    
    print(f"清理完成！共删除了 {deleted_count} 张 _vis 图片。")

# 使用示例
folder_to_clean = "/mnt/sda/zhushihao/learning/peidian/hunhec/sub/h"
delete_vis_images(folder_to_clean)