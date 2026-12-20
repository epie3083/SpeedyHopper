# SpeedyHopper (Fabric)

ホッパーのアイテム輸送速度を **8倍** にするFabric用MODです(Mixinでホッパーのクールダウン定数 `8` を `1` に置き換えます)。
サーバー側だけで動作し、クライアントへの導入は不要です。Fabric API も不要です(Fabric Loader だけで動きます)。

このブランチ(`fabric/1.17-1.21.11`)は **Minecraft 1.17〜1.21.11** 向けです。Forge版は `forge/` ブランチにあります。

## バージョン番号

`<MODのバージョン>+mc<対応するMinecraftの範囲>` の形式です(このブランチの成果物: `speedyhopper-fabric-1.1+mc1.17-1.21.11.jar`)。`+` より前がMOD自体のバージョン、後ろが対応するMinecraftで、範囲の中のハイフンは「〜」の意味です。
成果物のファイル名は `speedyhopper-fabric-<バージョン>.jar` で、ファイル名にローダー(Forge / Fabric)が入ります。


## 実機テストの状況

「実機テスト済み」は、本物のFabricサーバーにjarを入れ、MODなしの対照実験に対してホッパーが約8倍速いことを確認したものです(Fabric Loader 0.20.1)。

- **このブランチのコードで確認済み**(同じソースのテストビルドで測定): 1.17, 1.17.1, 1.18.2, 1.19.2, 1.20.4, 1.20.5, 1.21.1, 1.21.11
- **別世代ビルドで確認済み(このブランチのビルドでは未確認)**: 1.18, 1.18.1, 1.19, 1.19.1, 1.19.3, 1.19.4, 1.20, 1.20.1, 1.20.2, 1.20.3, 1.20.6, 1.21, 1.21.2, 1.21.3, 1.21.4, 1.21.5, 1.21.6, 1.21.7, 1.21.8, 1.21.9, 1.21.10

## ビルド

Loom 1.20 が Gradle を動かすJavaに **25以上** を要求します。ゲーム側のJava(16以上)はコンパイル設定(`java_release`)で指定します。

```bash
export JAVA_HOME=/path/to/jdk-25
./gradlew build      # 成果物: build/libs/speedyhopper-fabric-1.1+mc1.17-1.21.11.jar
```

## 実機テスト

```bash
# 開発バージョン(gradle.properties の minecraft_version)を1つ検証
python3 tools/e2e/e2e.py --project . --cache /path/to/work
# ビルド済みjarを複数のMinecraftバージョンで検証
python3 tools/e2e/range_e2e.py --jar build/libs/speedyhopper-*.jar --cache /path/to/work 1.20.4 1.20.5
```

- 公式の Fabric サーバー(meta.fabricmc.net)を使い、`チェスト → ホッパー → チェスト` を作って1tickあたりの移送個数をRCONで計測します。
- 1.14〜1.14.3 は、RCONからブロックエンティティが見えないため、データパックの関数で設備を作って数えます。

