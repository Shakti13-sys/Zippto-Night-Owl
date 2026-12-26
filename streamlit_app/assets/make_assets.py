"""Cut the owl and clean city plates out of the reference artwork.  python make_assets.py <reference.png>
Needs opencv-python-headless (asset preparation only)."""
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
img = cv2.resize(cv2.imread(sys.argv[1]), (1672, 941))
banner = img[0:284].copy()

# Owl: GrabCut inside a box, seeded with a rough outline of wings and body.
roi = banner[20:245, 480:1180].copy()
mask = np.full(roi.shape[:2], cv2.GC_PR_BGD, np.uint8)
outline = np.array([[10, 45], [140, 15], [260, 55], [320, 60], [400, 62], [450, 55], [560, 15], [690, 20], [640, 90], [520, 135],
                    [420, 150], [400, 205], [350, 215], [300, 200], [280, 150], [190, 140], [80, 100]], np.int32)
cv2.fillPoly(mask, [outline], cv2.GC_PR_FGD)
cv2.ellipse(mask, (362, 115), (45, 60), 0, 0, 360, cv2.GC_FGD, -1)
cv2.grabCut(roi, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
alpha = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
_, lab, stat, _ = cv2.connectedComponentsWithStats(alpha)
alpha = np.where(lab == 1 + stat[1:, cv2.CC_STAT_AREA].argmax(), 255, 0).astype(np.uint8)   # drop specks
alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
cv2.imwrite(str(HERE / "owl.png"), np.dstack([roi, alpha]))

# Night plate: remove the owl and the painted logo so both can be animated or typeset.
hole = np.zeros(banner.shape[:2], np.uint8)
hole[20:245, 480:1180] = cv2.dilate(alpha, np.ones((11, 11), np.uint8))
hole[45:265, 180:470] = 255
# Sky behind the owl and logo: blend row by row between the clean pixels either side, then restore the moon.
plate = banner.astype(float)
for y in range(plate.shape[0]):
    xs = np.flatnonzero(hole[y])
    for run in np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1) if len(xs) else []:
        l, r = max(run[0] - 12, 0), min(run[-1] + 12, plate.shape[1] - 1)
        t = np.linspace(0, 1, len(run))[:, None]
        plate[y, run] = plate[y, l] * (1 - t) + plate[y, r] * t
soft = cv2.GaussianBlur(plate, (31, 31), 0)
plate = np.where(hole[..., None] > 0, soft, plate)
yy, xx = np.mgrid[0:284, 0:1672]
moon = (xx - 979) ** 2 + (yy - 14) ** 2 <= 56 ** 2
covered = np.zeros(hole.shape, bool)
covered[20:245, 480:1180] = cv2.dilate(alpha, np.ones((5, 5), np.uint8)) > 0
plate[moon & ~covered] = banner[moon & ~covered]
plate[moon & covered] = banner[np.clip(28 - yy, 0, 283), xx][moon & covered]
cv2.imwrite(str(HERE / "city-dark.jpg"), plate.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])

# Sunrise plate: the strip above the light-theme cards, without its title and buttons.
day = img[738:828, 620:1672].copy()
hole = np.zeros(day.shape[:2], np.uint8)
hole[14:62, 590:1048] = 255
hole[55:90, 0:60] = 255
cv2.imwrite(str(HERE / "city-light.jpg"), cv2.inpaint(day, hole, 7, cv2.INPAINT_TELEA), [cv2.IMWRITE_JPEG_QUALITY, 90])
