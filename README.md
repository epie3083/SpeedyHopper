# SpeedyHopper

ホッパーのアイテム輸送速度を **8倍** にするForge用MODです(Mixinでホッパーのクールダウン定数 `8` を `1` に置き換えます)。
サーバー側だけで動作し、クライアントへの導入は不要です。

## ブランチと対応バージョン

Minecraftのバージョンごとに作り分けず、**同じjarで動く範囲ごとに1ブランチ**にまとめています。
「実機テスト済み」は、本物のForgeサーバーに本番jarを入れ、MODなしの対照実験に対してホッパーが約8倍速いことを確認したものです。

| ブランチ | 実機テスト済みのMinecraft | 必須の前提MOD | ビルド基盤 |
|---|---|---|---|
| `forge/1.7.10` | 1.7.10 | [UniMixins](https://github.com/LegacyModdingMC/UniMixins) (1.7.10版, 0.3.1で確認) | RetroFuturaGradle (GTNH規約) |
| `forge/1.8.9-1.12.2` | 1.8.8, 1.8.9, 1.9, 1.9.4, 1.10, 1.10.2, 1.11, 1.11.2, 1.12, 1.12.1, 1.12.2 | [MixinBooter](https://modrinth.com/mod/mixinbooter) (11.18で確認) | RetroFuturaGradle |
| `forge/1.14.4-1.16.5` | 1.14.4, 1.15, 1.15.1, 1.15.2, 1.16.1〜1.16.5 | 1.14.4・1.15・1.15.1のみ [MixinBootstrap](https://modrinth.com/mod/mixinbootstrap) (1.1.0で確認) | ForgeGradle 6 |
| `forge/1.17.1-1.20.4` | 1.17.1, 1.18, 1.18.1, 1.18.2, 1.19, 1.19.1, 1.19.2, 1.19.3, 1.19.4, 1.20, 1.20.1, 1.20.2, 1.20.3, 1.20.4 | なし | ForgeGradle 6 |
| `forge/1.20.6-26.4.1` | 1.20.6, 1.21, 1.21.1, 1.21.3〜1.21.11, 26.1, 26.1.1, 26.1.2, 26.2, 26.3, 26.4, 26.4.1 | なし | ForgeGradle 6 |

### 対応していない / 未確認のバージョン

- **1.8**: Forge 11.14.4にMixinBooterが呼ぶAPI(`CoreModManager.getIgnoredMods()`)が無く、起動時にクラッシュするため非対応です(1.8.8・1.8.9は対応)。
- **1.13.x, 1.14.2, 1.14.3**: 前提MODのMixinBootstrapが、1.14.4(Forge 28.1.45)以降のModLauncherしか受け付けず、起動時に拒否されるため非対応です。
- **1.7.2以前**: 対象外です。

### 1.16.3 / 1.16.4 について

この2バージョンのForgeサーバーは、新しいJava 8 / 11(8u492, 11.0.33で確認)では `NoSuchMethodError: sun.security.util.ManifestEntryVerifier.<init>(Manifest)` で起動できません。古めのJava 8(Temurin 8u302で確認)なら起動し、MODは約8倍で動作します。

## バージョン番号

`<MODのバージョン>+mc<対応するMinecraftの範囲>` の形式です(例: `1.1+mc1.17.1-1.20.4`)。`+` より前がMOD自体のバージョン、後ろが対応するMinecraftで、範囲の中のハイフンは「〜」の意味です。
成果物のファイル名は `speedyhopper-forge-<バージョン>.jar` で、ファイル名にローダー(Forge / Fabric)が入ります。


## ビルド

Gradleを動かすJavaと、ゲーム側のJava(ツールチェーン)は別です。ツールチェーンはGradleが自動で用意します。

| ブランチ | Gradle | Gradleを動かすJava | ゲーム側(ツールチェーン) |
|---|---|---|---|
| `forge/1.7.10` | 9.7.1 | 25 | 8 |
| `forge/1.8.9-1.12.2` | 9.7.0 | 25(プラグインが25以上を要求) | 8 |
| `forge/1.14.4-1.16.5` | 8.13 | 21(25では動かない) | 8 |
| `forge/1.17.1-1.20.4` | 8.13 | 21(25では動かない) | 17 |
| `forge/1.20.6-26.4.1` | 8.13 | 21(25では動かない) | 21 |

```bash
export JAVA_HOME=/path/to/jdk   # 上の表の「Gradleを動かすJava」
./gradlew build                 # 成果物: build/libs/*.jar (-dev / -sources 付きではないもの)
```

## 実機テスト

`tools/e2e/e2e.py` は、現在チェックアウトしているブランチを、実際のForgeサーバーで検証します。

1. 本番jarをビルドする
2. 対応するForgeサーバーを導入する(キャッシュされる)
3. MODなし(対照)とMODありで、`チェスト → ホッパー → チェスト` を作り、1tickあたりの移送個数をRCONで計測する
4. 倍率が約8倍であること、Mixinエラーが無いことを判定する

```bash
python3 tools/e2e/e2e.py --project . --cache /path/to/work
# 前提MODが要る版(1.7.10 / 1.14.4)はjarを指定する
E2E_EXTRA_MODS=/path/to/UniMixins.jar python3 tools/e2e/e2e.py --project . --cache /path/to/work
```

- スクリプト先頭の `JDK21` / `JDK25` は手元の環境のパスです。環境に合わせて書き換えてください。
- ゲームを動かすJavaは環境変数 `E2E_JDK_<バージョンの.を_に置換>` で上書きできます(例: `E2E_JDK_1_16_3=/path/to/jdk8u302/Contents/Home`)。
- 1.12.2のサーバーは、プレイヤーがいないと起動後しばらくしてホッパーが動かなくなるため、1.8〜1.12系の計測は起動直後の短い窓(約7秒)で行っています。
- 1.7.10 / 1.8.x のサーバーには `time query` が無いため、tick数は実時間×20で推定しています(倍率は目安です)。
