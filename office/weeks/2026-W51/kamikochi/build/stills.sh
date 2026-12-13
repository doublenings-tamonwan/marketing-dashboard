V="fps=30,format=yuv420p,setsar=1"
st(){ # name img dur zexpr cx cy  (cx,cy = focus 0..1)
  F=$(echo "$3*30" | bc | cut -d. -f1)
  ffmpeg -v error -y -loop 1 -i $2 -f lavfi -t $3 -i anullsrc=r=48000:cl=stereo -vf "scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,zoompan=z='$4':x='iw*$5-iw/zoom/2':y='ih*$6-ih/zoom/2':d=$F:s=1080x1920:fps=30,$V" -frames:v $F -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le -shortest seg/$1.mov; }
st s03 src/037.jpg 0.8 "if(lt(on,5),1.20-0.04*on,1.0+0.004*(on-5))" 0.5 0.45
st s06 src/055.jpg 0.6 "1.0+0.006*on" 0.5 0.45
st s10a up/004.png 1.3 "1.0+0.002*on" 0.5 0.55
st s10b up/071.png 1.3 "if(lt(on,5),1.12-0.024*on,1.0+0.002*(on-5))" 0.5 0.5
st s13 src/074.jpg 2.6 "1.0+0.0008*on" 0.5 0.5
