import cv2
import numpy as np

img_path = "/home/snakeyworm/leodesign/data/images/anime_swords_and_weapons_20251120_224612_0.png"
img = cv2.imread(img_path)

# Test LAB detection
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
lower_magenta = np.array([95, 175, 105])
upper_magenta = np.array([150, 215, 135])
bg_mask_lab = cv2.inRange(lab, lower_magenta, upper_magenta)

# Test HSV detection (old method)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
lower_magenta_hsv = np.array([145, 100, 100])
upper_magenta_hsv = np.array([160, 255, 255])
bg_mask_hsv = cv2.inRange(hsv, lower_magenta_hsv, upper_magenta_hsv)

# Count magenta pixels detected
lab_count = np.count_nonzero(bg_mask_lab)
hsv_count = np.count_nonzero(bg_mask_hsv)
total_pixels = img.shape[0] * img.shape[1]

print(f"Total pixels: {total_pixels}")
print(f"LAB detected: {lab_count} ({100*lab_count/total_pixels:.1f}%)")
print(f"HSV detected: {hsv_count} ({100*hsv_count/total_pixels:.1f}%)")

# Check how many objects connected components finds
object_mask_lab = cv2.bitwise_not(bg_mask_lab)
num_labels_lab, _, stats_lab, _ = cv2.connectedComponentsWithStats(object_mask_lab, connectivity=8)

object_mask_hsv = cv2.bitwise_not(bg_mask_hsv)
num_labels_hsv, _, stats_hsv, _ = cv2.connectedComponentsWithStats(object_mask_hsv, connectivity=8)

print(f"\nLAB: {num_labels_lab-1} objects detected")
print(f"HSV: {num_labels_hsv-1} objects detected")

# Save masks for visual inspection
cv2.imwrite("/home/snakeyworm/leodesign/mask_lab.png", bg_mask_lab)
cv2.imwrite("/home/snakeyworm/leodesign/mask_hsv.png", bg_mask_hsv)
print("\nMasks saved to mask_lab.png and mask_hsv.png")
