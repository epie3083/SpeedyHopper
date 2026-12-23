# SpeedyHopper (Forge, Minecraft 1.8.8 – 1.12.2)

This mod increases the item transfer speed of hoppers by 8x.

This is a lightweight utility mod with no visual or client-side features. It works in both singleplayer and multiplayer, but only needs to be installed on the server.

[日本語はこちら](#日本語)

| | |
|---|---|
| Loader | Forge |
| Minecraft | 1.8.8 – 1.12.2 |
| File | `speedyhopper-forge-1.1+mc1.8.8-1.12.2.jar` |
| Required mod | [MixinBooter](https://modrinth.com/mod/mixinbooter) |

## Notes

- Forge 1.8 is not supported.

## Building

Run Gradle 9.7.0 (included wrapper) with JDK 25. The game code targets Java 8.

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
| ローダー | Forge |
| Minecraft | 1.8.8〜1.12.2 |
| ファイル | `speedyhopper-forge-1.1+mc1.8.8-1.12.2.jar` |
| 前提MOD | [MixinBooter](https://modrinth.com/mod/mixinbooter) |

## 注意

- Forge 1.8には対応していません。

## ビルド

JDK 25で、付属のGradle 9.7.0を実行します。ゲーム側のコードはJava 8向けです。

```bash
export JAVA_HOME=/path/to/jdk-25
./gradlew build
```

jarは `build/libs/` にできます。テスト用のスクリプトは `tools/e2e/` にあります。

ほかのローダーやバージョンは、[mainブランチ](https://github.com/epie3083/SpeedyHopper/tree/main)を見てください。
