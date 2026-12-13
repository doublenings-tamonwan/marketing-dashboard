V="scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1"
mk(){ ffmpeg -v error -y -ss $3 -i vid/IMG_$2.mov -t $4 -vf "$V" -af "aresample=48000,pan=stereo|c0=c0|c1=c1" -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le -ar 48000 seg10/$1.mov; }
VS="fps=30,format=yuv420p,setsar=1"
st(){ F=$(echo "$3*30/1" | bc); ffmpeg -v error -y -loop 1 -i $2 -f lavfi -t $3 -i anullsrc=r=48000:cl=stereo -vf "scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840:(iw-2160)*$5:0,zoompan=z='$4':x='iw*$6-iw/zoom/2':y='ih*$7-ih/zoom/2':d=$F:s=1080x1920:fps=30,$VS" -frames:v $F -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le -shortest seg10/$1.mov; }
cp seg/s01.mov seg10/a01.mov; cp seg/s02.mov seg10/a02.mov
st a03 fx_8362.jpg 1.5 "if(lt(on,5),1.32-0.04*on,1.12+0.003*(on-5))" 0.55 0.5 0.5
mk a04 8338 5.8 1.5
st a05 fx_8482.jpg 1.6 "1.18+0.002*on" 0.3 0.5 0.55
mk a06 8311 0.5 1.8
mk a07 8312 0.5 2.8
st a08 src/055.jpg 1.2 "1.05+0.003*on" 0.5 0.5 0.5
mk a09 8333 0.2 1.8
cp seg/s07.mov seg10/a10.mov
mk a11 8322 0.2 1.1
mk a12 8367 1.0 1.7
mk a13 8343 1.0 1.4
mk a14 8515 1.6 1.2
mk a15 8365 1.0 1.2
mk a16 5057 3.6 1.2
mk a17 8443 1.0 2.0
mk a18 8443 6.0 2.8
mk a19 8340 0.5 1.6
mk a20 8472 0.0 1.4
mk a21 8322 4.0 1.4
mk a22 8472 9.0 1.4
st a23 fx_8508.jpg 1.0 "1.18+0.003*on" 0.6 0.5 0.55
st a24 fx_8359.jpg 2.9 "1.10+0.0008*on" 0.55 0.5 0.5
mk a25 8662 14.6 3.1
