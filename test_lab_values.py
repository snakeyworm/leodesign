import cv2
import numpy as np

img_path = "/home/snakeyworm/leodesign/data/images/anime_swords_and_weapons_20251120_224209_0.png"
img = cv2.imread(img_path)

# Convert to LAB
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)

# Sample background pixels (corners should be magenta)
h, w = img.shape[:2]
samples = []

# Top-left corner
samples.append(lab[10, 10])
# Top-right corner
samples.append(lab[10, w-10])
# Bottom-left corner
samples.append(lab[h-10, 10])
# Bottom-right corner
samples.append(lab[h-10, w-10])
# Center-top
samples.append(lab[10, w//2])

# Also sample pink outline - look at edge of a sword
# Sample near sword outline where pink might be
samples.append(lab[100, 150])  # Near first sword
samples.append(lab[100, 151])
samples.append(lab[100, 152])

print("LAB values of magenta background samples:")
for i, sample in enumerate(samples[:5]):
    print(f"Sample {i+1}: L={sample[0]}, A={sample[1]}, B={sample[2]}")

print("\nLAB values near sword edges (potential pink outline):")
for i, sample in enumerate(samples[5:]):
    print(f"Edge sample {i+1}: L={sample[0]}, A={sample[1]}, B={sample[2]}")

# Get overall range of background
magenta_pixels = []
for y in range(0, h, 50):
    for x in range(0, w, 50):
        pixel = lab[y, x]
        # Check if it looks like magenta (high B value for blue, high A for red)
        if pixel[1] > 180:  # High A (red/magenta)
            magenta_pixels.append(pixel)

if magenta_pixels:
    magenta_pixels = np.array(magenta_pixels)
    print(f"\nMagenta background range:")
    print(f"L: {magenta_pixels[:, 0].min()}-{magenta_pixels[:, 0].max()}")
    print(f"A: {magenta_pixels[:, 1].min()}-{magenta_pixels[:, 1].max()}")
    print(f"B: {magenta_pixels[:, 2].min()}-{magenta_pixels[:, 2].max()}")

# Also check pure magenta RGB(255,0,255)
pure_magenta_bgr = np.uint8([[[255, 0, 255]]])
pure_magenta_lab = cv2.cvtColor(pure_magenta_bgr, cv2.COLOR_BGR2LAB)
print(f"\nPure RGB(255,0,255) in LAB: L={pure_magenta_lab[0,0,0]}, A={pure_magenta_lab[0,0,1]}, B={pure_magenta_lab[0,0,2]}")
