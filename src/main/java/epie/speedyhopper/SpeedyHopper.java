package epie.speedyhopper;

import cpw.mods.fml.common.Mod;

// Server-side only: clients without the mod may still join (acceptableRemoteVersions = "*").
@Mod(
    modid = SpeedyHopper.MODID,
    version = Tags.VERSION,
    name = "SpeedyHopper",
    acceptedMinecraftVersions = "[1.7.10]",
    acceptableRemoteVersions = "*")
public class SpeedyHopper {

    public static final String MODID = "speedyhopper";
}
