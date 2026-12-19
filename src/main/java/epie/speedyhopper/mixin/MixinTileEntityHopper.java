package epie.speedyhopper.mixin;

import net.minecraft.tileentity.TileEntityHopper;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

@Mixin(TileEntityHopper.class)
public abstract class MixinTileEntityHopper {
    @ModifyConstant(method = "updateHopper", constant = @Constant(intValue = 8))
    private int onUpdateHopperCooldown(int original) {
        return 1;
    }

    @ModifyConstant(method = "insertStack", constant = @Constant(intValue = 8))
    private static int onInsertStackCooldown(int original) {
        return 1;
    }
}
