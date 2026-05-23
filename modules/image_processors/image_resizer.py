from PIL import Image
import os

# --- CONFIG ---
input_path = "/home/mtx/repos/c-projects/apps/music_apps/files_music/FutureSynth_RhythmsOrig.png"
output_png = "/home/mtx/repos/c-projects/apps/music_apps/files_music/FutureSynth_Rhythms.png"
target_size_mb = 2.0  # target file size in MB

# --- HELPER ---
def get_size_mb(path):
    return os.path.getsize(path) / (1024 * 1024)

# --- STEP 1: Try optimized PNG ---
img = Image.open(input_path)
img.save(output_png, optimize=True)
size = get_size_mb(output_png)

# --- STEP 2: If too big, resize iteratively ---
scale = 0.95
img_resized = img
while size > target_size_mb and scale > 0.5:
    width, height = img.size
    img_resized = img.resize((int(width*scale), int(height*scale)), Image.LANCZOS)
    img_resized.save(output_png, optimize=True)
    size = get_size_mb(output_png)
    scale -= 0.05

# --- STEP 3: If still too big, convert to 8-bit palette PNG ---
if size > target_size_mb:
    img_8bit = img_resized.convert("P", palette=Image.ADAPTIVE)
    img_8bit.save(output_png, optimize=True)
    size = get_size_mb(output_png)

print(f"Saved as PNG: {output_png}, size: {size:.2f} MB")