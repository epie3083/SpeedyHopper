# SpeedyHopper (Fabric, Minecraft 1.17 – 1.21.11)

This mod increases the item transfer speed of hoppers by 8x.

This is a lightweight utility mod with no visual or client-side features. It works in both singleplayer and multiplayer, but only needs to be installed on the server.

[日本語はこちら](#日本語)

| | |
|---|---|
| Loader | Fabric |
| Minecraft | 1.17 – 1.21.11 |
| File | `speedyhopper-fabric-1.1+mc1.17-1.21.11.jar` |
| Required mod | None (Fabric API is not required) |

## Building

Run Gradle 9.9.4 (included wrapper) with JDK 25. The game code targets Java 16.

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
| ローダー | Fabric |
| Minecraft | 1.17〜1.21.11 |
| ファイル | `speedyhopper-fabric-1.1+mc1.17-1.21.11.jar` |
| 前提MOD | なし(Fabric APIは不要) |

## ビルド

JDK 25で、付属のGradle 9.9.4を実行します。ゲーム側のコードはJava 16向けです。

```bash
export JAVA_HOME=/path/to/jdk-25
./gradlew build
```

jarは `build/libs/` にできます。テスト用のスクリプトは `tools/e2e/` にあります。

ほかのローダーやバージョンは、[mainブランチ](https://github.com/epie3083/SpeedyHopper/tree/main)を見てください。
