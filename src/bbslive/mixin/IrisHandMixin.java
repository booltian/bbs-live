package bbslive.mixin;

import net.irisshaders.iris.pathways.HandRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Shows the POV add-on's first-person hand while shaders are on. Iris collects the hand in its own list and draws that
 * list at the end of Minecraft's hand code, but the add-on cancels that code before its end. Drawing an empty list does nothing.
 */
@Mixin(value = HandRenderer.class, remap = false)
abstract class IrisHandMixin {
    @Shadow
    public abstract void endRender();

    @Inject(method = {"renderSolid", "renderTranslucent"},
            at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/systems/RenderSystem;restoreProjectionMatrix()V"))
    private void bbslive$drawHand(CallbackInfo info) {
        endRender();
    }
}
