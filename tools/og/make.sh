#!/bin/sh
# Render the 1200x630 share images (og:image) with headless Chrome.
# Usage: sh tools/og/make.sh   (run from the repository root)
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
B="file://$PWD/tools/og/card.html"
enc() { python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$1"; }
shot() { "$C" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --virtual-time-budget=2000 --window-size=1200,630 --screenshot="$1" "$2" 2>/dev/null; }
shot assets/og.png "$B?site=1&icon=../../favicon.svg&name=Funcra&en=$(enc 'Funcra Apps')&catch=$(enc '暮らしの中で困ったことから、<br>アプリをつくっています。')"
shot assets/apps/pitasho/og.png "$B?icon=../../assets/apps/pitasho/icon.png&name=$(enc 'ピタ証')&en=$(enc '証明写真アプリ PitaSho')&catch=$(enc '自撮りした写真から<br>証明写真を作れます。')"
shot assets/apps/wayleaf/og.png "$B?icon=../../assets/apps/wayleaf/icon.png&name=$(enc 'あしあとの栞')&en=$(enc '移動の記録アプリ Wayleaf')&catch=$(enc '通った道と立ち寄った場所を<br>地図に記録します。')"
shot assets/apps/sepialeaf/og.png "$B?icon=../../assets/apps/sepialeaf/icon.png&name=$(enc 'おもかげの栞')&en=$(enc '古い写真の修復アプリ Sepialeaf')&catch=$(enc '色あせた古い写真を<br>スマホで修復できます。')"
