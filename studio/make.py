import sys; sys.path.insert(0, "studio")
import kit
if __name__ == "__main__":
    R = {"r01": ("r01_do_maalik", 43.65, 1), "r02": ("r02_royalty", 48.99, 2), "r03": ("r03_150_million", 46.25, 3), "r04": ("r04_views_ya_crowd", 41.2, 4)}
    for k in sys.argv[1:] or R: kit.render(R[k][0], f"media/{R[k][0]}.mp4", root=R[k][1], seed=R[k][2])
