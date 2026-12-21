# SpeedyHopper

ホッパーのアイテム輸送速度を **約8倍** にするMODです。Mixinでホッパーのクールダウン定数 `8` を `1` に置き換えます。

- サーバー側の処理だけを変えます。専用サーバーに入れれば動作し、シングルプレイでは自分のクライアントに入れます。
- 対応ローダーは **Forge / Fabric / NeoForge** です。Minecraftのバージョンごとに作り分けず、**同じjarで動く範囲ごと** にブランチ(=成果物)をまとめています。
- すべて、本物のサーバーにjarを入れて、MODなしの対照実験に対して約8倍速いこと(7.7〜8.1倍)を、**対応する全バージョンで** 確認しています(Mixinエラーなし)。

## どのjarを使えばいいか

ファイル名は `speedyhopper-<ローダー>-<バージョン>.jar` で、ローダー名がファイル名に入ります。

### Forge

| 対応するMinecraft | jar | 前提MOD |
|---|---|---|
| 1.7.10 | `speedyhopper-forge-1.1+mc1.7.10.jar` | [UniMixins](https://github.com/LegacyModdingMC/UniMixins) |
| 1.8.8〜1.12.2 | `speedyhopper-forge-1.1+mc1.8.8-1.12.2.jar` | [MixinBooter](https://modrinth.com/mod/mixinbooter) |
| 1.14.4〜1.16.5 | `speedyhopper-forge-1.1+mc1.14.4-1.16.5.jar` | 1.14.4・1.15・1.15.1のみ [MixinBootstrap](https://modrinth.com/mod/mixinbootstrap) |
| 1.17.1〜1.20.4 | `speedyhopper-forge-1.1+mc1.17.1-1.20.4.jar` | なし |
| 1.20.6〜26.4.1 | `speedyhopper-forge-1.1+mc1.20.6-26.4.1.jar` | なし |

### NeoForge

| 対応するMinecraft | jar | 前提MOD |
|---|---|---|
| 1.20.2〜26.4.1 | `speedyhopper-neoforge-1.1+mc1.20.2-26.4.1.jar` | なし |
| 1.20.1 | Forge用の `speedyhopper-forge-1.1+mc1.17.1-1.20.4.jar` がそのまま動作します | なし |

### Fabric

Fabric API は不要です(Fabric Loader だけで動きます)。

| 対応するMinecraft | jar |
|---|---|
| 1.14〜1.16.5 | `speedyhopper-fabric-1.1+mc1.14-1.16.5.jar` |
| 1.17〜1.21.11 | `speedyhopper-fabric-1.1+mc1.17-1.21.11.jar` |
| 26.1〜26.4.1 | `speedyhopper-fabric-1.1+mc26.1-26.4.1.jar` |

> 「26.x」は、Minecraftの新しい(年ベースの)バージョン表記です。

### 対応していないバージョン

- **Forge 1.8**: 前提MODのMixinBooterが呼ぶAPIがForge 11.14.4に無く、起動時にクラッシュします(1.8.8・1.8.9は対応)。
- **Forge 1.13.x、1.14.2、1.14.3**: 前提MODのMixinBootstrapが1.14.4(Forge 28.1.45)より前を受け付けません。
- **Forge 1.7.2以前**: 対象外です。
- **Fabric 1.13以前**: Fabricが存在しません。

### 注意

- **Forge 1.16.3 / 1.16.4** のサーバーは、新しいJava 8 / 11では起動しません(Forge側の問題です)。古めのJava 8(Temurin 8u302で確認)で動作します。
- NeoForge自体が **beta版のみ** のMinecraftバージョン(1.20.3、1.20.5、1.21.2、1.21.6、1.21.7、1.21.9、26.1、26.1.1、26.4、26.4.1)は、それぞれの最新beta版で確認しています。

## バージョン番号

`<MODのバージョン>+mc<対応するMinecraftの範囲>` の形式です(例: `1.1+mc1.17.1-1.20.4`)。`+` より前がMOD自体のバージョン、後ろが対応するMinecraftで、範囲の中のハイフンは「〜」の意味です。

## ブランチ

ソースとビルド設定は、ローダーと範囲ごとのブランチにあります。各ブランチに、詳しいREADME(テストしたバージョン一覧、ビルド方法、前提MODの確認バージョン)と、実機テスト用のスクリプト(`tools/e2e/`)があります。

| ブランチ | 対応するMinecraft |
|---|---|
| `forge/1.7.10` | 1.7.10 |
| `forge/1.8.9-1.12.2` | 1.8.8〜1.12.2 |
| `forge/1.14.4-1.16.5` | 1.14.4〜1.16.5 |
| `forge/1.17.1-1.20.4` | 1.17.1〜1.20.4 |
| `forge/1.20.6-26.4.1` | 1.20.6〜26.4.1 |
| `neoforge/1.20.2-26.4.1` | 1.20.2〜26.4.1 |
| `fabric/1.14-1.16.5` | 1.14〜1.16.5 |
| `fabric/1.17-1.21.11` | 1.17〜1.21.11 |
| `fabric/26.1-26.4.1` | 26.1〜26.4.1 |

`main` は、最初に作ったForge 1.20.1向けのソースで、リリース対象ではありません。

## 仕組み

ホッパーのブロックエンティティ(`HopperBlockEntity`)で、アイテムを移したあとのクールダウンとして使う定数 `8`(tick)を、`tryMoveItems` と `tryMoveInItem` の中で `1` に置き換えます(Mixinの `@ModifyConstant`)。他のMODが同じ処理を変えている場合は、競合することがあります。

## 動作確認の方法

- 実際のForge / Fabric / NeoForgeのサーバーを立ち上げて、`チェスト → ホッパー → チェスト` を作ります。
- MODなし(約0.125個/tick)とMODあり(約1.0個/tick)で、1tickあたりに移った個数をRCONで計測し、比が約8倍であることと、Mixinのエラーが無いことを判定します。
- さらに、各ブランチの一番下・真ん中・一番上のバージョンは、実際のクライアントでも、ホッパーが動くことを目視で確認しています。

## ライセンス

[MIT](LICENSE)
