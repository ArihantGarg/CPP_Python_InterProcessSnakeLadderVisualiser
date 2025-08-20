import cv2
import os
import re

def natural_sort_key(s):
    """Sort filenames like board_001.png, board_002.png ... numerically."""
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', s)]

def make_video(image_folder="images", output="gameplay.mp4", fps=1):
    # Collect all PNG files
    images = [img for img in os.listdir(image_folder) if img.endswith(".png")]
    if not images:
        print("No images found in", image_folder)
        return

    images.sort(key=natural_sort_key)

    # Read first image for dimensions
    first_frame = cv2.imread(os.path.join(image_folder, images[0]))
    height, width, layers = first_frame.shape

    # Define video codec and writer
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    video = cv2.VideoWriter(output, fourcc, fps, (width, height))

    for img in images:
        frame = cv2.imread(os.path.join(image_folder, img))
        video.write(frame)

    video.release()
    print(f"Video saved as {output}")

if __name__ == "__main__":
    make_video()
