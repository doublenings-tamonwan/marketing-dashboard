V="fps=30,format=yuv420p,setsar=1"
st(){ # name img dur zexpr fx cx cy
  F=$(echo "$3*30" | bc | cut -d. -f1)
  ffmpeg -v error -y -loop 1 -i $2 -f lavfi -t $3 -i anullsrc=r=48000:cl=stereo -vf "scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840:(iw-2160)*$5:0,zoompan=z='$4':x='iw*$6-iw/zoom/2':y='ih*$7-ih/zoom/2':d=$F:s=1080x1920:fps=30,$V" -frames:v $F -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le -shortest seg/$1.mov; }
st s03 fx_8362.jpg 0.8 "if(lt(on,5),1.32-0.04*on,1.12+0.004*(on-5))" 0.55 0.5 0.5
st s10a fx_8482.jpg 1.3 "1.18+0.002*on" 0.3 0.5 0.55
st s10b fx_8508.jpg 1.3 "if(lt(on,5),1.30-0.024*on,1.18+0.002*(on-5))" 0.6 0.5 0.55
st s13 fx_8359.jpg 2.6 "1.10+0.0008*on" 0.55 0.5 0.5
