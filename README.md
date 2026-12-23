# SpeedyHopper (NeoForge, Minecraft 1.20.2 – 26.4.1)

This mod increases the item transfer speed of hoppers by 8x.

This is a lightweight utility mod with no visual or client-side features. It works in both singleplayer and multiplayer, but only needs to be installed on the server.

[日本語はこちら](#日本語)

| | |
|---|---|
| Loader | NeoForge |
| Minecraft | 1.20.2 – 26.4.1 |
| File | `speedyhopper-neoforge-1.1+mc1.20.2-26.4.1.jar` |
| Required mod | None |

## Notes

- For NeoForge 1.20.1, use the Forge file for 1.17.1 – 1.20.4.

## Building

Run Gradle 9.2.1 (included wrapper) with JDK 25. The game code targets Java 17.

```bash
export JAVA_HOME=/path/to/jdk-25
./gradlew build
```

The jar is created in `build/libs/`. Test scripts are in `tools/e2e/`.

For other loaders and versions, see the [main branch](https://github.com/epie3083/SpeedyHopper/tree/main).

## License

[MIT](LICENSE)

---

# 日本語

ホッパーのアイテム輸送速度を8倍にするMODです。

見た目の変更やクライアント側の機能がない、軽量なユーティリティMODです。シングルプレイでもマルチプレイでも使えます。マルチプレイでは、サーバーにだけ入れれば動作します。

| | |
|---|---|
| ローダー | NeoForge |
| Minecraft | 1.20.2〜26.4.1 |
| ファイル | `speedyhopper-neoforge-1.1+mc1.20.2-26.4.1.jar` |
| 前提MOD | なし |

## 注意

- NeoForge 1.20.1では、Forge用の1.17.1〜1.20.4のファイルを使ってください。

## ビルド

JDK 25で、付属のGradle 9.2.1を実行します。ゲーム側のコードはJava 17向けです。

```bash
export JAVA_HOME=/path/to/jdk-25
./gradlew build
```

jarは `build/libs/` にできます。テスト用のスクリプトは `tools/e2e/` にあります。

ほかのローダーやバージョンは、[mainブランチ](https://github.com/epie3083/SpeedyHopper/tree/main)を見てください。
