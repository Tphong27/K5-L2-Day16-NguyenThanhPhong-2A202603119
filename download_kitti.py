import os
import zipfile
import urllib.request
import shutil
from pathlib import Path

# ============ CẤU HÌNH ============
TARGET_DIR = Path(__file__).resolve().parent
DOWNLOAD_URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/kitti.zip"
ZIP_NAME = "kitti.zip"
NUM_IMAGES = 120
# ==================================

def download_file(url, dest):
    print(f"Đang tải {url} ...")
    urllib.request.urlretrieve(url, dest)
    print(f"Tải xong: {dest}")

def main():
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = TARGET_DIR / ZIP_NAME
    extract_dir = TARGET_DIR / "kitti_full"
    final_dir = TARGET_DIR / "images_selected"

    # 1. Tải zip nếu chưa có
    if not zip_path.exists():
        download_file(DOWNLOAD_URL, zip_path)
    else:
        print("File zip đã tồn tại, bỏ qua bước tải.")

    # 2. Giải nén
    if not extract_dir.exists():
        print("Đang giải nén...")
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(extract_dir)
        print("Giải nén xong.")
    else:
        print("Thư mục đã giải nén trước đó, bỏ qua.")

    # 3. Tìm thư mục chứa ảnh train
    train_dir = extract_dir / "kitti" / "images" / "train"
    if not train_dir.exists():
        possible = list(extract_dir.rglob("images/train"))
        if possible:
            train_dir = possible[0]
        else:
            raise FileNotFoundError("Không tìm thấy thư mục images/train")

    # 4. Lấy danh sách ảnh đã sắp xếp
    images = sorted([p for p in train_dir.iterdir() if p.suffix.lower() in {'.png', '.jpg', '.jpeg'}])
    print(f"Tìm thấy {len(images)} ảnh trong train.")

    if len(images) < NUM_IMAGES:
        raise ValueError(f"Không đủ ảnh. Chỉ có {len(images)} ảnh.")

    # 5. Chọn 120 ảnh liên tiếp
    selected = images[:NUM_IMAGES]

    # 6. Copy vào thư mục cuối cùng
    final_dir.mkdir(exist_ok=True)
    for img in selected:
        shutil.copy2(img, final_dir / img.name)

    print(f"\nHoàn tất!")
    print(f"Đã copy {len(selected)} ảnh vào: {final_dir}")
    print(f"Ảnh đầu: {selected[0].name}")
    print(f"Ảnh cuối: {selected[-1].name}")

if __name__ == "__main__":
    main()
