package epie.speedyhopper.mixin;

import net.minecraft.tileentity.HopperTileEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

@Mixin(HopperTileEntity.class)
public abstract class MixinHopperBlockEntity {
    @ModifyConstant(
            method = "tryMoveItems(Ljava/util/function/Supplier;)Z",
            constant = @Constant(intValue = 8)
    )
    private static int onTryMoveItemsCooldown(int original) {
        return 1;
    }

    @ModifyConstant(
            method = "tryMoveInItem(Lnet/minecraft/inventory/IInventory;Lnet/minecraft/inventory/IInventory;Lnet/minecraft/item/ItemStack;ILnet/minecraft/util/Direction;)Lnet/minecraft/item/ItemStack;",
            constant = @Constant(intValue = 8)
    )
    private static int onTryMoveInItemCooldown(int original) {
        return 1;
    }
}
