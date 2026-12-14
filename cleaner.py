#!/usr/bin/env python3
"""
Ubuntu Cleaner سبک - ابزار پاکسازی امن برای سیستم‌های ضعیف
"""

import os
import subprocess
import sys
import argparse
from pathlib import Path

def get_size(path):
    """محاسبه حجم یک مسیر (فایل یا پوشه) به مگابایت"""
    total = 0
    try:
        if os.path.isfile(path):
            return os.path.getsize(path)
        for entry in os.scandir(path):
            if entry.is_file(follow_symlinks=False):
                total += entry.stat().st_size
            elif entry.is_dir(follow_symlinks=False):
                total += get_size(entry.path)
    except (PermissionError, FileNotFoundError, OSError):
        pass
    return total

def format_size(bytes_size):
    """تبدیل بایت به فرمت خوانا"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"

def scan_apt_cache():
    """اسکن کش APT"""
    cache_dir = Path("/var/cache/apt/archives")
    if not cache_dir.exists():
        return None
    size = get_size(str(cache_dir))
    return {
        "name": "کش پکیج‌های APT (قابل دانلود مجدد)",
        "path": str(cache_dir),
        "size": size,
        "cmd": ["sudo", "apt", "clean"],
        "safe": True
    }

def scan_thumbnails():
    """اسکن کش Thumbnailها"""
    thumb_dir = Path.home() / ".cache" / "thumbnails"
    if not thumb_dir.exists():
        return None
    size = get_size(str(thumb_dir))
    return {
        "name": "کش Thumbnailها (خودکار بازسازی می‌شود)",
        "path": str(thumb_dir),
        "size": size,
        "cmd": ["rm", "-rf", str(thumb_dir) + "/*"],
        "safe": True
    }

def scan_old_logs():
    """اسکن لاگ‌های قدیمی سیستم (قدیمی‌تر از ۷ روز)"""
    log_dir = Path("/var/log")
    if not log_dir.exists():
        return None
    
    total_size = 0
    files_to_remove = []
    try:
        for entry in log_dir.rglob("*.log"):
            if entry.is_file():
                # بررسی تاریخ آخرین تغییر (قدیمی‌تر از ۷ روز)
                mtime = entry.stat().st_mtime
                if (os.path.getmtime(entry) < (os.path.getmtime(entry) - 7 * 86400)):
                    total_size += entry.stat().st_size
                    files_to_remove.append(str(entry))
    except (PermissionError, OSError):
        pass
    
    if total_size == 0:
        return None
    
    return {
        "name": f"لاگ‌های قدیمی سیستم ({len(files_to_remove)} فایل)",
        "path": str(log_dir),
        "size": total_size,
        "cmd": ["sudo", "find", str(log_dir), "-name", "*.log", "-mtime", "+7", "-delete"],
        "safe": True
    }

def main():
    parser = argparse.ArgumentParser(description="پاکسازی سبک و امن برای اوبونتو")
    parser.add_argument("--clean", action="store_true", help="اجرای واقعی پاکسازی (پیش‌فرض فقط نمایش است)")
    args = parser.parse_args()

    print("🔍 در حال اسکن سیستم...\n")

    items = []
    scanners = [scan_apt_cache, scan_thumbnails, scan_old_logs]
    
    for scanner in scanners:
        result = scanner()
        if result and result["size"] > 0:
            items.append(result)

    if not items:
        print("✨ سیستم تمیز است! چیزی برای پاک کردن پیدا نشد.")
        return

    total_size = sum(item["size"] for item in items)

    # نمایش گزارش
    print("=" * 60)
    print(f"{'ردیف':<5} {'توضیح':<35} {'حجم':<10}")
    print("=" * 60)
    for i, item in enumerate(items, 1):
        print(f"{i:<5} {item['name']:<35} {format_size(item['size']):<10}")
    print("=" * 60)
    print(f"مجموع فضای قابل آزادسازی: {format_size(total_size)}")
    print("=" * 60)

    if not args.clean:
        print("\n💡 این یک پیش‌نمایش بود. برای اجرای واقعی از --clean استفاده کن.")
        print("   مثال: python3 cleaner.py --clean")
        return

    # اجرای پاکسازی
    confirm = input("\n⚠️  آیا از پاک کردن موارد بالا مطمئنی؟ (yes/no): ")
    if confirm.lower() != "yes":
        print("لغو شد.")
        return

    print("\n🧹 در حال پاکسازی...\n")
    for item in items:
        print(f"  → {item['name']}...", end=" ", flush=True)
        try:
            if item["cmd"][0] == "sudo":
                # برای دستورات sudo از shell استفاده می‌کنیم
                subprocess.run(" ".join(item["cmd"]), shell=True, check=True)
            else:
                subprocess.run(item["cmd"], shell=True, check=True)
            print("✅")
        except subprocess.CalledProcessError as e:
            print(f"❌ خطا: {e}")

    print("\n✨ پاکسازی کامل شد!")

if __name__ == "__main__":
    main()#!/usr/bin/env python3
"""
Ubuntu Cleaner سبک - ابزار پاکسازی امن برای سیستم‌های ضعیف
"""

import os
import subprocess
import sys
import argparse
from pathlib import Path

def get_size(path):
    """محاسبه حجم یک مسیر (فایل یا پوشه) به مگابایت"""
    total = 0
    try:
        if os.path.isfile(path):
            return os.path.getsize(path)
        for entry in os.scandir(path):
            if entry.is_file(follow_symlinks=False):
                total += entry.stat().st_size
            elif entry.is_dir(follow_symlinks=False):
                total += get_size(entry.path)
    except (PermissionError, FileNotFoundError, OSError):
        pass
    return total

def format_size(bytes_size):
    """تبدیل بایت به فرمت خوانا"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB"

