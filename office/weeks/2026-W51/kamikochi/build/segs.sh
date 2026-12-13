V="scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1"
mk(){ # name src ss dur [extra vf]
  ffmpeg -v error -y -ss $3 -i vid/IMG_$2.mov -t $4 -vf "${5:+$5,}$V" -af "aresample=48000,pan=stereo|c0=c0|c1=c1" -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le -ar 48000 seg/$1.mov; }
mk s01 8365 5.0 0.8
mk s02 8366 0.3 0.8
mk s04 5057 3.6 1.2
mk s05 8333 0.2 1.2
mk s08 8322 0.2 1.2
mk s09 8367 1.0 1.0
mk s11 8443 6.5 1.8
mk s12 8338 5.8 1.4
ffmpeg -v error -y -framerate 30 -i map3/f%03d.png -f lavfi -t 3 -i anullsrc=r=48000:cl=stereo -vf "format=yuv420p" -c:v libx264 -crf 14 -preset fast -c:a pcm_s16le -shortest seg/s07.mov
