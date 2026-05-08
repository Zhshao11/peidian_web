from PIL import Image
import piexif

def get_decimal_from_dms(dms, ref):
    degrees, minutes, seconds = dms
    decimal = degrees[0] / degrees[1] + minutes[0] / (minutes[1] * 60) + seconds[0] / (seconds[1] * 3600)
    if ref in ['S', 'W']:
        decimal = -decimal
    return decimal

def extract_gps_info(image_path):
    img = Image.open(image_path)
    exif_dict = piexif.load(img.info['exif'])

    gps_info = exif_dict.get("GPS", {})
    if not gps_info:
        print("没有 GPS 信息")
        return None

    lat = get_decimal_from_dms(gps_info[piexif.GPSIFD.GPSLatitude], gps_info[piexif.GPSIFD.GPSLatitudeRef].decode())
    lon = get_decimal_from_dms(gps_info[piexif.GPSIFD.GPSLongitude], gps_info[piexif.GPSIFD.GPSLongitudeRef].decode())

    print(f"纬度 (Latitude): {lat}")
    print(f"经度 (Longitude): {lon}")
    return lat, lon

# 示例
extract_gps_info("/mnt/sda/Datasets/source/2.6/01__DJI_20240115162450_0140_T.JPG")
