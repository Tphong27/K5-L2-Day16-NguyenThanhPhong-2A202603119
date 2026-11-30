import hashlib
import zipfile
import urllib.request
import shutil
from pathlib import Path

# ============ CẤU HÌNH ============
TARGET_DIR = Path(__file__).resolve().parent
DOWNLOAD_URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/kitti.zip"
ZIP_NAME = "kitti.zip"
NUM_IMAGES = 120
EXPECTED_ZIP_SHA256 = "1ab901eec94c6bb53182330aa8b3eaed92bc1df4c55a06b3abd8b8a2eca3b8f7"
# ==================================

def download_file(url, dest):
    print(f"Đang tải {url} ...")
    urllib.request.urlretrieve(url, dest)
    print(f"Tải xong: {dest}")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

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

    actual_hash = sha256(zip_path)
    if actual_hash != EXPECTED_ZIP_SHA256:
        raise ValueError(
            f"SHA-256 của {zip_path} không khớp bản đã dùng cho PoC: {actual_hash}. "
            "Kiểm tra nguồn tải hoặc phiên bản dữ liệu."
        )

    # 2. Giải nén
    if not extract_dir.exists():
        print("Đang giải nén...")
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(extract_dir)
        print("Giải nén xong.")
    else:
        print("Thư mục đã giải nén trước đó, bỏ qua.")

    # 3. Tìm thư mục chứa ảnh train
    train_dir = extract_dir / "images" / "train"
    if not train_dir.exists():
        train_dir = extract_dir / "kitti" / "images" / "train"
    if not train_dir.is_dir():
        raise FileNotFoundError("Không tìm thấy thư mục images/train trong gói KITTI")
    dataset_root = train_dir.parent.parent
    label_dir = dataset_root / "labels" / "train"

    # 4. Lấy danh sách ảnh đã sắp xếp
    images = sorted([p for p in train_dir.iterdir() if p.suffix.lower() in {'.png', '.jpg', '.jpeg'}])
    print(f"Tìm thấy {len(images)} ảnh trong train.")

    if len(images) < NUM_IMAGES:
        raise ValueError(f"Không đủ ảnh. Chỉ có {len(images)} ảnh.")

    # 5. Chọn 120 ảnh đầu theo tên; ID gần nhau không chứng minh cùng cảnh.
    selected = images[:NUM_IMAGES]
    missing_labels = [img.stem for img in selected if not (label_dir / f"{img.stem}.txt").is_file()]
    if missing_labels:
        raise FileNotFoundError(f"Thiếu nhãn YOLO cho ảnh: {', '.join(missing_labels[:10])}")

    # 6. Copy vào thư mục cuối cùng
    final_dir.mkdir(exist_ok=True)
    expected_names = {img.name for img in selected}
    extra_names = {img.name for img in final_dir.glob("*.png")} - expected_names
    if extra_names:
        raise ValueError(
            "images_selected chứa ảnh PNG ngoài tập 120 ảnh đã chốt: "
            + ", ".join(sorted(extra_names)[:10])
        )
    for img in selected:
        shutil.copy2(img, final_dir / img.name)

    print(f"\nHoàn tất!")
    print(f"Đã copy {len(selected)} ảnh vào: {final_dir}")
    print(f"Ảnh đầu: {selected[0].name}")
    print(f"Ảnh cuối: {selected[-1].name}")

if __name__ == "__main__":
    main()