def scan_apt_cache():
    """اسکن کش APT"""
    cache_dir = Path("/var/cache/apt/archives")
    if not cache_dir.exists():
        return None
    size = get_size(str(cache_dir))
    return {
        "name": "کش پکیج‌های APT (قابل دانلود مجدد)",
        "path": str(cache_dir),
        "size": size,
        "cmd": ["sudo", "apt", "clean"],
        "safe": True
    }

def scan_thumbnails():
    """اسکن کش Thumbnailها"""
    thumb_dir = Path.home() / ".cache" / "thumbnails"
    if not thumb_dir.exists():
        return None
    size = get_size(str(thumb_dir))
    return {
        "name": "کش Thumbnailها (خودکار بازسازی می‌شود)",
        "path": str(thumb_dir),
        "size": size,
        "cmd": ["rm", "-rf", str(thumb_dir) + "/*"],
        "safe": True
    }

def scan_old_logs():
    """اسکن لاگ‌های قدیمی سیستم (قدیمی‌تر از ۷ روز)"""
    log_dir = Path("/var/log")
    if not log_dir.exists():
        return None
    
    total_size = 0
    files_to_remove = []
    try:
        for entry in log_dir.rglob("*.log"):
            if entry.is_file():
                # بررسی تاریخ آخرین تغییر (قدیمی‌تر از ۷ روز)
                mtime = entry.stat().st_mtime
                if (os.path.getmtime(entry) < (os.path.getmtime(entry) - 7 * 86400)):
                    total_size += entry.stat().st_size
                    files_to_remove.append(str(entry))
    except (PermissionError, OSError):
        pass
    
    if total_size == 0:
        return None
    
    return {
        "name": f"لاگ‌های قدیمی سیستم ({len(files_to_remove)} فایل)",
        "path": str(log_dir),
        "size": total_size,
        "cmd": ["sudo", "find", str(log_dir), "-name", "*.log", "-mtime", "+7", "-delete"],
        "safe": True
    }

def main():
    parser = argparse.ArgumentParser(description="پاکسازی سبک و امن برای اوبونتو")
    parser.add_argument("--clean", action="store_true", help="اجرای واقعی پاکسازی (پیش‌فرض فقط نمایش است)")
    args = parser.parse_args()

    print("🔍 در حال اسکن سیستم...\n")

    items = []
    scanners = [scan_apt_cache, scan_thumbnails, scan_old_logs]
    
    for scanner in scanners:
        result = scanner()
        if result and result["size"] > 0:
            items.append(result)

    if not items:
        print("✨ سیستم تمیز است! چیزی برای پاک کردن پیدا نشد.")
        return

    total_size = sum(item["size"] for item in items)

    # نمایش گزارش
    print("=" * 60)
    print(f"{'ردیف':<5} {'توضیح':<35} {'حجم':<10}")
    print("=" * 60)
    for i, item in enumerate(items, 1):
        print(f"{i:<5} {item['name']:<35} {format_size(item['size']):<10}")
    print("=" * 60)
    print(f"مجموع فضای قابل آزادسازی: {format_size(total_size)}")
    print("=" * 60)

    if not args.clean:
        print("\n💡 این یک پیش‌نمایش بود. برای اجرای واقعی از --clean استفاده کن.")
        print("   مثال: python3 cleaner.py --clean")
        return

    # اجرای پاکسازی
    confirm = input("\n⚠️  آیا از پاک کردن موارد بالا مطمئنی؟ (yes/no): ")
    if confirm.lower() != "yes":
        print("لغو شد.")
        return

    print("\n🧹 در حال پاکسازی...\n")
    for item in items:
        print(f"  → {item['name']}...", end=" ", flush=True)
        try:
            if item["cmd"][0] == "sudo":
                # برای دستورات sudo از shell استفاده می‌کنیم
                subprocess.run(" ".join(item["cmd"]), shell=True, check=True)
            else:
                subprocess.run(item["cmd"], shell=True, check=True)
            print("✅")
        except subprocess.CalledProcessError as e:
            print(f"❌ خطا: {e}")

    print("\n✨ پاکسازی کامل شد!")

if __name__ == "__main__":
    main()