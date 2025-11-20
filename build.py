import os
import platform
import shutil
import zipfile
import sys

# 检查是否为 Linux
if platform.system() != "Linux":
    print("此脚本仅支持在 Linux 上运行打包。")
    sys.exit(1)

local = os.getcwd()
ZIP_NAME = "TIK-Payload-linux.zip"

# ==============================
# Step 1: 用 PyInstaller 打包 main.py
# ==============================
try:
    import PyInstaller.__main__
except ImportError:
    print("错误：请先安装 PyInstaller: pip install pyinstaller")
    sys.exit(1)

print("📦 正在打包 main.py ...")
PyInstaller.__main__.run([
    '-F',                     # 单文件
    'main.py',                # 入口文件
    '--name=main',            # 输出名为 main
    '--clean',
    '--exclude-module=numpy'  # 减小体积（按需）
])

# ==============================
# Step 2: 移动可执行文件到根目录
# ==============================
dist_exe = os.path.join(local, "dist", "main")
if os.path.exists(dist_exe):
    target = os.path.join(local, "main")
    if os.path.exists(target):
        os.remove(target)
    shutil.move(dist_exe, target)
    print("✅ 已生成可执行文件: ./main")
else:
    print("❌ 打包失败：未找到 dist/main")
    sys.exit(1)

# ==============================
# Step 3: 给 bin/ 下的文件加权限
# ==============================
bin_dir = os.path.join(local, "bin")
if os.path.exists(bin_dir):
    for item in os.listdir(bin_dir):
        item_path = os.path.join(bin_dir, item)
        if os.path.isfile(item_path):
            # 给所有 bin/ 下的文件加可执行权限（通常 delta_generator 需要）
            os.chmod(item_path, 0o755)
            print(f"🔧 chmod +x: {item_path}")
else:
    print("⚠️ 警告：bin/ 目录不存在！")

# ==============================
# Step 4: 打 zip 包
# ==============================
def make_zip():
    zip_path = os.path.join(local, ZIP_NAME)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED,compresslevel=9) as zf:
        # 添加 main 可执行文件
        if os.path.exists("main"):
            zf.write("main", "main")
            print("➕ 添加: main")
        else:
            print("❌ 错误：main 可执行文件不存在")
            return

        # 添加整个 bin/ 目录
        if os.path.exists("bin"):
            for root, _, files in os.walk("bin"):
                for f in files:
                    file_path = os.path.join(root, f)
                    arcname = os.path.relpath(file_path, local)
                    zf.write(file_path, arcname)
                    print(f"➕ 添加: {arcname}")
        else:
            print("⚠️ 警告：bin/ 目录不存在，跳过")

    print(f"\n🎉 打包成功！输出文件: {zip_path}")

# 清理 PyInstaller 临时文件（可选）
shutil.rmtree("build", ignore_errors=True)
if os.path.exists("main.spec"):
    os.remove("main.spec")

# 执行打包
make_zip()