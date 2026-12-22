#!/usr/bin/env python3
"""Write the JSON-LD structured data (schema.org) into the home, about and app pages.

App facts live in `pages` below; the FAQ is read from the Japanese part of about.html.
Run from the repository root after changing them:  python3 tools/structured_data.py
"""
import json,pathlib,re
SITE="https://www.funcra.app"
org={"@type":"Organization","@id":SITE+"/#org","name":"Funcra","alternateName":"Funcra Tech","url":SITE+"/",
     "logo":SITE+"/apple-touch-icon.png","email":"query@funcra.app",
     "description":"日本でiPhone・iPadのアプリをつくっている小さな開発元です。公開中のアプリは無料で広告がなく、データは端末の中に保存されます。"}
def app(name,alt,url,desc,cat,os_,langs,store,slug,feats):
    return {"@context":"https://schema.org","@type":"MobileApplication","name":name,"alternateName":alt,"url":url,
      "description":desc,"applicationCategory":cat,"operatingSystem":os_,"inLanguage":langs,
      "image":f"{SITE}/assets/apps/{slug}/icon.png",
      "screenshot":[f"{SITE}/assets/apps/{slug}/{f}" for f in sorted(p.name for p in pathlib.Path(f'assets/apps/{slug}').glob('0*.jpg'))],
      "installUrl":store,"downloadUrl":store,"featureList":feats,
      "offers":{"@type":"Offer","price":"0","priceCurrency":"JPY"},
      "author":{"@id":SITE+"/#org"},"publisher":org}
pages={
'index.html':{"@context":"https://schema.org","@graph":[org,{"@type":"WebSite","@id":SITE+"/#website","url":SITE+"/","name":"Funcra","inLanguage":["ja","en"],"publisher":{"@id":SITE+"/#org"}}]},
'pitasho/index.html':app("ピタ証",["PitaSho","ピタ証 - 証明写真 パスポート・免許証"],SITE+"/pitasho/",
  "パスポート・マイナンバーカード・運転免許証・在留カード・履歴書・米国ビザ・中国ビザの証明写真をiPhoneやiPadで作れる無料のアプリです。撮った写真の背景やサイズを規格に合わせて調整し、コンビニでプリントできるL判の画像を作ります。処理はすべて端末の中で行い、写真をインターネットに送信しません。広告や会員登録はありません。",
  "PhotographyApplication","iOS 17.0 以降（iPhone・iPad）",["ja","en","zh-Hans","zh-Hant"],"https://apps.apple.com/jp/app/id6835359271","pitasho",
  ["顔の位置・大きさ・傾きのリアルタイム案内と音声ガイド","背景を白・薄い青・薄いグレーなどに自動で置き換え","各規格に合わせた自動切り抜きと mm 単位の規格チェック","コンビニでプリントできるL判の画像（切り取り線・方眼・確認用の目盛りつき）","AirPrint で実寸印刷","オンライン申請用の画像の保存（マイナンバーカードの申請条件チェック）","インターネット通信なし・広告なし・登録なし"]),
'wayleaf/index.html':app("あしあとの栞",["Wayleaf","あしあとの栞 - 移動の記録・ルートログ"],SITE+"/wayleaf/",
  "バイク・車・徒歩の移動を記録して、通った道と立ち寄った場所を地図で振り返れる無料のiPhone・iPadアプリです。停車した場所に地名を付け、道のりを速度で色分けして表示します。標高のグラフや、今月・今年に移動した距離も見られます。記録は端末の中に保存され、開発者のサーバーには送信されません。広告や会員登録はありません。",
  "TravelApplication","iOS 18.0 以降（iPhone・iPad）",["ja","en"],"https://apps.apple.com/jp/app/id6837157970","wayleaf",
  ["ボタンひとつで記録、画面を消しても記録を継続","ロック画面とダイナミックアイランドに経過時間と距離を表示","停車地点の自動検出と地名付け","速度で色分けした道のりと標高グラフ","今月・今年の距離と回数の振り返り、ハイライト","終え忘れのお知らせ","プライバシーゾーン、GPX・JSON の書き出しと JSON からの復元","ショートカット・アクションボタン対応"]),
'sepialeaf/index.html':app("おもかげの栞",["Sepialeaf","おもかげの栞 - 古い写真をきれいに修復"],SITE+"/sepialeaf/",
  "アルバムの古い写真をiPhoneやiPadで撮って、傾きを直し、色あせやぼやけた顔を修復する無料のアプリです。カラー写真にも白黒写真にも使えます。写真の処理はすべて端末の中で行い、インターネットには接続しません。広告や会員登録はありません。",
  "PhotographyApplication","iOS 18.0 以降（iPhone・iPad）",["ja","en"],"https://apps.apple.com/jp/app/id6843606737","sepialeaf",
  ["写真の四隅を自動で検出し、反りや波形のふちもまっすぐに補正","色あせたカラー写真の色の補正","ぼやけた写真と顔の修復（集合写真の小さな顔にも対応）","折れ目や細かな傷を目立たなくする設定","白黒写真は白黒のまま修復","「控えめ」「標準」「強め」の3つのスタイルと詳細設定","修復前と修復後の比較","グループ・タイトル・撮影時期・メモでの整理と検索","インターネット通信なし・広告なし・登録なし"]),
}
# FAQ from about.html (Japanese)
a=pathlib.Path('about.html').read_text()
ja=a[a.index('<div data-l="ja">'):a.index('<div data-l="en">')]
faq=[]
for m in re.finditer(r'<h4>Q\. (.*?)</h4>(.*?)(?=<h4>|<h2>)',ja,re.S):
    ans=' '.join(re.sub(r'<[^>]+>','',p).strip() for p in re.findall(r'<p>(.*?)</p>',m.group(2),re.S))
    faq.append({"@type":"Question","name":m.group(1),"acceptedAnswer":{"@type":"Answer","text":ans}})
pages['about.html']={"@context":"https://schema.org","@type":"FAQPage","inLanguage":"ja","mainEntity":faq,"publisher":{"@id":SITE+"/#org"}}
for f,data in pages.items():
    p=pathlib.Path(f); s=p.read_text()
    s=re.sub(r'\n\s*<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
    block='\n    <script type="application/ld+json">\n'+json.dumps(data,ensure_ascii=False,indent=2).replace('\n','\n    ')+'\n    </script>'
    s=s.replace('\n</head>',block+'\n</head>',1)
    p.write_text(s)
print(len(faq),'faq items')
