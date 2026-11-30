# Suginami Sansの推奨和欧混植

Suginami Sansは横に広い字形と水平な端部が目立つため、欧文の見出しや数字に使うと行の輪郭がはっきりします。和文にはZen角ゴシック Antique Boldを合わせ、縦だけ少し詰めると横に流れる調子が揃います。日付や見出しを別行に置く構成にも、和文の途中に英語の名称が入る短いリード文にも使えます。

![Suginami SansとZen角ゴシック Antiqueの混植。原寸の構成と160px・64pxの縮小見本](../proofs/mixed-japanese-latin.png)

| 役割 | 書体 | 推奨設定 |
| --- | --- | --- |
| 欧文見出し・英数字・日付 | Suginami Sans Extended Bold 0.106 | 字形は原寸比のまま。カーニングは有効。代替の y は通常オフ |
| 和文の見出し・副見出し | Zen Kaku Gothic Antique Bold（Zen角ゴシック Antique、700） | 横100%／縦90%を出発点にする。平体は組版・描画時に和文だけへ適用 |
| 長文や小さい本文 | 読みやすい本文用書体を用途に合わせて選ぶ | 和文の平体は使わず、行間と字間を本文向けに設計する |

Suginami Sansは日本語を収録していません。和文と欧文は明示的に割り当てます。Zen角ゴシック **Antique** の Boldを使い、Newや別ウェイトへの置換、擬似ボールドは避けます。Suginami Sansにもウェイト・字幅の可変軸はありません。

## 文中に欧文が入る例

![和文の案内文に英語の展示名と数字を混ぜた見本](../proofs/mixed-japanese-latin-prose.png)

> 展示のテーマは Objects in Motion です。まず Open Studio で模型の動きを見てから、次の Sketch Room で、気になる形を描きます。最後の Light Lab では、3つの模型を照らし、光の角度で輪郭や影がどう変わるかを比べます。

展示名、部屋の名称、数字の「3」にSuginami Sansを使っています。文中では欧文と和文を共通のベースラインに揃えます。和文を縦90%にしただけでは全角の字送りが残り、特に細い仮名の横に空きが目立ちます。この画像では字面を見て和文だけを詰め、読点・句点は前の字に寄せて後ろに間を残しました。英語の名称の前後には間を置き、「3つ」の数字は和文に寄せています。欧文の単語内は書体本来の字送りを保ちます。この見本は短いリード文の比較用です。長文を読む場面では和文の平体を外し、欧文の太さや文字サイズも含めて決めます。

## 組み方

1. 英字は元の綴り・大文字小文字を保ち、名前が長ければ単語の境で改行します。二行に分けても欧文の文字サイズは揃え、横方向に詰めて収めないようにします。
2. 和文は横を変えず縦だけ0.90倍にします。変形前と同じ字面高が必要なら、変形前の和文サイズを約1.11倍から調整します。幅も広がるので、まず文字枠や改行を見直します。
3. 同じ段では和欧のベースラインを出発点に、字面の高さと重心を目で揃えます。別行の見出しや日付は、文字枠の左端より実際の字の左端で合わせると安定します。
4. 小さく出す場合は実寸で確認します。見本では160px表示で和文の実際の字面高を約10.7px、月日を約14.9pxにしました。64pxでは大見出しと日付の識別を優先します。この数値は短い表示組版の校正例です。

## Web・画像での適用

Webでは和文のまとまりだけを `display: inline-block; transform: scaleY(.90); transform-origin: left bottom;` で変形できます。CSSの変形は見た目だけに効くため、行間・折返し・ベースラインは別に調整します。長い和文や狭い画面で窮屈なら、無変形で組みます。ラテン文字を含む行全体へ変形を掛けるとSuginami Sansまで平たくなるので、和文のスパンだけに指定します。

画像は両書体で別々に描画し、和文のレイヤーだけを縦90%にして合成します。どちらのフォントバイナリも編集する必要はありません。

## 見本の再生成

[Google Fontsの配布元](https://github.com/google/fonts/tree/main/ofl/zenkakugothicantique)から `ZenKakuGothicAntique-Bold.ttf` を取得し、既存のフォント用依存を入れた環境で実行します。

```sh
python scripts/make_mixed_specimen.py --zen-font /path/to/ZenKakuGothicAntique-Bold.ttf
```

Suginami Sansは[リポジトリのTTF](../fonts/SuginamiSans-ExtendedBold.ttf)を使用します。両書体ともSIL Open Font License 1.1です（[Suginami Sans](../OFL.txt)／[Zen角ゴシック Antique](https://github.com/google/fonts/blob/main/ofl/zenkakugothicantique/OFL.txt)）。Zenのフォントファイルはこのリポジトリに同梱していません。
