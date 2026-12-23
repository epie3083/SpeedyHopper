# SpeedyHopper (Forge, Minecraft 1.14.4 – 1.16.5)

This mod increases the item transfer speed of hoppers by 8x.

This is a lightweight utility mod with no visual or client-side features. It works in both singleplayer and multiplayer, but only needs to be installed on the server.

[日本語はこちら](#日本語)

| | |
|---|---|
| Loader | Forge |
| Minecraft | 1.14.4 – 1.16.5 |
| File | `speedyhopper-forge-1.1+mc1.14.4-1.16.5.jar` |
| Required mod | [MixinBootstrap](https://modrinth.com/mod/mixinbootstrap) (1.14.4, 1.15, 1.15.1 only) |

## Notes

- Forge 1.16.3 / 1.16.4 does not start on recent Java 8 builds (a Forge issue). Use an older one such as Temurin 8u302.

## Building

Run Gradle 8.13 (included wrapper) with JDK 21. The game code targets Java 8.

```bash
export JAVA_HOME=/path/to/jdk-21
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
| ローダー | Forge |
| Minecraft | 1.14.4〜1.16.5 |
| ファイル | `speedyhopper-forge-1.1+mc1.14.4-1.16.5.jar` |
| 前提MOD | [MixinBootstrap](https://modrinth.com/mod/mixinbootstrap)(1.14.4・1.15・1.15.1のみ) |

## 注意

- Forge 1.16.3 / 1.16.4は、新しいJava 8では起動しません(Forge側の問題です)。Temurin 8u302などの古いJava 8を使ってください。

## ビルド

JDK 21で、付属のGradle 8.13を実行します。ゲーム側のコードはJava 8向けです。

```bash
export JAVA_HOME=/path/to/jdk-21
./gradlew build
```

jarは `build/libs/` にできます。テスト用のスクリプトは `tools/e2e/` にあります。

ほかのローダーやバージョンは、[mainブランチ](https://github.com/epie3083/SpeedyHopper/tree/main)を見てください。
