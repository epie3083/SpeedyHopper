# SpeedyHopper

This mod increases the item transfer speed of hoppers by 8x.

This is a lightweight utility mod with no visual or client-side features. It works in both singleplayer and multiplayer, but only needs to be installed on the server.

[日本語はこちら](#日本語)

## Downloads

Files are named `speedyhopper-<loader>-1.1+mc<Minecraft versions>.jar`.

### Forge

| Minecraft | File | Required mod |
|---|---|---|
| 1.7.10 | `speedyhopper-forge-1.1+mc1.7.10.jar` | [UniMixins](https://github.com/LegacyModdingMC/UniMixins) |
| 1.8.8 – 1.12.2 | `speedyhopper-forge-1.1+mc1.8.8-1.12.2.jar` | [MixinBooter](https://modrinth.com/mod/mixinbooter) |
| 1.14.4 – 1.16.5 | `speedyhopper-forge-1.1+mc1.14.4-1.16.5.jar` | [MixinBootstrap](https://modrinth.com/mod/mixinbootstrap) (1.14.4, 1.15, 1.15.1 only) |
| 1.17.1 – 1.20.4 | `speedyhopper-forge-1.1+mc1.17.1-1.20.4.jar` | None |
| 1.20.6 – 26.4.1 | `speedyhopper-forge-1.1+mc1.20.6-26.4.1.jar` | None |

### NeoForge

| Minecraft | File | Required mod |
|---|---|---|
| 1.20.1 | `speedyhopper-forge-1.1+mc1.17.1-1.20.4.jar` (the Forge file) | None |
| 1.20.2 – 26.4.1 | `speedyhopper-neoforge-1.1+mc1.20.2-26.4.1.jar` | None |

### Fabric

Fabric API is not required.

| Minecraft | File |
|---|---|
| 1.14 – 1.16.5 | `speedyhopper-fabric-1.1+mc1.14-1.16.5.jar` |
| 1.17 – 1.21.11 | `speedyhopper-fabric-1.1+mc1.17-1.21.11.jar` |
| 26.1 – 26.4.1 | `speedyhopper-fabric-1.1+mc26.1-26.4.1.jar` |

## Notes

- Not supported on Forge: 1.7.2 and older, 1.8, 1.13.x, 1.14.2, 1.14.3.
- Forge 1.16.3 / 1.16.4 does not start on recent Java 8 builds (a Forge issue). Use an older one such as Temurin 8u302.
- If another mod also changes hopper cooldowns, they may conflict.

## Source code

Each loader and version range has its own branch: `forge/*`, `neoforge/*`, `fabric/*`.

## License

[MIT](LICENSE)

---

# 日本語

ホッパーのアイテム輸送速度を8倍にするMODです。

見た目の変更やクライアント側の機能がない、軽量なユーティリティMODです。シングルプレイでもマルチプレイでも使えます。マルチプレイでは、サーバーにだけ入れれば動作します。

## ダウンロード

ファイル名は `speedyhopper-<ローダー>-1.1+mc<対応するMinecraft>.jar` です。どのファイルを使うかは、[上の表](#downloads)を見てください。

- **Forge**: 1.7.10は[UniMixins](https://github.com/LegacyModdingMC/UniMixins)、1.8.8〜1.12.2は[MixinBooter](https://modrinth.com/mod/mixinbooter)が必要です。1.14.4・1.15・1.15.1は[MixinBootstrap](https://modrinth.com/mod/mixinbootstrap)が必要です。
- **NeoForge**: 1.20.1はForge用のファイル(`1.17.1-1.20.4`)を使います。
- **Fabric**: Fabric APIは不要です。

## 注意

- Forgeでは、1.7.2以前、1.8、1.13.x、1.14.2、1.14.3には対応していません。
- Forge 1.16.3 / 1.16.4は、新しいJava 8では起動しません(Forge側の問題です)。Temurin 8u302などの古いJava 8を使ってください。
- ホッパーのクールダウンを変える他のMODとは、競合することがあります。

## ソースコード

ローダーと対応バージョンの範囲ごとに、ブランチを分けています(`forge/*`、`neoforge/*`、`fabric/*`)。
