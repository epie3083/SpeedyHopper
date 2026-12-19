package epie.speedyhopper;

import net.minecraftforge.fml.common.Mod;

// Server-side only: clients without the mod may still join (acceptableRemoteVersions = "*").
@Mod(modid = Tags.MOD_ID, name = Tags.MOD_NAME, version = Tags.VERSION,
        dependencies = "required-after:mixinbooter", acceptableRemoteVersions = "*")
public class SpeedyHopper {
}
