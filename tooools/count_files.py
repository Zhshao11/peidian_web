import os

folder_path = '/mnt/sda/zhushihao/learning/peidian/配电图片（homo）'
image_extensions = ('.JPG','.jpg','.png','.PNG')

image_count = 0
for root, dirs, files in os.walk(folder_path):
    for file in files:
        if file.endswith(image_extensions):
            image_count += 1

print(f"图片数量为: {image_count}")

