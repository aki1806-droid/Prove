"""Segue il movimento di camera di una clip (similitudine: scala, rotazione, spostamento) rispetto al primo fotogramma,
nel formato 1080x1920 (scale=1098:1920,crop=1080:1920). python3 traccia.py clip.mp4 uscita.json"""
import sys, json, subprocess, numpy as np, cv2
f, out = sys.argv[1:3]
W, H = 1080, 1920
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=1098:1920,crop=1080:1920,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
orb = cv2.ORB_create(3000)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
A = np.eye(3); res = [A[:2].tolist()]
kp0, d0 = orb.detectAndCompute(fr[0], None)
for i in range(1, len(fr)):
    kp1, d1 = orb.detectAndCompute(fr[i], None)
    m = bf.match(d0, d1)
    p0 = np.float32([kp0[x.queryIdx].pt for x in m]); p1 = np.float32([kp1[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None: M = np.float32([[1, 0, 0], [0, 1, 0]])
    A = np.vstack([M, [0, 0, 1]]) @ A
    res.append(A[:2].tolist()); kp0, d0 = kp1, d1
json.dump(res, open(out, 'w'))
s = [np.hypot(a[0][0], a[1][0]) for a in res]
print(len(res), 'scala finale', round(s[-1], 3), 'a metà', round(s[len(s) // 2], 3))
