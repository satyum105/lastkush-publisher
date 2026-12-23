import sys; sys.path.insert(0, "studio")
from kit import *; import cv2
mod = sys.argv[1]; S = __import__(mod).SCENES; ims = []
for i, (f, b) in enumerate(S):
    still(mod, i, b * BEAT - .05, "out/s.png"); ims.append(cv2.resize(cv2.imread("out/s.png"), (540, 960), interpolation=cv2.INTER_AREA))
still(mod, 0, 0, "out/s.png"); ims.append(cv2.resize(cv2.imread("out/s.png"), (540, 960))); still(mod, 1, 1.0, "out/s.png"); ims.append(cv2.resize(cv2.imread("out/s.png"), (540, 960)))
cv2.imwrite(f"out/{mod}_sheet.jpg", np.vstack([np.hstack(ims[:4]), np.hstack(ims[4:8])]))
