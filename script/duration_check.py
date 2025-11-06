from moviepy import VideoFileClip

clip = VideoFileClip("../shared_data/time_out.mp4")
print("Duración en segundos time_out:", clip.duration)

clip = VideoFileClip("../shared_data/notime_out.mp4")
print("Duración en segundos notime_out:", clip.duration)