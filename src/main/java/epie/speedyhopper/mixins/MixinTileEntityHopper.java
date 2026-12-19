package epie.speedyhopper.mixins;

import net.minecraft.tileentity.TileEntityHopper;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

@Mixin(TileEntityHopper.class)
public abstract class MixinTileEntityHopper {

    // func_145887_i = transfer items (sets the cooldown to 8 after a successful transfer)
    @ModifyConstant(method = "func_145887_i", constant = @Constant(intValue = 8))
    private int speedyhopper$transferCooldown(int original) {
        return 1;
    }

    // func_145899_c = insert a stack into an inventory (sets the cooldown of an empty target hopper)
    @ModifyConstant(method = "func_145899_c", constant = @Constant(intValue = 8))
    private static int speedyhopper$insertCooldown(int original) {
        return 1;
    }
}
