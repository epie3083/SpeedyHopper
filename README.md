# SpeedyHopper (NeoForge)

ホッパーのアイテム輸送速度を **8倍** にするNeoForge用MODです(Mixinでホッパーのクールダウン定数 `8` を `1` に置き換えます)。
サーバー側だけで動作し、クライアントへの導入は不要です。

このブランチ(`neoforge/1.20.2-26.4.1`)は **Minecraft 1.20.2〜26.4.1** 向けで、1つのjarで全範囲に対応します。Forge版は `forge/`、Fabric版は `fabric/` ブランチにあります。

## バージョン番号

`<MODのバージョン>+mc<対応するMinecraftの範囲>` の形式です(このブランチの成果物: `speedyhopper-neoforge-1.1+mc1.20.2-26.4.1.jar`)。`+` より前がMOD自体のバージョン、後ろが対応するMinecraftで、範囲の中のハイフンは「〜」の意味です。

成果物のファイル名は `speedyhopper-neoforge-<バージョン>.jar` で、ファイル名にローダー(Forge / Fabric / NeoForge)が入ります。

## 実機テストの状況

「実機テスト済み」は、本物のNeoForgeサーバーにjarを入れ、MODなしの対照実験に対してホッパーが約8倍速いことを確認したものです。

- **このjarで確認済み**: 1.20.2, 1.20.3, 1.20.4, 1.20.5, 1.20.6, 1.21, 1.21.1, 1.21.2, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10, 1.21.11, 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4, 26.4.1
- NeoForge自体が **beta版のみ** のMinecraftバージョン: 1.20.3, 1.20.5, 1.21.2, 1.21.6, 1.21.7, 1.21.9, 26.1, 26.1.1, 26.4, 26.4.1(それぞれの最新beta版で確認)。
- **NeoForge 1.20.1**(NeoForge版のForge 1.20.1)は、`forge/1.17.1-1.20.4` のForge用jarがそのまま動作します(`net.neoforged:forge 1.20.1-47.1.106` で約8倍を確認)。このブランチのjarは1.20.2以降用です。

## なぜ1つのjarで済むのか

- NeoForge 1.20.2〜1.20.4 は `META-INF/mods.toml`、1.20.5以降は `META-INF/neoforge.mods.toml` を読むため、jarに **両方** を入れています(読まれない方は無視されます)。
- Mixinの設定は、jarの `MixinConfigs` マニフェスト(〜1.20.4)と、`neoforge.mods.toml` の `[[mixins]]`(1.20.5〜)の両方で指定しています。
- Mixinは、Mojangの名前のまま(`remap = false`)で、全バージョンで動作します。

## ビルド

ModDevGradle 2.0.151 / Gradle 9.2.1 を使います。Gradleを動かすJavaは25を推奨します(ゲーム側はJava 17のツールチェーンで、手元にJDK 17が必要です。自動ダウンロードは設定していません)。

```bash
export JAVA_HOME=/path/to/jdk-25
./gradlew build      # 成果物: build/libs/speedyhopper-neoforge-1.1+mc1.20.2-26.4.1.jar
```

## 実機テスト

```bash
# 開発バージョン(gradle.properties の minecraft_version)を1つ検証
python3 tools/e2e/e2e.py --project . --cache /path/to/work
# ビルド済みjarを複数のMinecraftバージョンで検証
python3 tools/e2e/range_e2e.py --jar build/libs/speedyhopper-neoforge-*.jar --cache /path/to/work 1.20.4 1.21.1 26.4.1
```

- 公式のNeoForgeインストーラー(maven.neoforged.net。`.sha1` と照合します)でサーバーを入れ、`チェスト → ホッパー → チェスト` を作って1tickあたりの移送個数をRCONで計測します。

