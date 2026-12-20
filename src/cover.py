"""Export the title card from an actual production frame; no external imagery."""
import cv2
from editor import ROOT,OUT,grade
def save():
    n=36
    file=ROOT/f'build/frames/{n:04d}.png'
    pic=cv2.imread(str(file),cv2.IMREAD_UNCHANGED)
    if pic is None or pic.shape!=(1080,1920,3):raise ValueError(str(file))
    poster=grade(pic,n)
    assert cv2.imwrite(str(OUT/'封面.jpg'),poster,[cv2.IMWRITE_JPEG_QUALITY,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__=='__main__':save()
